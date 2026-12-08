from datetime import date
from decimal import Decimal

from Utilities.utilities import money

# Late Penalty, daily rate on the unpaid base, waived inside a grace period.
class PenaltyCalculator:
    def __init__(self, daily_rate: Decimal, grace_days: int) -> None:
        if daily_rate < 0:
            raise ValueError("Daily penalty rate cannot be negative.")
        if grace_days < 0:
            raise ValueError("Grace days cannot be negative.")
        self._daily_rate = daily_rate
        self._grace_days = grace_days
        
    def days_late(
        self,
        due_date: date, 
        pay_date: date
    ) -> int:
        return max((pay_date-due_date).days,0)
    
    def penalty(
        self,
        base: Decimal,
        due_date: date,
        pay_date: date
    ) -> Decimal:
        days = self.days_late(due_date, pay_date)
        if days <= self._grace_days:
            return money(0)
        return money(base*self._daily_rate*days)