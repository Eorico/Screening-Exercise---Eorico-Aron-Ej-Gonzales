from decimal import Decimal
from rich.console import Console
from rich.table import Table
from pyfiglet import Figlet

from Business.ledger.ledger import Allocation
from Models.models import Payment, ScheduleRow

class ConsoleReport:
    def __init__(self, console: Console | None = None) -> None:
        self._console = console or Console()

    def banner(self, text: str) -> None:
        figlet = Figlet(font="slant")
        self._console.print(f"[bold cyan]{figlet.renderText(text)}[/bold cyan]")

    def schedule_table(self, rows: list[ScheduleRow]) -> None:
        table = Table(title="Amortization Schedule", header_style="bold magenta")
        for col in ("#", "Due Date", "Installment", "Interest", "Principal", "Balance"):
            table.add_column(col, justify="right")

        tot_pay = tot_int = tot_prin = Decimal("0.00")
        for r in rows:
            tot_pay += r.installment
            tot_int += r.interest
            tot_prin += r.principal
            table.add_row(str(r.number), r.due_date.isoformat(),
                          f"{r.installment:,.2f}", f"{r.interest:,.2f}",
                          f"{r.principal:,.2f}", f"{r.balance:,.2f}")

        table.add_section()
        table.add_row("", "TOTAL", f"{tot_pay:,.2f}", f"{tot_int:,.2f}",
                      f"{tot_prin:,.2f}", "")
        self._console.print(table)

    def allocation_report(self, payment: Payment, allocations: list[Allocation]) -> None:
        table = Table(
            title=f"Payment {payment.pay_date.isoformat()}  —  {payment.amount:,.2f}",
            header_style="bold green",
        )
        for col in ("Inst #", "Penalty", "Interest", "Principal", "Pen. Days", "Pen. Base"):
            table.add_column(col, justify="right")
        for a in allocations:
            table.add_row(str(a.installment_no), f"{a.penalty:,.2f}",
                          f"{a.interest:,.2f}", f"{a.principal:,.2f}",
                          str(a.penalty_days), f"{a.penalty_base:,.2f}")
        self._console.print(table)

    def summary(self, outstanding: Decimal, past_due: Decimal, unpaid_penalty: Decimal) -> None:
        table = Table(title="Status after April 25, 2027", header_style="bold yellow")
        table.add_column("Metric")
        table.add_column("Amount", justify="right")
        table.add_row("Outstanding principal", f"{outstanding:,.2f}")
        table.add_row("Past-due amount", f"{past_due:,.2f}")
        table.add_row("Unpaid penalty", f"{unpaid_penalty:,.2f}")
        self._console.print(table)