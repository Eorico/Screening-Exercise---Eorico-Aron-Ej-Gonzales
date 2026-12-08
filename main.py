import utils.session
from datetime import date
from decimal import Decimal

from Models.models import LoanTerms, Payment
from Business.penalty.penalty import PenaltyCalculator
from Business.loan.loan import Loan
from Business.report.report import ConsoleReport


"""
Loan inputs
- Principal (amount released): PHP 100,000.00
- Interest rate: 2% per month, on the diminishing (outstanding) principal balance
- Term: 12 monthly installments
- Release date: January 15, 2027
- Installment due dates: the 15th of each month, first due February 15, 2027, last due January 15, 2028
"""
def build_loan() -> Loan:
    terms = LoanTerms(
        principal=Decimal("100000.00"),
        monthly_rate=Decimal("0.02"),
        term_months=12,
        release_date=date(2027, 1, 15),
        first_due_date=date(2027, 2, 15),
    )
    penalty_calc = PenaltyCalculator(daily_rate=Decimal("0.001"), grace_days=3)
    return Loan(terms, penalty_calc)

def main() -> None:
    loan = build_loan()
    report = ConsoleReport()
    report.banner("Loan Calc (Eorico Screening Exercise)")
    report.schedule_table(loan.schedule)
    
    """
    Payments to post
    1. February 15, 2027 - the full installment amount (on time)
    2. March 15, 2027 - PHP 5,000.00 (partial payment, on the due date)
    3. April 25, 2027 - PHP 12,000.00 (late payment)
    """
    payments = [
        Payment(date(2027, 2, 15), Decimal("9455.96")),    
        Payment(date(2027, 3, 15), Decimal("5000.00")),   
        Payment(date(2027, 4, 25), Decimal("12000.00")), 
    ]
    
    for payment in payments:
        report.allocation_report(payment, loan.post_payment(payment))
        
    report.summary(
        loan.outstanding_principal(),
        loan.past_due(date(2027, 4, 25)),
        loan.unpaid_penalty()
    )
    
if __name__ == "__main__":
    main()