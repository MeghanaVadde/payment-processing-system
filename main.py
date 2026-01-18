from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models, schemas
import random

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Payment Processing System")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create Payment API
@app.post("/payments", response_model=schemas.PaymentResponse)
def create_payment(
    request: schemas.PaymentRequest,
    db: Session = Depends(get_db)
):
    # 1. Idempotency check
    existing_payment = db.query(models.Payment).filter(
        models.Payment.idempotency_key == request.idempotency_key
    ).first()

    if existing_payment:
        return schemas.PaymentResponse(
            payment_id=existing_payment.payment_id,
            status=existing_payment.status.value,
            amount=existing_payment.amount,
            currency=existing_payment.currency
        )

    # 2. Input validation
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be greater than zero")

    # 3. Create payment record
    payment = models.Payment(
        payment_id=request.payment_id,
        amount=request.amount,
        currency=request.currency,
        idempotency_key=request.idempotency_key
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    # 4. Simulate payment processing (success/failure)
    payment_success = random.choice([True, False])

    if payment_success:
        payment.status = models.PaymentStatus.SUCCESS
    else:
        payment.status = models.PaymentStatus.FAILED

    db.commit()

    # 5. Return response
    return schemas.PaymentResponse(
        payment_id=payment.payment_id,
        status=payment.status.value,
        amount=payment.amount,
        currency=payment.currency
    )

# Get Payment Status API
@app.get("/payments/{payment_id}", response_model=schemas.PaymentResponse)
def get_payment(payment_id: str, db: Session = Depends(get_db)):
    payment = db.query(models.Payment).filter(
        models.Payment.payment_id == payment_id
    ).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    return schemas.PaymentResponse(
        payment_id=payment.payment_id,
        status=payment.status.value,
        amount=payment.amount,
        currency=payment.currency
    )
