from datetime import date
from decimal import Decimal

from Models.models import *
from Utilities.utilities import money, add_months

class ScheduleBuilder:
    def __init__(self, terms: LoanTerms) -> None:
        self._terms = terms # private
        
    def _installment_amount(self) -> Decimal:
        p, r, n = self._terms.principal, self._terms.monthly_rate, self._terms.term_months
        if r == 0:
            return money(p/n)
        factor = Decimal(1) - (Decimal(1)+r)**(-n)
        return money(p*r/factor)
    
    def build(self) -> list[ScheduleRow]:
        rows: list[ScheduleRow] = []
        installment = self._installment_amount()
        balance = self._terms.principal
        r, n = self._terms.monthly_rate, self._terms.term_months
        
        for i in range(1, n+1):
            due = add_months(self._terms.first_due_date, i-1)
            interest = money(balance*r)
            if i == n: # last installment clears the principal
                principal = balance
                installment_i = money(principal+interest)
            else:
                principal = money(installment-interest)
                installment_i = installment
            balance = money(balance-principal)
            rows.append(ScheduleRow(i, due, installment_i, interest, principal, balance))
        return rows