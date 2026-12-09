"""
LegalCalendarManager — Legal, fiscal and administrative deadlines of Belgian non-profit associations
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import logging
from typing import Any

from core.managers.session import SessionManager
from core.models.deadline import LegalDeadline
from core.utils.filenames import DEADLINES_FILE

logger = logging.getLogger("ASBEL.LegalCalendarManager")

# Deadlines are stored as French free text ("31 Mars"); this maps the month names to month numbers.
FRENCH_MONTHS = {
    "janvier": 1,
    "fevrier": 2,
    "février": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "aout": 8,
    "août": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "decembre": 12,
    "décembre": 12,
}

# Statuses meaning that the obligation has been fulfilled (substring match).
_DONE_KEYWORDS = ["Effectuée", "Conforme", "Exonéré", "fait"]

DEFAULT_LEGAL_DEADLINES = [
    {"due_date": "31 Mars", "title": "Déclaration Taxe sur le Patrimoine (IPM)", "recipient": "SPF Finances", "status": "À réaliser"},
    {"due_date": "31 Mars", "title": "Listing Clients TVA (Franchise Art. 56bis)", "recipient": "SPF Finances (TVA)", "status": "À réaliser"},
    {"due_date": "30 Juin", "title": "AG Ordinaire d'Approbation des Comptes", "recipient": "Membres / AG", "status": "À réaliser (Prioritaire)"},
    {"due_date": "31 Juillet", "title": "Dépôt Comptes Annuels (Annexe 8 PDF)", "recipient": "Greffe Tribunal Entreprise", "status": "À réaliser"},
    {"due_date": "31 Décembre", "title": "Confirmation Annuelle Registre UBO", "recipient": "Registre UBO / Myminfin", "status": "À réaliser"},
]


class LegalCalendarManager:
    """
    Tracks the legal obligations of a Belgian nano non-profit association (general assembly,
    registry filing, heritage tax, UBO register, VAT) and feeds the dashboard.

    Deadlines are persisted in ``deadlines.json`` of the active container.
    """

    @classmethod
    def get_default_deadlines(cls, year: int = 2026) -> list[LegalDeadline]:
        """Return the standard deadlines of a fiscal year, as typed objects."""
        return [LegalDeadline.from_dict(d) for d in DEFAULT_LEGAL_DEADLINES]

    @classmethod
    def load_deadlines(cls, year: int = 2026) -> list[LegalDeadline]:
        """
        Load the deadlines of the active container.

        When the file does not exist or is empty, the default deadlines are written and returned.
        """
        path = SessionManager.get_path(DEADLINES_FILE)
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and data:
                        return [LegalDeadline.from_dict(x) if isinstance(x, dict) else x for x in data]
            except Exception as err:
                logger.warning(f"Cannot read {DEADLINES_FILE}: {err}")

        defaults = cls.get_default_deadlines(year)
        cls.save_deadlines(defaults)
        return defaults

    @classmethod
    def save_deadlines(cls, deadlines: list[LegalDeadline]) -> bool:
        """Write the deadlines to the active container. Return False on failure."""
        path = SessionManager.get_path(DEADLINES_FILE)
        try:
            raw_list = [d.to_dict() if hasattr(d, "to_dict") else d for d in deadlines]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(raw_list, f, indent=2, ensure_ascii=False)
            return True
        except Exception as err:
            logger.error(f"Cannot write {DEADLINES_FILE}: {err}")
            return False

    @classmethod
    def add_deadline(cls, title: str, due_date: str, recipient: str = "Administration", year: int = 2026) -> list[LegalDeadline]:
        """
        Add a custom deadline (status "À réaliser") and return the updated list.

        Args:
            title: Obligation to fulfil.
            due_date: Day and month as free French text (e.g. "15 Octobre").
            recipient: Organization the obligation is addressed to ("Interne" when blank).
            year: Fiscal year.
        """
        deadlines = cls.load_deadlines(year)
        deadlines.append(LegalDeadline(due_date=due_date.strip(), title=title.strip(), recipient=recipient.strip() or "Interne", status="À réaliser"))
        cls.save_deadlines(deadlines)
        return deadlines

    @classmethod
    def toggle_deadline_status(cls, index: int, year: int = 2026) -> list[LegalDeadline]:
        """Switch a deadline between "À réaliser" and "Effectuée / Conforme" and return the updated list."""
        deadlines = cls.load_deadlines(year)
        if 0 <= index < len(deadlines):
            item = deadlines[index]
            current = str(item.status or "")
            if "Effectuée" in current or "Conforme" in current:
                item.status = "À réaliser"
            else:
                item.status = "Effectuée / Conforme"
            cls.save_deadlines(deadlines)
        return deadlines

    @classmethod
    def is_overdue(cls, deadline: LegalDeadline, active_year: int = 2026) -> bool:
        """
        Tell whether a deadline is past and not yet fulfilled.

        A past fiscal year is entirely overdue, a future one never is. For the current year,
        the day and month of the deadline are compared with today's date.
        """
        status = str(deadline.status or "")
        if any(keyword in status for keyword in _DONE_KEYWORDS):
            return False

        today = datetime.date.today()
        if active_year < today.year:
            return True
        if active_year > today.year:
            return False

        parts = str(deadline.due_date or "").lower().strip().split()
        if len(parts) >= 2 and parts[0].isdigit():
            try:
                month = FRENCH_MONTHS.get(parts[1], 0)
                if month > 0:
                    return today > datetime.date(active_year, month, int(parts[0]))
            except Exception as err:
                logger.debug(f"Cannot parse deadline date '{deadline.due_date}': {err}")

        return False

    @classmethod
    def get_overdue_deadlines(cls, active_year: int = 2026) -> list[LegalDeadline]:
        """Return the deadlines that are past and not fulfilled."""
        return [d for d in cls.load_deadlines(active_year) if cls.is_overdue(d, active_year)]

    @classmethod
    def get_next_upcoming_deadline(cls, active_year: int = 2026) -> LegalDeadline | None:
        """Return the most urgent deadline: the first overdue one, else the first pending one, else None."""
        overdue = cls.get_overdue_deadlines(active_year)
        if overdue:
            return overdue[0]

        pending = [d for d in cls.load_deadlines(active_year) if not any(keyword in str(d.status) for keyword in ["Effectuée", "Conforme"])]
        if pending:
            return pending[0]
        return None

    @classmethod
    def get_summary(cls, active_year: int = 2026) -> dict[str, Any]:
        """
        Return a summary for the dashboard.

        Returns:
            A dictionary with ``total_count``, ``completed_count``, ``overdue_count``, ``next_title``,
            ``next_date`` and ``has_overdue``.
        """
        deadlines = cls.load_deadlines(active_year)
        overdue = cls.get_overdue_deadlines(active_year)
        completed = [d for d in deadlines if any(keyword in str(d.status) for keyword in ["Effectuée", "Conforme"])]
        next_deadline = cls.get_next_upcoming_deadline(active_year)

        return {
            "total_count": len(deadlines),
            "completed_count": len(completed),
            "overdue_count": len(overdue),
            "next_title": next_deadline.title if next_deadline else "Toutes formalités à jour",
            "next_date": next_deadline.due_date if next_deadline else "—",
            "has_overdue": len(overdue) > 0,
        }
