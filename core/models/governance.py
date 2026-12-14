"""
Governance models — Typed models of general assemblies and their resolutions
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from typing import Any

# Language-independent codes of the filing status of an assembly at the registry.
REGISTRY_TO_FILE = "to_file"
REGISTRY_FILED = "filed"
REGISTRY_NOT_REQUIRED = "not_required"

# Language-independent codes of the outcome of a resolution.
RESOLUTION_APPROVED = "approved"
RESOLUTION_REJECTED = "rejected"
RESOLUTION_POSTPONED = "postponed"

# Language-independent codes of the majority obtained by a resolution.
MAJORITY_UNANIMITY = "unanimity"
MAJORITY_SIMPLE = "simple"
MAJORITY_TWO_THIRDS = "two_thirds"


@dataclass
class AssemblyResolution:
    """
    One resolution voted during an assembly.

    Attributes:
        title: Short title of the resolution.
        description: Full text of the resolution.
        status: Outcome code (``approved``, ``rejected`` or ``postponed``).
        majority: Majority code (``unanimity``, ``simple`` or ``two_thirds``).
    """

    title: str
    description: str = ""
    status: str = RESOLUTION_APPROVED
    majority: str = MAJORITY_UNANIMITY

    def to_dict(self) -> dict[str, Any]:
        """Serialize the resolution to a JSON-compatible dictionary."""
        return {"title": self.title, "description": self.description, "status": self.status, "majority": self.majority}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AssemblyResolution":
        """Build a resolution from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            title=str(data.get("title", "")),
            description=str(data.get("description", "")),
            status=str(data.get("status", RESOLUTION_APPROVED)),
            majority=str(data.get("majority", MAJORITY_UNANIMITY)),
        )


@dataclass
class GeneralAssembly:
    """
    One general assembly (or board meeting).

    Attributes:
        assembly_type: "AGO" (ordinary general assembly) or "AGE" (extraordinary general assembly).
        meeting_date: Meeting date, ISO format (YYYY-MM-DD).
        location: Place of the meeting (empty by default: the dialogs fill it in the active language).
        members_present: Number of members attending.
        members_represented: Number of members represented by proxy.
        registry_status: Filing status code at the registry (``to_file``, ``filed`` or ``not_required``).
        body: Body or participants of the meeting (e.g. "Membres Effectifs et Administrateurs").
    """

    assembly_type: str = "AGO"
    meeting_date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    location: str = ""
    members_present: int = 0
    members_represented: int = 0
    registry_status: str = REGISTRY_TO_FILE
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
            location=str(data.get("location", "")),
            members_present=int(data.get("members_present", 0)),
            members_represented=int(data.get("members_represented", 0)),
            registry_status=str(data.get("registry_status", REGISTRY_TO_FILE)),
            body=str(data.get("body", "")),
        )
