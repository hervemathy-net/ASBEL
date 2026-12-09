"""
Modèles typés de Gouvernance et Procès-Verbaux d'AG
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass, field
import datetime
from typing import Dict, Any, List

@dataclass
class ResolutionAG:
    titre: str
    description: str = ""
    statut: str = "Approuvée"  # Approuvée / Rejetée / Reportée
    majorite: str = "Unanimité"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "titre": self.titre,
            "description": self.description,
            "statut": self.statut,
            "majorite": self.majorite
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ResolutionAG":
        return cls(
            titre=str(data.get("titre", "Résolution")),
            description=str(data.get("description", "")),
            statut=str(data.get("statut", "Approuvée")),
            majorite=str(data.get("majorite", "Unanimité"))
        )

@dataclass
class AssembleeGenerale:
    type_ag: str = "AGO"  # AGO (Ordinaire) / AGE (Extraordinaire)
    date_reunion: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    lieu: str = "Siège Social"
    membres_presents: int = 0
    membres_representes: int = 0
    statut_greffe: str = "À déposer"  # À déposer / Déposé / Non requis

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type_ag": self.type_ag,
            "date_reunion": self.date_reunion,
            "lieu": self.lieu,
            "membres_presents": self.membres_presents,
            "membres_representes": self.membres_representes,
            "statut_greffe": self.statut_greffe
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AssembleeGenerale":
        return cls(
            type_ag=str(data.get("type_ag", "AGO")),
            date_reunion=str(data.get("date_reunion", datetime.date.today().strftime("%Y-%m-%d"))),
            lieu=str(data.get("lieu", "Siège Social")),
            membres_presents=int(data.get("membres_presents", 0)),
            membres_representes=int(data.get("membres_representes", 0)),
            statut_greffe=str(data.get("statut_greffe", "À déposer"))
        )
