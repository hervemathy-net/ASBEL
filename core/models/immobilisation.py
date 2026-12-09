"""
Modèle typé de Bien Immobilisé et Amortissements PCMN (Decimal)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
import datetime
from typing import Dict, Any

@dataclass
class BienImmobilise:
    designation: str
    date_acquisition: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    valeur_acquisition: Decimal = Decimal("0.00")
    duree_amortissement_annees: int = 5
    pcmn_code: str = "240000"

    def __post_init__(self):
        if not isinstance(self.valeur_acquisition, Decimal):
            self.valeur_acquisition = Decimal(str(self.valeur_acquisition or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def dotation_annuelle(self) -> Decimal:
        if self.duree_amortissement_annees <= 0:
            return Decimal("0.00")
        dot = self.valeur_acquisition / Decimal(str(self.duree_amortissement_annees))
        return dot.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @dotation_annuelle.setter
    def dotation_annuelle(self, val: Any):
        pass

    def to_dict(self) -> Dict[str, Any]:
        return {
            "designation": self.designation,
            "date_acquisition": self.date_acquisition,
            "valeur_acquisition": float(self.valeur_acquisition),
            "duree_amortissement_annees": self.duree_amortissement_annees,
            "pcmn_code": self.pcmn_code,
            "dotation_annuelle": float(self.dotation_annuelle)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BienImmobilise":
        return cls(
            designation=str(data.get("designation", "Équipement")),
            date_acquisition=str(data.get("date_acquisition", datetime.date.today().strftime("%Y-%m-%d"))),
            valeur_acquisition=Decimal(str(data.get("valeur_acquisition", 0.0) or 0.0)).quantize(Decimal("0.01")),
            duree_amortissement_annees=int(data.get("duree_amortissement_annees", 5)),
            pcmn_code=str(data.get("pcmn_code", "240000"))
        )
