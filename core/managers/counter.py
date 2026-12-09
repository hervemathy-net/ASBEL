"""
CounterManager — Cash counter: direct sales, tickets, end-of-day cash count and journal posting
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import logging
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from core.managers.pcmn import PCMNManager
from core.managers.session import SessionManager
from core.models.counter import SaleTicket
from core.models.journal_entry import JournalEntry
from core.utils.filenames import COUNTER_SESSION_FILE, COUNTER_TICKETS_FILE

logger = logging.getLogger("ASBEL.CounterManager")


class CounterManager:
    """
    Business logic of the cash counter used during events (bar, tickets, direct sales).

    A counter session is described by a dictionary with the keys ``event_name``, ``formula``
    ("tickets" or "products"), ``initial_float``, ``status`` ("open" or "closed"), ``opened_at``,
    ``closed_at``, ``counted_cash`` and ``variance``. Sales are stored as ``SaleTicket`` objects.
    """

    @classmethod
    def get_tickets_file_path(cls) -> Path:
        """Return the path of the file holding the tickets of the active container."""
        return SessionManager.get_path(COUNTER_TICKETS_FILE)

    @classmethod
    def get_session_file_path(cls) -> Path:
        """Return the path of the file holding the counter session configuration."""
        return SessionManager.get_path(COUNTER_SESSION_FILE)

    @classmethod
    def load_session_config(cls) -> dict[str, Any]:
        """Load the counter session configuration; a closed default session is returned when none is stored."""
        path = cls.get_session_file_path()
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
            except Exception as err:
                logger.warning(f"Cannot read {COUNTER_SESSION_FILE}: {err}")

        return {"event_name": "Activité ASBL", "formula": "tickets", "initial_float": 100.0, "status": "closed"}

    @classmethod
    def save_session_config(cls, config: dict[str, Any]):
        """Write the counter session configuration."""
        path = cls.get_session_file_path()
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Cannot write {COUNTER_SESSION_FILE}: {err}")

    @classmethod
    def load_tickets(cls) -> list[SaleTicket]:
        """Load the sale tickets of the active container."""
        path = cls.get_tickets_file_path()
        tickets = []
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    raw_data = json.load(f)
                    if isinstance(raw_data, list):
                        tickets.extend(SaleTicket.from_dict(item) for item in raw_data)
            except Exception as err:
                logger.warning(f"Cannot read {COUNTER_TICKETS_FILE}: {err}")
        return tickets

    @classmethod
    def save_tickets(cls, tickets: list[SaleTicket]):
        """Write the sale tickets (``SaleTicket`` objects or plain dictionaries)."""
        path = cls.get_tickets_file_path()
        try:
            data = [t.to_dict() if isinstance(t, SaleTicket) else t for t in tickets]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Cannot write {COUNTER_TICKETS_FILE}: {err}")

    @classmethod
    def open_session(cls, event_name: str, formula: str = "tickets", initial_float: Decimal = Decimal("100.00")) -> dict[str, Any]:
        """
        Open a counter session and save its configuration.

        Args:
            event_name: Name of the event.
            formula: "tickets" or "products" (any other value falls back to "tickets").
            initial_float: Cash placed in the till at opening.

        Returns:
            The saved session configuration.
        """
        config = {
            "event_name": str(event_name or "Activité Comptoir").strip(),
            "formula": formula if formula in ["tickets", "products"] else "tickets",
            "initial_float": float(Decimal(str(initial_float or "100.00")).quantize(Decimal("0.01"))),
            "status": "open",
            "opened_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        cls.save_session_config(config)
        logger.info(f"Counter session opened: {config['event_name']} (initial float: {config['initial_float']} €)")
        return config

    @classmethod
    def add_ticket(cls, description: str, amount: Decimal, payment_mode: str = "Cash", ticket_count: int = 1) -> SaleTicket:
        """
        Register a sale.

        Args:
            description: What was sold.
            amount: Amount of the sale.
            payment_mode: "Cash" or a bank mode ("QR SEPA", "Banque"...).
            ticket_count: Number of tickets (or items) sold, at least 1.

        Returns:
            The registered ticket, numbered ``TK-0001``, ``TK-0002``...
        """
        tickets = cls.load_tickets()
        ticket_id = f"TK-{len(tickets) + 1:04d}"

        ticket = SaleTicket(
            ticket_id=ticket_id,
            timestamp=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            mode=str(payment_mode or "Cash").strip(),
            total=Decimal(str(amount or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            detail=str(description or "Vente comptoir").strip(),
            ticket_count=max(1, int(ticket_count)),
        )
        tickets.append(ticket)
        cls.save_tickets(tickets)
        logger.info(f"Ticket registered: {ticket_id} - {ticket.total} € ({ticket.mode})")
        return ticket

    @classmethod
    def calculate_totals(cls) -> dict[str, Any]:
        """
        Compute the totals of the current session.

        A ticket counts as a bank payment when its mode contains "QR", "SEPA" or "Banque"; every
        other ticket is a cash payment.

        Returns:
            A dictionary with ``event_name``, ``status``, ``initial_float``, ``cash_total``, ``qr_total``,
            ``grand_total``, ``theoretical_cash_balance`` (initial float + cash sales), ``ticket_count_total``,
            ``ticket_count_cash`` and ``ticket_count_qr``. Amounts are ``Decimal``.
        """
        config = cls.load_session_config()
        tickets = cls.load_tickets()

        initial_float = Decimal(str(config.get("initial_float", 100.0))).quantize(Decimal("0.01"))
        cash_total = Decimal("0.00")
        qr_total = Decimal("0.00")
        cash_count = 0
        qr_count = 0

        for ticket in tickets:
            if "QR" in ticket.mode or "SEPA" in ticket.mode or "Banque" in ticket.mode:
                qr_total += ticket.total
                qr_count += 1
            else:
                cash_total += ticket.total
                cash_count += 1

        return {
            "event_name": config.get("event_name", "Comptoir"),
            "status": config.get("status", "closed"),
            "initial_float": initial_float,
            "cash_total": cash_total,
            "qr_total": qr_total,
            "grand_total": cash_total + qr_total,
            "theoretical_cash_balance": initial_float + cash_total,
            "ticket_count_total": len(tickets),
            "ticket_count_cash": cash_count,
            "ticket_count_qr": qr_count,
        }

    @classmethod
    def close_session(cls, counted_cash: Decimal) -> dict[str, Any]:
        """
        Close the session after the cash count and prepare the journal entry of the cash sales.

        The journal entry is returned but not saved: the caller adds it to the journal.

        Args:
            counted_cash: Cash actually counted in the till.

        Returns:
            A dictionary with ``summary`` (see ``calculate_totals``), ``counted_cash``, ``variance``
            (counted minus theoretical cash, negative = missing cash) and ``journal_entry``
            (a ``JournalEntry`` of the cash sales, posted on the cash account).
        """
        totals = cls.calculate_totals()
        counted = Decimal(str(counted_cash or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        variance = counted - totals["theoretical_cash_balance"]

        config = cls.load_session_config()
        config["status"] = "closed"
        config["closed_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        config["counted_cash"] = float(counted)
        config["variance"] = float(variance)
        cls.save_session_config(config)

        net_income = totals["cash_total"]
        journal_entry = JournalEntry(
            date=datetime.date.today().strftime("%Y-%m-%d"),
            counterparty="Clients Comptoir / Buvette",
            reason=f"Recette Caisse Event '{config.get('event_name')}'",
            category="Comptoir",
            pcmn_code=PCMNManager.detect_pcmn_code("Ventes, Buvette, Comptoir et Événements", is_income=True),
            income=net_income,
            expense=Decimal("0.00"),
            account="Caisse",
            note=f"Clôture Caisse. Espèces comptées: {counted:.2f} € (Écart: {variance:+.2f} €)",
            supporting_doc="—",
        )

        logger.info(f"Counter session closed. Cash income: {net_income} €, variance: {variance} €")

        return {"summary": totals, "counted_cash": counted, "variance": variance, "journal_entry": journal_entry}
