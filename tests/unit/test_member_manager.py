"""
Unit tests for MemberManager (register, statistics and PDF documents)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from decimal import Decimal

from core.managers.member import MemberManager
from core.managers.session import SessionManager
from core.models.member import Member


class TestMemberManager(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_member_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_crud_stats_and_pdf(self):
        m1 = Member(name="Dubois Jean", member_type="effective", email="jean@example.com", dues_amount=Decimal("30.00"), dues_status="paid")
        m2 = Member(name="Laurent Sophie", member_type="director", email="sophie@example.com", dues_amount=Decimal("50.00"), dues_status="pending")

        MemberManager.add_member(m1)
        MemberManager.add_member(m2)

        loaded = MemberManager.load_members()
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].name, "Dubois Jean")

        stats = MemberManager.calculate_stats()
        self.assertEqual(stats["total_members"], 2)
        self.assertEqual(stats["effective_count"], 1)
        self.assertEqual(stats["director_count"], 1)
        self.assertEqual(stats["dues_collected"], Decimal("30.00"))
        self.assertEqual(stats["dues_pending"], Decimal("50.00"))

        # Official register PDF
        register_pdf = SessionManager.get_path("member_register.pdf")
        register_path = MemberManager.generate_official_register_pdf(str(register_pdf))
        self.assertTrue(os.path.exists(register_path))

        # Dues call PDF
        dues_pdf = SessionManager.get_path("dues_call.pdf")
        dues_path = MemberManager.generate_dues_call_pdf(m1, str(dues_pdf))
        self.assertTrue(os.path.exists(dues_path))

    def test_due_status_counts_as_pending(self):
        MemberManager.add_member(Member(name="Martin Paul", dues_amount=Decimal("20.00"), dues_status="due"))
        MemberManager.add_member(Member(name="Leroy Anne", dues_amount=Decimal("10.00"), dues_status="not_applicable"))

        stats = MemberManager.calculate_stats()
        self.assertEqual(stats["dues_pending"], Decimal("20.00"))
        self.assertEqual(stats["dues_collected"], Decimal("0.00"))

    def test_board_roles_count_as_directors(self):
        for role in ("director", "chair", "treasurer", "secretary"):
            MemberManager.add_member(Member(name=f"Membre {role}", member_type=role))
        MemberManager.add_member(Member(name="Membre associé", member_type="associate"))
        MemberManager.add_member(Member(name="Membre honneur", member_type="honorary"))

        stats = MemberManager.calculate_stats()
        self.assertEqual(stats["director_count"], 4)
        self.assertEqual(stats["effective_count"], 0)
        self.assertEqual(stats["associate_count"], 2)


if __name__ == "__main__":
    unittest.main()
