"""
Modèles typés pour la Caisse et Comptoir Vente (Decimal)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
import datetime
from typing import List, Dict, Any, Optional

@dataclass
class ProduitCatalogue:
    name: str
    price: Decimal = Decimal("0.00")
    category: str = "Général"

    def __post_init__(self):
        if not isinstance(self.price, Decimal):
            try:
                self.price = Decimal(str(self.price or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.price = Decimal("0.00")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "price": float(self.price),
            "category": self.category
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProduitCatalogue":
        return cls(
            name=str(data.get("name", data.get("nom", "Article"))),
            price=Decimal(str(data.get("price", data.get("prix", 0.0)) or 0.0)).quantize(Decimal("0.01")),
            category=str(data.get("category", data.get("categorie", "Général")))
        )

@dataclass
class TicketVente:
    ticket_id: str = ""
    timestamp: str = field(default_factory=lambda: datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    mode: str = "Cash"  # Cash / QR SEPA
    total: Decimal = Decimal("0.00")
    detail: str = ""
    quantite_tickets: int = 1

    def __post_init__(self):
        if not isinstance(self.total, Decimal):
            try:
                self.total = Decimal(str(self.total or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.total = Decimal("0.00")

    @property
    def numero(self) -> str:
        return self.ticket_id

    @numero.setter
    def numero(self, val: str):
        self.ticket_id = str(val or "")

    @property
    def horodatage(self) -> str:
        return self.timestamp

    @horodatage.setter
    def horodatage(self, val: str):
        self.timestamp = str(val or "")

    @property
    def montant(self) -> Decimal:
        return self.total

    @montant.setter
    def montant(self, val: Any):
        try:
            self.total = Decimal(str(val or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except Exception:
            self.total = Decimal("0.00")

    @property
    def description(self) -> str:
        return self.detail

    @description.setter
    def description(self, val: str):
        self.detail = str(val or "")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ticket_id": self.ticket_id,
            "numero": self.ticket_id,
            "timestamp": self.timestamp,
            "horodatage": self.timestamp,
            "mode": self.mode,
            "total": float(self.total),
            "montant": float(self.total),
            "detail": self.detail,
            "description": self.detail,
            "quantite_tickets": self.quantite_tickets
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TicketVente":
        t_id = str(data.get("ticket_id", data.get("numero", "")))
        t_stamp = str(data.get("timestamp", data.get("horodatage", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))))
        mode_val = str(data.get("mode", "Cash"))
        tot_val = Decimal(str(data.get("total", data.get("montant", 0.0)) or 0.0)).quantize(Decimal("0.01"))
        det_val = str(data.get("detail", data.get("description", "")))
        q_val = int(data.get("quantite_tickets", 1))
        return cls(
            ticket_id=t_id,
            timestamp=t_stamp,
            mode=mode_val,
            total=tot_val,
            detail=det_val,
            quantite_tickets=q_val
        )

@dataclass
class SessionComptoir:
    event_name: str = "Comptoir"
    date_ouverture: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    fond_caisse_initial: Decimal = Decimal("0.00")
    fond_caisse_final_compte: Decimal = Decimal("0.00")
    total_recettes_cash: Decimal = Decimal("0.00")
    total_recettes_qr: Decimal = Decimal("0.00")
    statut: str = "Ouverte"  # Ouverte / Clôturée

    def __post_init__(self):
        if not isinstance(self.fond_caisse_initial, Decimal):
            try:
                self.fond_caisse_initial = Decimal(str(self.fond_caisse_initial or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.fond_caisse_initial = Decimal("0.00")
        if not isinstance(self.fond_caisse_final_compte, Decimal):
            try:
                self.fond_caisse_final_compte = Decimal(str(self.fond_caisse_final_compte or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.fond_caisse_final_compte = Decimal("0.00")
        if not isinstance(self.total_recettes_cash, Decimal):
            try:
                self.total_recettes_cash = Decimal(str(self.total_recettes_cash or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.total_recettes_cash = Decimal("0.00")
        if not isinstance(self.total_recettes_qr, Decimal):
            try:
                self.total_recettes_qr = Decimal(str(self.total_recettes_qr or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.total_recettes_qr = Decimal("0.00")

    @property
    def total_recettes_globales(self) -> Decimal:
        return self.total_recettes_cash + self.total_recettes_qr

    @total_recettes_globales.setter
    def total_recettes_globales(self, val: Any):
        pass

    @property
    def solde_theorique_cash(self) -> Decimal:
        return self.fond_caisse_initial + self.total_recettes_cash

    @solde_theorique_cash.setter
    def solde_theorique_cash(self, val: Any):
        pass

    @property
    def ecart_caisse(self) -> Decimal:
        return self.fond_caisse_final_compte - self.solde_theorique_cash

    @ecart_caisse.setter
    def ecart_caisse(self, val: Any):
        pass

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_name": self.event_name,
            "evenement": self.event_name,
            "date_ouverture": self.date_ouverture,
            "fond_caisse_initial": float(self.fond_caisse_initial),
            "fond_initial": float(self.fond_caisse_initial),
            "fond_caisse_final_compte": float(self.fond_caisse_final_compte),
            "total_recettes_cash": float(self.total_recettes_cash),
            "total_recettes_qr": float(self.total_recettes_qr),
            "statut": self.statut
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionComptoir":
        return cls(
            event_name=str(data.get("event_name", data.get("evenement", "Comptoir"))),
            date_ouverture=str(data.get("date_ouverture", datetime.date.today().strftime("%Y-%m-%d"))),
            fond_caisse_initial=Decimal(str(data.get("fond_caisse_initial", data.get("fond_initial", 0.0)) or 0.0)).quantize(Decimal("0.01")),
            fond_caisse_final_compte=Decimal(str(data.get("fond_caisse_final_compte", 0.0) or 0.0)).quantize(Decimal("0.01")),
            total_recettes_cash=Decimal(str(data.get("total_recettes_cash", 0.0) or 0.0)).quantize(Decimal("0.01")),
            total_recettes_qr=Decimal(str(data.get("total_recettes_qr", 0.0) or 0.0)).quantize(Decimal("0.01")),
            statut=str(data.get("statut", "Ouverte"))
        )
