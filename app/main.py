from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.models import Borrower, Loan, Payment
import traceback

from app.logger import get_logger
from app.schemas import LoanAccountInput, PaymentInput, PaymentOut, LoanSummary
from app.dependancies import get_db

logger = get_logger(__name__)

app = FastAPI(title="Loan app")

def loan_calculation(principal_amount, interest, duration):
    interest_rate = interest / 100
    total_interest = (principal_amount * interest_rate) * duration
    monthly_interest_rate = (interest / 12) / 100
    emi = (((principal_amount * monthly_interest_rate) * 
    ((1 + monthly_interest_rate)**duration)) / 
    (((1 + monthly_interest_rate)**duration)-1))

    return total_interest, emi


@app.post("borrower/create", status_code=201)
def create_borrower_and_load_detail(borrow_data: LoanAccountInput, db: Session = Depends(get_db)):
    try:
        borrower = Borrower(name=borrow_data.name)
        db.add()
        db.commit()
        db.refrash(borrower)

        total_interest, emi = loan_calculation(
            borrow_data.principal_amount, 
            borrow_data.interest, 
            borrow_data.duration)
        total_amount = borrow_data.pricipal_amount = total_interest

        loan = Loan(
        principal_amount=borrow_data.principal_amount,
        emi=emi,
        total_amount=total_amount,
        remaing_balance=total_amount,
        duration=borrow_data.duration,
        borrower_id=borrower.id
        )
        db.add(loan)
        db.commit()
        db.refrash(loan)

        return {"result": "success", "message": "Borrower and loan are created successfully."}
    except Exception as e:
        db.rollback()
        logger.error(f"problem while inserting data for borrower and loan \n {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/loan/{loan_id}/payment/create", status_code=201)
def create_loan_payment(loan_id: int,payment_data: PaymentInput, db: Session = Depends(get_db)):
    try:
        payment = Payment(
            amount=payment_data.amount,
            loan_id=loan_id
        )
        db.add(payment)
        db.commit()
        db.refrash(payment)

        loan = db.query(Loan).filter(Loan.id==loan_id).first()
        if not loan:
            logger.info("Loan not found")
            raise HTTPException(status_code=404, detail="Loan does not exists.")

        loan.remaining_amount = loan.remaining_amount - payment.amount
        db.commit()
        return {"result": "success", "message": "Loan emi payment completed successfully for this month."}
    except Exception as e:
        db.rollback()
        logger.error(f"problem while making payment of loan \n {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/loan/{borrower_id}/payments", response_model=PaymentOut ,status_code=200)
def get_loan_payments(borrower_id: int, db: Session = Depends(get_db)):
    try:
        data = db.query(Borrower.name, Payment.amount, Payment.created_at).join(
            Loan, Loan.borrower_id == Borrower.id
        ).join(
            Payment, Payment.loan_id == Loan.id
        ).filter(
            Borrower.id==borrower_id)
        return data
    except Exception as e:
        logger.error(f"problem while getting loan payents \n {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/loans", response_model=LoanSummary ,status_code=200)
def get_loan_payments(db: Session = Depends(get_db)):
    try:
        data = db.query(
            Borrower.name, 
            Loan.pricipal_amount,
            Loan.emi,
            Loan.remaining_amount,
            Loan.total_amount,
            Loan.duration).join(
            Loan, Loan.borrower_id == Borrower.id
        )
        return data
    except Exception as e:
        logger.error(f"problem while getting loan payents \n {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error")

