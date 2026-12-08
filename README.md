# Screening Exercise — Loan Schedule and Payments

A terminal loan calculator (Rich + PyFiglet) that builds an amortization
schedule on a diminishing balance, posts payments, and charges a late penalty.

Author: Eorico Aron Ej M. Gonzales

I utilize Claude for my AI assistance in creating and executing the Screening Exercise.
It helps me in debuggin, solving, and thinking best practices at the same time good approaches.

## Overview

- Principal: PHP 100,000.00
- Interest: 2% per month on the outstanding (diminishing) principal
- Term: 12 equal monthly installments
- Release: January 15, 2027 — first due February 15, 2027, last due January 15, 2028
- Penalty: 0.1% per day on the unpaid (interest + principal) of an overdue
  installment, with a 3-day grace period
- All money is `decimal.Decimal`, rounded half-up to 2 decimals

## Project structure

```
SCREENING EXERCISE (LOAN SYSTEM)/
├── main.py                       # Entry point: builds the loan, posts payments, prints reports
├── Models/
│   └── models.py                 # LoanTerms, ScheduleRow, Payment, Allocation (frozen dataclasses + validation)
├── Utilities/
│   └── utilities.py              # money() rounding helper, add_months() date helper
├── Business/
│   ├── schedule/schedule.py      # ScheduleBuilder — builds the amortization schedule
│   ├── penalty/penalty.py        # PenaltyCalculator — daily penalty with grace period
│   ├── ledger/ledger.py          # InstallmentState + LoanLedger — payment posting & allocation
│   ├── loan/loan.py              # Loan — facade tying schedule + ledger together
│   ├── report/report.py          # ConsoleReport — Rich/PyFiglet presentation
│   └── money/                    # (reserved, empty)
├── Test/
│   └── test.py                   # pytest: installment amount, final balance, grace/penalty
├── requirements.txt
└── README.md
```

No `__init__.py` files are used; the top-level folders act as namespace
packages. All imports are absolute from the project root
(e.g. `from Business.schedule.schedule import ScheduleBuilder`), so the
program and tests must be run **from the project root**.

## How to run

From the project root, with the virtual environment active:

```powershell
# install dependencies
pip install -r requirements.txt
# or, if the requirements file encoding gives trouble:
pip install rich pyfiglet pytest

# run the program
py main.py

# run the tests  (use -m so the project root is on sys.path)
py -m pytest Test/test.py -v
```

Note: run the tests with `py -m pytest` (not a bare `pytest`). Because there
are no `__init__.py` files, only the `-m` form puts the project root on the
import path so `Models`, `Business`, and `Utilities` resolve.

## Design notes (OOP / SOLID / DRY)

- Single Responsibility — one concern per module: data shapes (`Models`),
  rounding/date helpers (`Utilities`), schedule math, penalty rule, payment
  ledger, orchestration (`Loan`), and presentation (`ConsoleReport`).
- Open/Closed — the penalty rule lives only in `PenaltyCalculator`; changing
  how penalties work touches that class alone.
- Dependency Inversion — `LoanLedger` and `Loan` receive a `PenaltyCalculator`;
  they never construct one. `main.py` is the single composition root that wires
  concrete values together.
- DRY — rounding exists only in `money()`; "pay up to what is owed" exists only
  in `LoanLedger._take()`.
- Validation — invalid `LoanTerms` or `Payment` cannot be constructed; each
  raises `ValueError` in `__post_init__`.

## Assumptions

- "Outstanding principal" = original principal minus principal actually paid.
- "Past-due amount" = unpaid interest + principal of installments already due
  as of the given date; penalty is tracked and reported separately.
- Penalty is computed only on a payment date, on the unpaid base at that moment;
  no new penalty accrues between payment dates until the next payment is posted.
- Days late = calendar days from the due date. A payment 3 days or less late is
  waived; after that the penalty counts from the due date itself.
- The schedule never changes; partial/late payments do not re-amortize it.

## Time spent

About ____ minutes.

## Program output

Terminal output of `py main.py`:

![Program output](assets/sample-output.png)

### Amortization schedule

| #  | Due Date   | Installment | Interest  | Principal  | Balance   |
|----|------------|-------------|-----------|------------|-----------|
| 1  | 2027-02-15 | 9,455.96    | 2,000.00  | 7,455.96   | 92,544.04 |
| 2  | 2027-03-15 | 9,455.96    | 1,850.88  | 7,605.08   | 84,938.96 |
| 3  | 2027-04-15 | 9,455.96    | 1,698.78  | 7,757.18   | 77,181.78 |
| 4  | 2027-05-15 | 9,455.96    | 1,543.64  | 7,912.32   | 69,269.46 |
| 5  | 2027-06-15 | 9,455.96    | 1,385.39  | 8,070.57   | 61,198.89 |
| 6  | 2027-07-15 | 9,455.96    | 1,223.98  | 8,231.98   | 52,966.91 |
| 7  | 2027-08-15 | 9,455.96    | 1,059.34  | 8,396.62   | 44,570.29 |
| 8  | 2027-09-15 | 9,455.96    | 891.41    | 8,564.55   | 36,005.74 |
| 9  | 2027-10-15 | 9,455.96    | 720.11    | 8,735.85   | 27,269.89 |
| 10 | 2027-11-15 | 9,455.96    | 545.40    | 8,910.56   | 18,359.33 |
| 11 | 2027-12-15 | 9,455.96    | 367.19    | 9,088.77   | 9,270.56  |
| 12 | 2028-01-15 | 9,455.97    | 185.41    | 9,270.56   | 0.00      |
| **TOTAL** |     | **113,471.53** | **13,471.53** | **100,000.00** | |

### Payment allocations

Payment 2027-02-15 — 9,455.96

| Inst # | Penalty | Interest | Principal | Pen. Days | Pen. Base |
|--------|---------|----------|-----------|-----------|-----------|
| 1      | 0.00    | 2,000.00 | 7,455.96  | 0         | 0.00      |

Payment 2027-03-15 — 5,000.00

| Inst # | Penalty | Interest | Principal | Pen. Days | Pen. Base |
|--------|---------|----------|-----------|-----------|-----------|
| 2      | 0.00    | 1,850.88 | 3,149.12  | 0         | 0.00      |

Payment 2027-04-25 — 12,000.00

| Inst # | Penalty | Interest | Principal | Pen. Days | Pen. Base |
|--------|---------|----------|-----------|-----------|-----------|
| 2      | 182.69  | 0.00     | 4,455.96  | 41        | 4,455.96  |
| 3      | 94.56   | 1,698.78 | 5,568.01  | 10        | 9,455.96  |

### Status after April 25, 2027

| Metric                | Amount    |
|-----------------------|-----------|
| Outstanding principal | 79,370.95 |
| Past-due amount       | 2,189.17  |
| Unpaid penalty        | 0.00      |

## Tests

`Test/test.py` covers the three required cases plus one extra:

- `test_installment_amount` — first installment equals 9,455.96
- `test_last_installment_ends_at_zero` — final balance is exactly 0.00
- `test_grace_period_waives_penalty` — a payment 3 days late incurs no penalty
- `test_penalty_after_grace` — a payment 10 days late is penalized (94.56)

