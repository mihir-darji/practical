from sqlalchemy import String, Integer, Text, ForeignKey, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from app.db import Base

class Borrower(Base):
    __tablename__ = "borrower"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)

    loan: Mapped["Loan"] = relationship(
        "Loan",
        back_populates="borrower"
    )
    

class Loan(Base):
    __tablename__ = "loan"

    id: Mapped[int] = mapped_column(primary_key=True)
    principal_amount: Mapped[int] = mapped_column(BigInteger, nullable=False)
    emi: Mapped[int] = mapped_column(BigInteger, nullable=False)
    total_amount: Mapped[int] = mapped_column(BigInteger, nullable=False)
    remaing_balance: Mapped[int] = mapped_column(BigInteger, nullable=False)
    duration: Mapped[int] = mapped_column(nullable=False)
    borrower_id: Mapped[int] = mapped_column(ForeignKey("borrower.id", ondelete="CASCADE"))

    payments: Mapped[list["Payment"]] = relationship(
        "Payment",
        back_populates="loan"
    )
    borrower: Mapped["Borrower"] = relationship(
        "Borrower",
        back_populates="loan"
    )

class Payment(Base):
    __tablename__ = "payment"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(insert_default=datetime.now())
    loan_id: Mapped[int] = mapped_column(ForeignKey("loan.id", ondelete="CASCADE"))

    loan: Mapped[Loan] = relationship(
        "Loan",
        back_populates="payments"
    )
