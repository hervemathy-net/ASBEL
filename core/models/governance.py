"""
Governance models — Typed models of general assemblies and their resolutions
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AssemblyResolution:
    """
    One resolution voted during an assembly.

    Attributes:
        title: Short title of the resolution.
        description: Full text of the resolution.
        status: Outcome ("Approuvée", "Rejetée" or "Reportée").
        majority: Majority obtained (e.g. "Unanimité").
    """

    title: str
    description: str = ""
    status: str = "Approuvée"
    majority: str = "Unanimité"

    def to_dict(self) -> dict[str, Any]:
        """Serialize the resolution to a JSON-compatible dictionary."""
        return {"title": self.title, "description": self.description, "status": self.status, "majority": self.majority}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AssemblyResolution":
        """Build a resolution from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            title=str(data.get("title", "Résolution")),
            description=str(data.get("description", "")),
            status=str(data.get("status", "Approuvée")),
            majority=str(data.get("majority", "Unanimité")),
        )


@dataclass
class GeneralAssembly:
    """
    One general assembly (or board meeting).

    Attributes:
        assembly_type: "AGO" (ordinary general assembly) or "AGE" (extraordinary general assembly).
        meeting_date: Meeting date, ISO format (YYYY-MM-DD).
        location: Place of the meeting.
        members_present: Number of members attending.
        members_represented: Number of members represented by proxy.
        registry_status: Filing status at the registry ("À déposer", "Déposé" or "Non requis").
        body: Body or participants of the meeting (e.g. "Membres Effectifs et Administrateurs").
    """

    assembly_type: str = "AGO"
    meeting_date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    location: str = "Siège Social"
    members_present: int = 0
    members_represented: int = 0
    registry_status: str = "À déposer"
    body: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize the assembly to a JSON-compatible dictionary."""
        return {
            "assembly_type": self.assembly_type,
            "meeting_date": self.meeting_date,
            "location": self.location,
            "members_present": self.members_present,
            "members_represented": self.members_represented,
            "registry_status": self.registry_status,
            "body": self.body,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GeneralAssembly":
        """Build an assembly from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            assembly_type=str(data.get("assembly_type", "AGO")),
            meeting_date=str(data.get("meeting_date", datetime.date.today().strftime("%Y-%m-%d"))),
            location=str(data.get("location", "Siège Social")),
            members_present=int(data.get("members_present", 0)),
            members_represented=int(data.get("members_represented", 0)),
            registry_status=str(data.get("registry_status", "À déposer")),
            body=str(data.get("body", "")),
        )
