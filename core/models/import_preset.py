"""
Modèle typé de Modèle d'Importation Bancaire CSV/OFX
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class ModeleImportationCSV:
    name: str
    delimiter: str = ";"
    has_header: bool = True
    col_date: int = 0
    col_tiers: int = 1
    col_motif: int = 2
    col_amount: int = 3
    col_debit: int = -1
    col_credit: int = -1
    col_solde: int = -1
    encoding: str = "utf-8"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "delimiter": self.delimiter,
            "has_header": self.has_header,
            "col_date": self.col_date,
            "col_tiers": self.col_tiers,
            "col_motif": self.col_motif,
            "col_amount": self.col_amount,
            "col_debit": self.col_debit,
            "col_credit": self.col_credit,
            "col_solde": self.col_solde,
            "encoding": self.encoding
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ModeleImportationCSV":
        return cls(
            name=str(data.get("name", "Modèle Personnalisé")),
            delimiter=str(data.get("delimiter", ";")),
            has_header=bool(data.get("has_header", True)),
            col_date=int(data.get("col_date", 0)),
            col_tiers=int(data.get("col_tiers", 1)),
            col_motif=int(data.get("col_motif", 2)),
            col_amount=int(data.get("col_amount", 3)),
            col_debit=int(data.get("col_debit", -1)),
            col_credit=int(data.get("col_credit", -1)),
            col_solde=int(data.get("col_solde", -1)),
            encoding=str(data.get("encoding", "utf-8"))
        )
