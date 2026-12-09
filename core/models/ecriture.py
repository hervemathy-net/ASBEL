"""
Modèle typé d'Écriture Comptable ASB€L (Decimal et PCMN)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
import datetime
from typing import Optional, Dict, Any

@dataclass
class EcritureComptable:
    id_op: Optional[int] = None
    date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    tiers: str = "Divers"
    motif: str = "Opération comptable"
    categorie: str = "Général"
    pcmn_code: str = "610000"
    recette: Decimal = Decimal("0.00")
    depense: Decimal = Decimal("0.00")
    solde: Decimal = Decimal("0.00")
    compte: str = "Banque"
    note: str = ""
    pj: str = "—"

    def __post_init__(self):
        if not isinstance(self.recette, Decimal):
            self.recette = Decimal(str(self.recette or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not isinstance(self.depense, Decimal):
            self.depense = Decimal(str(self.depense or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not isinstance(self.solde, Decimal):
            self.solde = Decimal(str(self.solde or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def est_recette(self) -> bool:
        return self.recette > Decimal("0.00")

    @est_recette.setter
    def est_recette(self, val: bool):
        pass

    @property
    def montant_net(self) -> Decimal:
        return self.recette - self.depense

    @montant_net.setter
    def montant_net(self, val: Any):
        val_dec = Decimal(str(val or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if val_dec >= Decimal("0.00"):
            self.recette = val_dec
            self.depense = Decimal("0.00")
        else:
            self.recette = Decimal("0.00")
            self.depense = abs(val_dec)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id_op": self.id_op,
            "date": self.date,
            "tiers": self.tiers,
            "motif": self.motif,
            "categorie": self.categorie,
            "pcmn_code": self.pcmn_code,
            "recette": float(self.recette),
            "depense": float(self.depense),
            "solde": float(self.solde),
            "compte": self.compte,
            "note": self.note,
            "pj": self.pj
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EcritureComptable":
        return cls(
            id_op=data.get("id_op"),
            date=str(data.get("date", datetime.date.today().strftime("%Y-%m-%d"))),
            tiers=str(data.get("tiers", "Divers")),
            motif=str(data.get("motif", "Opération comptable")),
            categorie=str(data.get("categorie", data.get("sous_categorie", "Général"))),
            pcmn_code=str(data.get("pcmn_code", "700000" if float(data.get("recette", 0) or 0) > 0 else "610000")),
            recette=Decimal(str(data.get("recette", 0.0) or 0.0)).quantize(Decimal("0.01")),
            depense=Decimal(str(data.get("depense", 0.0) or 0.0)).quantize(Decimal("0.01")),
            solde=Decimal(str(data.get("solde", 0.0) or 0.0)).quantize(Decimal("0.01")),
            compte=str(data.get("compte", data.get("mode", "Banque"))),
            note=str(data.get("note", "")),
            pj=str(data.get("pj", "—"))
        )
