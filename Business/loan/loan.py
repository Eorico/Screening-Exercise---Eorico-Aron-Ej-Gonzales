from datetime import date

from Models.models import LoanTerms, Payment
from Business.schedule.schedule import ScheduleBuilder
from Business.penalty.penalty import PenaltyCalculator
from Business.ledger.ledger import LoanLedger, Allocation

class Loan:
    def __init__(self, terms: LoanTerms, penalty_calc: PenaltyCalculator) -> None:
        self._schedule = ScheduleBuilder(terms).build()
        self._ledger = LoanLedger(self._schedule, penalty_calc)
        
    @property
    def schedule(self):
        return self._schedule
    
    def post_payment(self, payment: Payment) -> list[Allocation]:
        return self._ledger.post(payment)
    
    def outstanding_principal(self):
        return self._ledger.outstanding_principal()
    
    def past_due(self, as_of: date):
        return self._ledger.past_due(as_of)
    
    def unpaid_penalty(self):
        return self._ledger.unpaid_penalty()