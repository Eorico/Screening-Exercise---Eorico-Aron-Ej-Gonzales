from datetime import date
from decimal import Decimal

from Models.models import LoanTerms
from Business.schedule.schedule import ScheduleBuilder
from Business.penalty.penalty import PenaltyCalculator


def make_terms() -> LoanTerms:
    return LoanTerms(
        principal=Decimal("100000.00"),
        monthly_rate=Decimal("0.02"),
        term_months=12,
        release_date=date(2027, 1, 15),
        first_due_date=date(2027, 2, 15),
    )


def test_installment_amount():
    rows = ScheduleBuilder(make_terms()).build()
    assert rows[0].installment == Decimal("9455.96")


def test_last_installment_ends_at_zero():
    rows = ScheduleBuilder(make_terms()).build()
    assert rows[-1].balance == Decimal("0.00")


def test_grace_period_waives_penalty():
    calc = PenaltyCalculator(Decimal("0.001"), grace_days=3)
    pen = calc.penalty(Decimal("4455.96"), date(2027, 3, 15), date(2027, 3, 18))  # 3 days
    assert pen == Decimal("0.00")


def test_penalty_after_grace():
    calc = PenaltyCalculator(Decimal("0.001"), grace_days=3)
    pen = calc.penalty(Decimal("9455.96"), date(2027, 4, 15), date(2027, 4, 25))  # 10 days
    assert pen == Decimal("94.56")