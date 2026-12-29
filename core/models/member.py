"""
Member — Typed model of an association member (identity and dues)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from core.utils.money import to_money

# Stored codes of the dues status (translated only when displayed)
DUES_PAID = "paid"
DUES_PENDING = "pending"
DUES_DUE = "due"
DUES_NOT_APPLICABLE = "not_applicable"

# Stored codes of the member role (translated only when displayed)
ROLE_EFFECTIVE = "effective"
ROLE_DIRECTOR = "director"
ROLE_CHAIR = "chair"
ROLE_TREASURER = "treasurer"
ROLE_SECRETARY = "secretary"
ROLE_ASSOCIATE = "associate"
ROLE_HONORARY = "honorary"

# Roles of the members of the board
BOARD_ROLES = (ROLE_DIRECTOR, ROLE_CHAIR, ROLE_TREASURER, ROLE_SECRETARY)


@dataclass
class Member:
    """
    One entry of the member register.

    Attributes:
        name: Full name of the member.
        member_type: Membership role code: "effective", "director", "chair", "treasurer", "secretary", "associate" or "honorary".
        email: E-mail address.
        phone: Phone number.
        address: Postal address.
        admission_date: Admission date, ISO format (YYYY-MM-DD).
        dues_amount: Yearly membership dues (``Decimal``, 2 decimals).
        dues_status: Payment status code of the dues: "paid", "pending", "due" or "not_applicable".
        structured_reference: Structured communication (VCS) of the dues call, empty until a call is sent.
    """

    name: str
    member_type: str = ROLE_EFFECTIVE
    email: str = ""
    phone: str = ""
    address: str = ""
    admission_date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    national_number: str = ""
    dues_amount: Decimal = Decimal("25.00")
    dues_status: str = DUES_PAID
    structured_reference: str = ""

    def __post_init__(self):
        """Coerce the dues amount to ``Decimal`` quantized to 2 decimals."""
        self.dues_amount = to_money(self.dues_amount)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the member to a JSON-compatible dictionary (amount as float)."""
        return {
            "name": self.name,
            "member_type": self.member_type,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "admission_date": self.admission_date,
            "national_number": self.national_number,
            "dues_amount": float(self.dues_amount),
            "dues_status": self.dues_status,
            "structured_reference": self.structured_reference,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Member":
        """Build a member from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            name=str(data.get("name", "Membre")),
            member_type=str(data.get("member_type", ROLE_EFFECTIVE)),
            email=str(data.get("email", "")),
            phone=str(data.get("phone", "")),
            address=str(data.get("address", "")),
            admission_date=str(data.get("admission_date", datetime.date.today().strftime("%Y-%m-%d"))),
            national_number=str(data.get("national_number", "")),
            dues_amount=to_money(data["dues_amount"]) if "dues_amount" in data else Decimal("25.00"),
            dues_status=str(data.get("dues_status", DUES_PAID)),
            structured_reference=str(data.get("structured_reference", "")),
        )
