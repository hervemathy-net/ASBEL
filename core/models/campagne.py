"""
Modèle typé de Commande et Campagne
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any

@dataclass
class CommandeCampagne:
    ref: str
    nom: str
    montant: Decimal = Decimal("0.00")
    statut: str = "En cours"

    def __post_init__(self):
        if not isinstance(self.montant, Decimal):
            self.montant = Decimal(str(self.montant or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ref": self.ref,
            "nom": self.nom,
            "montant": float(self.montant),
            "statut": self.statut
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CommandeCampagne":
        return cls(
            ref=str(data.get("ref", "")),
            nom=str(data.get("nom", "")),
            montant=Decimal(str(data.get("montant", 0.0) or 0.0)).quantize(Decimal("0.01")),
            statut=str(data.get("statut", "En cours"))
        )
