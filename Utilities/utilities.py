from decimal import Decimal, ROUND_HALF_UP
from datetime import date

CENTS = Decimal("0.01")

# Money helper function, where every money value is a Decimal, rounded half-up to 2 places.
def money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENTS, rounding=ROUND_HALF_UP)

def add_months(start: date, months: int) -> date:
    # Returning start to shifted forward by N months, due 15th
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1 
    return date(year, month, start.day)
    