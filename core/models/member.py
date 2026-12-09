"""
Modèle typé de Membre ASBL (Cotisation et Identité)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


@dataclass
class MembreASBL:
    nom: str
    qualite: str = "Membre Effectif"
    email: str = ""
    telephone: str = ""
    adresse: str = ""
    date_admission: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    cotisation_montant: Decimal = Decimal("25.00")
    statut_cotisation: str = "Payé"

    def __post_init__(self):
        if not isinstance(self.cotisation_montant, Decimal):
            self.cotisation_montant = Decimal(str(self.cotisation_montant or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def to_dict(self) -> dict[str, Any]:
        return {
            "nom": self.nom,
            "qualite": self.qualite,
            "email": self.email,
            "telephone": self.telephone,
            "adresse": self.adresse,
            "date_admission": self.date_admission,
            "cotisation_montant": float(self.cotisation_montant),
            "statut_cotisation": self.statut_cotisation,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MembreASBL":
        return cls(
            nom=str(data.get("nom", "Membre")),
            qualite=str(data.get("qualite", "Membre Effectif")),
            email=str(data.get("email", "")),
            telephone=str(data.get("telephone", "")),
            adresse=str(data.get("adresse", "")),
            date_admission=str(data.get("date_admission", datetime.date.today().strftime("%Y-%m-%d"))),
            cotisation_montant=Decimal(str(data.get("cotisation_montant", 25.0) or 25.0)).quantize(Decimal("0.01")),
            statut_cotisation=str(data.get("statut_cotisation", "Payé")),
        )
