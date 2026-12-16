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
MAJORITY_FOUR_FIFTHS = "four_fifths"

# Language-independent codes of the nature of a meeting.
KIND_AGO = "ago"
KIND_AGE = "age"
KIND_BOARD = "ca"
KIND_BUREAU = "bureau"

# Language-independent codes of the attendance of a member.
ATTENDANCE_PRESENT = "present"
ATTENDANCE_REPRESENTED = "represented"
ATTENDANCE_EXCUSED = "excused"
ATTENDANCE_ABSENT = "absent"

# Language-independent codes of the kinds of agenda points, which decide the voting rule.
POINT_ACCOUNTS = "accounts"
POINT_DISCHARGE = "discharge"
POINT_BUDGET = "budget"
POINT_APPOINTMENTS = "appointments"
POINT_ARTICLES = "articles"
POINT_PURPOSE = "purpose"
POINT_DISSOLUTION = "dissolution"
POINT_OTHER = "other"

# Usual notice period, in days, before a general assembly.
CONVOCATION_NOTICE_DAYS = 15


def _to_int(value: Any) -> int:
    """Convert a stored value to a non-negative integer; anything unreadable counts as 0."""
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return 0


@dataclass
class AssemblyResolution:
    """
    One resolution voted during an assembly.

    Attributes:
        title: Short title of the resolution.
        description: Full text of the resolution.
        status: Outcome code (``approved``, ``rejected`` or ``postponed``).
        majority: Majority code (``unanimity``, ``simple``, ``two_thirds`` or ``four_fifths``).
        kind: Kind of agenda point (``accounts``, ``discharge``, ``budget``...), which decides the voting rule.
        votes_for: Number of votes in favour.
        votes_against: Number of votes against.
        abstentions: Number of abstentions.
    """

    title: str
    description: str = ""
    status: str = RESOLUTION_APPROVED
    majority: str = MAJORITY_UNANIMITY
    kind: str = POINT_OTHER
    votes_for: int = 0
    votes_against: int = 0
    abstentions: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Serialize the resolution to a JSON-compatible dictionary."""
        return {
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "majority": self.majority,
            "kind": self.kind,
            "votes_for": self.votes_for,
            "votes_against": self.votes_against,
            "abstentions": self.abstentions,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AssemblyResolution":
        """Build a resolution from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            title=str(data.get("title", "")),
            description=str(data.get("description", "")),
            status=str(data.get("status", RESOLUTION_APPROVED)),
            majority=str(data.get("majority", MAJORITY_UNANIMITY)),
            kind=str(data.get("kind", POINT_OTHER)),
            votes_for=_to_int(data.get("votes_for", 0)),
            votes_against=_to_int(data.get("votes_against", 0)),
            abstentions=_to_int(data.get("abstentions", 0)),
        )


@dataclass
class Attendee:
    """
    One member of the register and his attendance at a meeting.

    Attributes:
        name: Name of the member.
        role: Role code of the member as stored in the register (``effective``, ``director``...).
        status: Attendance code (``present``, ``represented``, ``excused`` or ``absent``).
        proxy: Name of the member holding the proxy, for a represented member.
    """

    name: str
    role: str = ""
    status: str = ATTENDANCE_ABSENT
    proxy: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize the attendee to a JSON-compatible dictionary."""
        return {"name": self.name, "role": self.role, "status": self.status, "proxy": self.proxy}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Attendee":
        """Build an attendee from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            name=str(data.get("name", "")),
            role=str(data.get("role", "")),
            status=str(data.get("status", ATTENDANCE_ABSENT)),
            proxy=str(data.get("proxy", "")),
        )


@dataclass
class GeneralAssembly:  # noqa: PLR0902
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
        chair: Name of the chairperson of the meeting.
        secretary: Name of the secretary of the meeting.
        start_time: Time the meeting opened (HH:MM).
        end_time: Time the meeting closed (HH:MM).
        convened_on: Date the notice was sent, ISO format.
        quorum_note: Sentence stating whether the quorum was reached, written in the language active at creation.
        closing_note: Closing remarks of the minutes.
        annexes: Titles of the documents annexed to the minutes.
        attendees: Attendance of every member of the register.
    """

    assembly_type: str = "AGO"
    meeting_date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    location: str = ""
    members_present: int = 0
    members_represented: int = 0
    registry_status: str = REGISTRY_TO_FILE
    body: str = ""
    chair: str = ""
    secretary: str = ""
    start_time: str = ""
    end_time: str = ""
    convened_on: str = ""
    quorum_note: str = ""
    closing_note: str = ""
    annexes: list[str] = field(default_factory=list)
    attendees: list[Attendee] = field(default_factory=list)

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
            "chair": self.chair,
            "secretary": self.secretary,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "convened_on": self.convened_on,
            "quorum_note": self.quorum_note,
            "closing_note": self.closing_note,
            "annexes": list(self.annexes),
            "attendees": [attendee.to_dict() for attendee in self.attendees],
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
            chair=str(data.get("chair", "")),
            secretary=str(data.get("secretary", "")),
            start_time=str(data.get("start_time", "")),
            end_time=str(data.get("end_time", "")),
            convened_on=str(data.get("convened_on", "")),
            quorum_note=str(data.get("quorum_note", "")),
            closing_note=str(data.get("closing_note", "")),
            annexes=[str(annex) for annex in data.get("annexes", [])],
            attendees=[Attendee.from_dict(item) for item in data.get("attendees", []) if isinstance(item, dict)],
        )


@dataclass
class AgendaItem:
    """
    One point of the agenda of a meeting.

    Attributes:
        title: Title of the point.
        kind: Kind of point (``accounts``, ``discharge``, ``budget``...), which decides the voting rule.
    """

    title: str
    kind: str = POINT_OTHER

    def to_dict(self) -> dict[str, Any]:
        """Serialize the agenda point to a JSON-compatible dictionary."""
        return {"title": self.title, "kind": self.kind}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AgendaItem":
        """Build an agenda point from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(title=str(data.get("title", "")), kind=str(data.get("kind", POINT_OTHER)))


@dataclass
class Convocation:
    """
    The notice convening the members to a meeting.

    Attributes:
        kind: Nature of the meeting (``ago``, ``age``, ``ca`` or ``bureau``).
        meeting_date: Date of the meeting, ISO format.
        meeting_time: Time of the meeting (HH:MM).
        location: Place of the meeting.
        agenda: Points of the agenda.
        sent_on: Date the notice was sent, ISO format.
    """

    kind: str = KIND_AGO
    meeting_date: str = ""
    meeting_time: str = ""
    location: str = ""
    agenda: list[AgendaItem] = field(default_factory=list)
    sent_on: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize the convocation to a JSON-compatible dictionary."""
        return {
            "kind": self.kind,
            "meeting_date": self.meeting_date,
            "meeting_time": self.meeting_time,
            "location": self.location,
            "agenda": [item.to_dict() for item in self.agenda],
            "sent_on": self.sent_on,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Convocation":
        """Build a convocation from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            kind=str(data.get("kind", KIND_AGO)),
            meeting_date=str(data.get("meeting_date", "")),
            meeting_time=str(data.get("meeting_time", "")),
            location=str(data.get("location", "")),
            agenda=[AgendaItem.from_dict(item) for item in data.get("agenda", []) if isinstance(item, dict)],
            sent_on=str(data.get("sent_on", "")),
        )


@dataclass
class VotingRule:
    """
    Majority and quorum required to adopt a kind of agenda point; they depend on the articles of the association.

    Attributes:
        majority: Majority code (``unanimity``, ``simple``, ``two_thirds`` or ``four_fifths``).
        quorum: Minimum share, in percent, of the effective members present or represented; 0 means no quorum.
    """

    majority: str = MAJORITY_SIMPLE
    quorum: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Serialize the rule to a JSON-compatible dictionary."""
        return {"majority": self.majority, "quorum": self.quorum}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VotingRule":
        """Build a rule from a dictionary produced by ``to_dict``; missing or unreadable keys use the defaults."""
        try:
            quorum = float(data.get("quorum", 0.0))
        except (TypeError, ValueError):
            quorum = 0.0
        return cls(majority=str(data.get("majority", MAJORITY_SIMPLE)), quorum=quorum)


# Indicative default rules, based on the general rules of the Code of Companies and Associations.
# They must be adapted to the articles of each association.
DEFAULT_VOTING_RULES: dict[str, VotingRule] = {
    POINT_ACCOUNTS: VotingRule(MAJORITY_SIMPLE),
    POINT_DISCHARGE: VotingRule(MAJORITY_SIMPLE),
    POINT_BUDGET: VotingRule(MAJORITY_SIMPLE),
    POINT_APPOINTMENTS: VotingRule(MAJORITY_SIMPLE),
    POINT_ARTICLES: VotingRule(MAJORITY_TWO_THIRDS, 66.67),
    POINT_PURPOSE: VotingRule(MAJORITY_FOUR_FIFTHS, 66.67),
    POINT_DISSOLUTION: VotingRule(MAJORITY_TWO_THIRDS, 66.67),
    POINT_OTHER: VotingRule(MAJORITY_SIMPLE),
}
