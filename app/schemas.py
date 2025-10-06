from pydantic import BaseModel
from datetime import datetime

class LoanAccountInput(BaseModel):
    name: str
    principal_amount: int
    interest: int
    duration: int

class PaymentInput(BaseModel):
    amount: int

class PaymentOut(BaseModel):
    name: str
    amount: str
    created_at: datetime

class LoanSummary(BaseModel):
    name: str
    principal_amount: int
    emi: int
    total_amount: int
    remaining_amount: int
    duration: int
