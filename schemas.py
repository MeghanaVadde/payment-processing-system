from pydantic import BaseModel

class PaymentRequest(BaseModel):
    payment_id: str
    amount: float
    currency: str
    idempotency_key: str

class PaymentResponse(BaseModel):
    payment_id: str
    status: str
    amount: float
    currency: str
