"""
Unit tests for LegalCalendarManager (Belgian legal deadlines and formalities)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from core.managers import legal_calendar
from core.managers.i18n import SUPPORTED_LANGUAGES, I18nManager
from core.managers.legal_calendar import LegalCalendarManager
from core.managers.session import SessionManager
from core.models.deadline import DEADLINE_DONE, DEADLINE_EXEMPT, DEADLINE_TODO, LegalDeadline


def in_language(lang: str):
    """Make ``I18nManager`` use the given language, without touching the configuration file."""
    return patch.object(I18nManager, "get_current_language", return_value=lang)


def on_date(year: int, month: int, day: int):
    """Make ``LegalCalendarManager`` believe that today is the given date."""

    class FixedDate(datetime.date):
        @classmethod
        def today(cls):
            return cls(year, month, day)

    return patch.object(legal_calendar, "datetime", SimpleNamespace(date=FixedDate))


def on_december_15():
    """Make ``LegalCalendarManager`` believe that today is 15 December 2026."""
    return on_date(2026, 12, 15)


class TestLegalCalendarManager(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_legal_cal_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_default_deadlines_loading(self):
        deadlines = LegalCalendarManager.load_deadlines(2026)
        self.assertGreaterEqual(len(deadlines), 5)
        titles = [d.title for d in deadlines]
        self.assertIn("general_assembly", titles)
        self.assertIn("ubo_confirmation", titles)

    def test_add_and_toggle_deadline(self):
        deadlines = LegalCalendarManager.add_deadline("Frais de publication Moniteur", "05-15", "Moniteur Belge", 2026)
        titles = [d.title for d in deadlines]
        self.assertIn("Frais de publication Moniteur", titles)
        self.assertEqual(deadlines[-1].status, DEADLINE_TODO)

        # Toggle status of newly added item
        idx = len(deadlines) - 1
        updated = LegalCalendarManager.toggle_deadline_status(idx, 2026)
        self.assertEqual(updated[idx].status, DEADLINE_DONE)
        updated = LegalCalendarManager.toggle_deadline_status(idx, 2026)
        self.assertEqual(updated[idx].status, DEADLINE_EXEMPT)
        updated = LegalCalendarManager.toggle_deadline_status(idx, 2026)
        self.assertEqual(updated[idx].status, DEADLINE_TODO)

    def test_delete_custom_deadline(self):
        deadlines = LegalCalendarManager.add_deadline("Réunion", "05-15", "Commune", 2026)
        count = len(deadlines)
        self.assertTrue(LegalCalendarManager.is_custom(deadlines[-1]))

        updated = LegalCalendarManager.delete_deadline(count - 1, 2026)
        self.assertEqual(len(updated), count - 1)
        self.assertNotIn("Réunion", [d.title for d in updated])
        self.assertEqual(len(LegalCalendarManager.load_deadlines(2026)), count - 1)

    def test_standard_deadline_is_not_deleted(self):
        before = LegalCalendarManager.load_deadlines(2026)
        self.assertFalse(LegalCalendarManager.is_custom(before[0]))

        after = LegalCalendarManager.delete_deadline(0, 2026)
        self.assertEqual([d.title for d in after], [d.title for d in before])

    def test_exempt_deadline_is_settled(self):
        today = datetime.date.today()
        exempt = LegalDeadline("12-31", "t", "r", DEADLINE_EXEMPT)
        self.assertFalse(LegalCalendarManager.is_overdue(exempt, today.year - 1))

        with in_language("nl"):
            self.assertEqual(LegalCalendarManager.get_status_label(exempt), I18nManager.tr("ld_status_exempt", "nl"))

        deadlines = LegalCalendarManager.load_deadlines(2026)
        for deadline in deadlines:
            deadline.status = DEADLINE_EXEMPT
        LegalCalendarManager.save_deadlines(deadlines)
        self.assertIsNone(LegalCalendarManager.get_next_upcoming_deadline(2026))

    def test_blank_recipient_is_internal(self):
        deadlines = LegalCalendarManager.add_deadline("Réunion", "05-15", "  ", 2026)
        self.assertEqual(deadlines[-1].recipient, "internal")

    def test_overdue_and_summary(self):
        summary = LegalCalendarManager.get_summary(2026)
        self.assertIn("total_count", summary)
        self.assertIn("next_title", summary)
        self.assertGreater(summary["total_count"], 0)

    def test_standard_labels_follow_language(self):
        deadline = LegalDeadline("03-31", "ipm_return", "fps_finance", DEADLINE_TODO)
        labels = {}
        for lang in SUPPORTED_LANGUAGES:
            with in_language(lang):
                labels[lang] = (
                    LegalCalendarManager.get_title_label(deadline),
                    LegalCalendarManager.get_recipient_label(deadline),
                    LegalCalendarManager.get_status_label(deadline),
                )
            for text in labels[lang]:
                self.assertTrue(text.strip())
                self.assertFalse(text.startswith("ld_"), text)
        self.assertEqual(labels["fr"][0], "Déclaration Taxe sur le Patrimoine (IPM)")
        self.assertEqual(labels["nl"][1], "FOD Financiën")
        self.assertEqual(labels["en"][2], "To do")

    def test_custom_text_is_kept_as_typed(self):
        deadline = LegalDeadline("05-15", "Frais de publication", "Moniteur Belge", DEADLINE_TODO)
        with in_language("nl"):
            self.assertEqual(LegalCalendarManager.get_title_label(deadline), "Frais de publication")
            self.assertEqual(LegalCalendarManager.get_recipient_label(deadline), "Moniteur Belge")

    def test_parse_due_date(self):
        self.assertEqual(LegalCalendarManager.parse_due_date("15/10"), "10-15")
        self.assertEqual(LegalCalendarManager.parse_due_date(" 5.3 "), "03-05")
        self.assertEqual(LegalCalendarManager.parse_due_date("29/02"), "02-29")
        for text in ("31/04", "15 Octobre", "32/01", "10/13", "", None):
            self.assertIsNone(LegalCalendarManager.parse_due_date(text), text)

    def test_format_due_date(self):
        self.assertEqual(LegalCalendarManager.format_due_date(LegalDeadline("03-31", "t", "r")), "31/03")
        self.assertEqual(LegalCalendarManager.format_due_date(LegalDeadline("fin juin", "t", "r")), "fin juin")

    def test_overdue_uses_real_dates(self):
        today = datetime.date.today()
        deadline = LegalDeadline("12-31", "t", "r", DEADLINE_TODO)
        self.assertTrue(LegalCalendarManager.is_overdue(deadline, today.year - 1))
        self.assertFalse(LegalCalendarManager.is_overdue(deadline, today.year))
        self.assertFalse(LegalCalendarManager.is_overdue(deadline, today.year + 1))

        done = LegalDeadline("12-31", "t", "r", DEADLINE_DONE)
        self.assertFalse(LegalCalendarManager.is_overdue(done, today.year - 1))

        unreadable = LegalDeadline("fin juin", "t", "r", DEADLINE_TODO)
        self.assertFalse(LegalCalendarManager.is_overdue(unreadable, today.year))

    def test_summary_when_everything_is_done(self):
        deadlines = LegalCalendarManager.load_deadlines(2026)
        for deadline in deadlines:
            deadline.status = DEADLINE_DONE
        LegalCalendarManager.save_deadlines(deadlines)

        with in_language("nl"):
            summary = LegalCalendarManager.get_summary(2026)
        self.assertFalse(summary["has_overdue"])
        self.assertEqual(summary["next_title"], I18nManager.tr("ld_all_done", "nl"))
        self.assertEqual(summary["next_date"], "—")

    def test_next_deadline_is_upcoming_not_overdue(self):
        with on_december_15():
            next_deadline = LegalCalendarManager.get_next_upcoming_deadline(2026)
            self.assertEqual(next_deadline.title, "ubo_confirmation")
            self.assertEqual(LegalCalendarManager.format_due_date(next_deadline), "31/12")

    def test_next_deadline_ignores_list_order(self):
        with on_december_15():
            LegalCalendarManager.add_deadline("custom", "12-20", "administration", 2026)
            self.assertEqual(LegalCalendarManager.get_next_upcoming_deadline(2026).title, "custom")

    def test_next_deadline_falls_back_to_earliest_overdue(self):
        # Fiscal year 2025: every deadline is past on 15 December 2026.
        # The earliest ones are on 31/03/2025; the IPM comes first in the stored order.
        with on_december_15():
            self.assertEqual(LegalCalendarManager.get_next_upcoming_deadline(2025).title, "ipm_return")

    def test_next_deadline_is_none_when_all_done(self):
        deadlines = LegalCalendarManager.load_deadlines(2026)
        for deadline in deadlines:
            deadline.status = DEADLINE_DONE
        LegalCalendarManager.save_deadlines(deadlines)
        self.assertIsNone(LegalCalendarManager.get_next_upcoming_deadline(2026))

    def test_deadlines_fall_in_fiscal_year(self):
        ipm = LegalDeadline("03-31", "ipm_return", "fps_finance", DEADLINE_TODO)
        self.assertEqual(LegalCalendarManager.get_due_date(ipm, 2026), datetime.date(2026, 3, 31))
        self.assertEqual(LegalCalendarManager.get_due_date(ipm, 2027), datetime.date(2027, 3, 31))

    def test_summary_on_december_15(self):
        # Fiscal year 2026 on 15 December 2026: four deadlines are late, the UBO of 31/12 is next.
        with on_december_15():
            summary = LegalCalendarManager.get_summary(2026)
        self.assertTrue(summary["has_overdue"])
        self.assertEqual(summary["overdue_count"], 4)
        self.assertEqual(summary["next_date"], "31/12")

    def test_summary_counts_overdue_but_shows_upcoming_date(self):
        # Fiscal year 2027 on 10 April 2027: IPM and VAT listing are late, the AG of 30/06 is next.
        with on_date(2027, 4, 10):
            summary = LegalCalendarManager.get_summary(2027)
        self.assertTrue(summary["has_overdue"])
        self.assertEqual(summary["overdue_count"], 2)
        self.assertEqual(summary["next_date"], "30/06")


if __name__ == "__main__":
    unittest.main()
