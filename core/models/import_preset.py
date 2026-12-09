"""
CsvImportModel — Typed model of a bank statement CSV import preset
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class CsvImportModel:
    """
    Column mapping of a bank statement CSV export.

    Attributes:
        name: Name of the preset (e.g. the bank name).
        delimiter: Column separator of the file.
        has_header: True when the first line is a header.
        col_date: Column index of the operation date.
        col_counterparty: Column index of the counterparty.
        col_reason: Column index of the reason / communication.
        col_amount: Column index of the signed amount (single-column mode).
        col_debit: Column index of the debit amount (two-column mode).
        col_credit: Column index of the credit amount (two-column mode).
        col_balance: Column index of the running balance.
        encoding: Text encoding of the file.
    """

    name: str
    delimiter: str = ";"
    has_header: bool = True
    col_date: int = 0
    col_counterparty: int = 1
    col_reason: int = 2
    col_amount: int = 3
    col_debit: int = -1
    col_credit: int = -1
    col_balance: int = -1
    encoding: str = "utf-8"

    def to_dict(self) -> dict[str, Any]:
        """Serialize the preset to a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "delimiter": self.delimiter,
            "has_header": self.has_header,
            "col_date": self.col_date,
            "col_counterparty": self.col_counterparty,
            "col_reason": self.col_reason,
            "col_amount": self.col_amount,
            "col_debit": self.col_debit,
            "col_credit": self.col_credit,
            "col_balance": self.col_balance,
            "encoding": self.encoding,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CsvImportModel":
        """Build a preset from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            name=str(data.get("name", "Modèle Personnalisé")),
            delimiter=str(data.get("delimiter", ";")),
            has_header=bool(data.get("has_header", True)),
            col_date=int(data.get("col_date", 0)),
            col_counterparty=int(data.get("col_counterparty", 1)),
            col_reason=int(data.get("col_reason", 2)),
            col_amount=int(data.get("col_amount", 3)),
            col_debit=int(data.get("col_debit", -1)),
            col_credit=int(data.get("col_credit", -1)),
            col_balance=int(data.get("col_balance", -1)),
            encoding=str(data.get("encoding", "utf-8")),
        )
