"""
Modèle typé d'Échéance Légale et Réglementaire Belge
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class EcheanceLegale:
    ech: str
    titre: str
    dest: str
    statut: str = "À réaliser"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ech": self.ech,
            "titre": self.titre,
            "dest": self.dest,
            "statut": self.statut
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EcheanceLegale":
        return cls(
            ech=str(data.get("ech", "")),
            titre=str(data.get("titre", "")),
            dest=str(data.get("dest", "")),
            statut=str(data.get("statut", "À réaliser"))
        )
