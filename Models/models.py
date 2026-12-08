from dataclasses import dataclass
from datetime import date
from decimal import Decimal

@dataclass(frozen=True)
class LoanTerms:
    principal: Decimal
    monthly_rate: Decimal
    term_months: int
    release_date: date
    first_due_date: date
    
    def __post_init__(self) -> None:
        if self.principal <= 0:
            raise ValueError("Principal must be greater than 0.")
        if self.monthly_rate < 0:
            raise ValueError("Monthly rate cannot be negative.")
        if self.term_months <= 0:
            raise ValueError("Term (months) must be greater than 0.")
        if self.first_due_date <= self.release_date:
            raise ValueError("First due date must be after the release date.")
        
@dataclass(frozen=True)
class ScheduleRow:
    number: int
    due_date: date
    installment: Decimal
    interest: Decimal
    principal: Decimal
    balance: Decimal
    
@dataclass(frozen=True)
class Payment:
    pay_date: date
    amount: Decimal
    
    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise ValueError("Payment amount must be greater than 0.")
        
@dataclass
class Allocation:
    # one installment's share of a single payment
    installment_no: int
    penalty: Decimal
    interest: Decimal
    principal: Decimal
    penalty_days: int
    penalty_base: Decimal