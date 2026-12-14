"""
JournalEntry — Typed accounting entry of the ASB€L journal (Decimal amounts and PCMN code)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

# Language-independent codes of the treasury accounts stored in ``JournalEntry.account``.
ACCOUNT_BANK = "bank"
ACCOUNT_CASH = "cash"


@dataclass
class JournalEntry:
    """
    One line of the journal: an income or an expense.

    Amounts are always ``Decimal`` quantized to 2 decimals (ROUND_HALF_UP).

    Attributes:
        entry_id: Optional unique identifier of the entry.
        date: Operation date, ISO format (YYYY-MM-DD).
        counterparty: Third party concerned (supplier, customer, member...).
        reason: Main reason (nature) of the operation.
        category: Sub-category attached to the reason.
        pcmn_code: Account code of the Belgian standard chart of accounts (PCMN).
        income: Amount received (0.00 for an expense).
        expense: Amount paid (0.00 for an income).
        balance: Account balance after the operation, when provided by a bank statement.
        account: Treasury account used (``ACCOUNT_BANK`` or ``ACCOUNT_CASH``).
        note: Free remark.
        supporting_doc: File name of the supporting document, or "—" when there is none.
        number: Sequential order number of the entry in the journal ("" until assigned by the view).
    """

    entry_id: int | None = None
    date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    counterparty: str = ""
    reason: str = ""
    category: str = ""
    pcmn_code: str = "610000"
    income: Decimal = Decimal("0.00")
    expense: Decimal = Decimal("0.00")
    balance: Decimal = Decimal("0.00")
    account: str = ACCOUNT_BANK
    note: str = ""
    supporting_doc: str = "—"
    number: str = ""

    def __post_init__(self):
        """Coerce the amounts to ``Decimal`` quantized to 2 decimals."""
        if not isinstance(self.income, Decimal):
            self.income = Decimal(str(self.income or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not isinstance(self.expense, Decimal):
            self.expense = Decimal(str(self.expense or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not isinstance(self.balance, Decimal):
            self.balance = Decimal(str(self.balance or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def is_income(self) -> bool:
        """True when the entry is an income (strictly positive ``income``)."""
        return self.income > Decimal("0.00")

    @is_income.setter
    def is_income(self, value: bool):
        """Derived value: assignment is ignored (set ``income`` or ``expense`` instead)."""

    @property
    def net_amount(self) -> Decimal:
        """Signed amount of the entry: income minus expense."""
        return self.income - self.expense

    @net_amount.setter
    def net_amount(self, value: Any):
        """
        Set the amount from a signed value.

        A positive (or zero) value becomes an income, a negative value becomes an expense.
        """
        amount = Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if amount >= Decimal("0.00"):
            self.income = amount
            self.expense = Decimal("0.00")
        else:
            self.income = Decimal("0.00")
            self.expense = abs(amount)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the entry to a JSON-compatible dictionary (amounts as floats)."""
        return {
            "entry_id": self.entry_id,
            "date": self.date,
            "counterparty": self.counterparty,
            "reason": self.reason,
            "category": self.category,
            "pcmn_code": self.pcmn_code,
            "income": float(self.income),
            "expense": float(self.expense),
            "balance": float(self.balance),
            "account": self.account,
            "note": self.note,
            "supporting_doc": self.supporting_doc,
            "number": self.number,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JournalEntry":
        """
        Build an entry from a dictionary produced by ``to_dict`` (or read from ``journal.json``).

        Missing keys fall back to the defaults of the dataclass. When no PCMN code is given,
        it defaults to 700000 for an income and 610000 for an expense.
        """
        return cls(
            entry_id=data.get("entry_id"),
            date=str(data.get("date", datetime.date.today().strftime("%Y-%m-%d"))),
            counterparty=str(data.get("counterparty", "")),
            reason=str(data.get("reason", "")),
            category=str(data.get("category", "")),
            pcmn_code=str(data.get("pcmn_code", "700000" if float(data.get("income", 0) or 0) > 0 else "610000")),
            income=Decimal(str(data.get("income", 0.0) or 0.0)).quantize(Decimal("0.01")),
            expense=Decimal(str(data.get("expense", 0.0) or 0.0)).quantize(Decimal("0.01")),
            balance=Decimal(str(data.get("balance", 0.0) or 0.0)).quantize(Decimal("0.01")),
            account=str(data.get("account", ACCOUNT_BANK)),
            note=str(data.get("note", "")),
            supporting_doc=str(data.get("supporting_doc", "—")),
            number=str(data.get("number", "")),
        )
