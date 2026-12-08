from datetime import date
from decimal import Decimal

from Models.models import ScheduleRow, Payment, Allocation
from Utilities.utilities import money
from Business.penalty.penalty import PenaltyCalculator

class InstallmentState:
    def __init__(self, row: ScheduleRow) -> None:
        self.number = row.number
        self.due_date = row.due_date
        self.interest_due = row.interest
        self.principal_due = row.principal
        self.penalty_outstanding = money(0)
        self._interest_paid = money(0)
        self._principal_paid = money(0)
    
    @property
    def interest_remaining(self) -> Decimal:
        return money(self.interest_due-self._interest_paid)
    
    @property
    def principal_remaining(self) -> Decimal:
        return money(self.principal_due-self._principal_paid)
    
    @property
    def unpaid_base(self) -> Decimal:
        # interest + principal unpaid - base penalty charge
        return money(self.interest_remaining+self.principal_remaining)
    
    @property
    def is_settled(self) -> bool:
        return (
            self.interest_remaining == 0
            and self.principal_remaining == 0
            and self.penalty_outstanding == 0
        )
        
    def pay_interest(self, amount: Decimal) -> None:
        self._interest_paid = money(self._interest_paid+amount)
        
    def pay_principal(self, amount: Decimal) -> None:
        self._principal_paid = money(self._principal_paid+amount)
        

class LoanLedger:
    def __init__(self, schedule: list[ScheduleRow], penalty_calc: PenaltyCalculator) -> None:
        self._states = [InstallmentState(row) for row in schedule]
        self._penalty_calc = penalty_calc
        
    def _due_states(self, as_of: date) -> list[InstallmentState]:
        return [s for s in self._states if s.due_date <= as_of]
    
    @staticmethod
    def _take(available: Decimal, owed: Decimal):
        # taking the smaller of avail/owed.
        taken = available if available < owed else owed
        if taken < 0:
            taken = money(0)
        return money(taken), money(available-taken)
    
    def outstanding_principal(self) -> Decimal:
        return money(sum((s.principal_remaining for s in self._states), money(0)))
    
    def past_due(self, as_of: date) -> Decimal:
        total = money(0)
        for s in self._due_states(as_of):
            total = money(total+s.interest_remaining+s.principal_remaining)
        return total
    
    def unpaid_penalty(self) -> Decimal:
        return money(sum((s.penalty_outstanding for s in self._states), money(0)))
    
    def _apply(self, state: InstallmentState, pay_date: date, remaining: Decimal):
        base = state.unpaid_base
        days = self._penalty_calc.days_late(state.due_date, pay_date)
        new_penalty = self._penalty_calc.penalty(base, state.due_date, pay_date)
        state.penalty_outstanding = money(state.penalty_outstanding+new_penalty)
        
        pen_paid, remaining = self._take(remaining, state.penalty_outstanding)
        state.penalty_outstanding = money(state.penalty_outstanding-pen_paid)
        
        int_paid, remaining = self._take(remaining, state.interest_remaining)
        state.pay_interest(int_paid)
        
        prin_paid, remaining = self._take(remaining, state.principal_remaining)
        state.pay_principal(prin_paid)
        
        alloc = Allocation(
            installment_no=state.number,
            penalty=pen_paid,
            interest=int_paid,
            principal=prin_paid,
            penalty_days=days if new_penalty > 0 else 0,
            penalty_base=base if new_penalty > 0 else money(0)
        )
        return alloc, remaining
    
    def post(self, payment: Payment) -> list[Allocation]:
        remaining = payment.amount
        allocations: list[Allocation] = []
        
        for state in self._due_states(payment.pay_date):
            if remaining <= 0:
                break
            if state.is_settled:
                continue
            alloc, remaining = self._apply(state, payment.pay_date, remaining)
            allocations.append(alloc)
        return allocations
            
            
            