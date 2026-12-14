"""
Unit tests for the detail dialogs (translation of the stored status codes)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.managers.i18n import I18nManager
from ui.dialogs.detail_dialogs import (
    GOVERNANCE_KIND_KEYS,
    GOVERNANCE_STATUS_KEYS,
    get_governance_kind_label,
    get_governance_status_label,
    get_status_label,
)


class TestDetailStatusLabel(unittest.TestCase):
    def test_order_status_is_translated(self):
        self.assertEqual(get_status_label("paid"), I18nManager.tr("mb_status_paid"))
        self.assertEqual(get_status_label("paid_transfer"), I18nManager.tr("cp_status_paid_transfer"))

    def test_ticket_status_is_translated(self):
        self.assertEqual(get_status_label("collected"), I18nManager.tr("ct_status_collected"))
        self.assertEqual(get_status_label("initial_float"), I18nManager.tr("ct_status_initial_float"))

    def test_governance_status_is_translated(self):
        self.assertEqual(get_status_label("signed"), I18nManager.tr("gov_status_signed"))
        self.assertEqual(get_status_label("awaiting_signature"), I18nManager.tr("gov_status_pending"))
        self.assertEqual(get_status_label("to_publish"), I18nManager.tr("gov_status_publish"))

    def test_other_status_is_left_as_stored(self):
        self.assertEqual(get_status_label("Signé et Approuvé"), "Signé et Approuvé")


class TestGovernanceLabels(unittest.TestCase):
    def test_kind_is_translated(self):
        self.assertEqual(get_governance_kind_label("ago"), I18nManager.tr("gov_kind_ago"))
        self.assertEqual(get_governance_kind_label("bureau"), I18nManager.tr("gov_kind_bureau"))

    def test_unknown_values_are_left_as_stored(self):
        self.assertEqual(get_governance_kind_label("AG Ordinaire Annuelle"), "AG Ordinaire Annuelle")
        self.assertEqual(get_governance_status_label("Signé et Approuvé"), "Signé et Approuvé")

    def test_every_code_has_a_translation(self):
        for key in list(GOVERNANCE_KIND_KEYS.values()) + list(GOVERNANCE_STATUS_KEYS.values()):
            self.assertNotEqual(I18nManager.tr(key), key)

    def test_status_codes_do_not_clash_with_other_domains(self):
        self.assertEqual(get_status_label("pending"), I18nManager.tr("mb_status_pending"))


if __name__ == "__main__":
    unittest.main()
"""
Unit tests for the label helpers of the detail dialogs
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.managers.i18n import I18nManager
from ui.dialogs.detail_dialogs import _VALUE_LABELS, get_account_label


class TestAccountLabel(unittest.TestCase):
    def test_known_accounts_are_translated(self):
        for account in ("bank", "cash"):
            label = get_account_label(account)
            self.assertEqual(label, I18nManager.tr(account))
            self.assertNotEqual(label, account)

    def test_unknown_account_is_returned_as_stored(self):
        self.assertEqual(get_account_label("other"), "other")

    def test_detail_sheet_translates_the_account_field(self):
        self.assertIs(_VALUE_LABELS["account"], get_account_label)


if __name__ == "__main__":
    unittest.main()
