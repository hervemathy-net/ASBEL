from core.managers.dues_reconciliation import DuesReconciliationManager
from core.models.member import DUES_PAID, DUES_PENDING, Member
from core.utils.structured_reference import is_reference_of_year, normalize_reference

REFERENCE = "+++202/6000/00110+++"


def make_member(status=DUES_PENDING, amount=25, reference=REFERENCE):
    return {"name": "A", "dues_amount": amount, "dues_status": status, "structured_reference": reference}


def make_income(text, amount=25.0):
    return {"date": "2026-03-01", "counterparty": "A", "reason": text, "category": "Bank", "income": amount, "expense": 0.0}


def test_payment_with_reference_marks_dues_as_paid():
    members = [make_member()]
    assert DuesReconciliationManager.match_payments(members, [make_income(REFERENCE)]) == 1
    assert members[0]["dues_status"] == DUES_PAID


def test_reference_without_separators_is_recognised():
    members = [make_member()]
    assert DuesReconciliationManager.match_payments(members, [make_income("Cotisation 202600000110")]) == 1


def test_insufficient_amount_is_not_matched():
    members = [make_member()]
    assert DuesReconciliationManager.match_payments(members, [make_income(REFERENCE, amount=10.0)]) == 0
    assert members[0]["dues_status"] == DUES_PENDING


def test_member_without_reference_is_ignored():
    members = [make_member(reference="")]
    assert DuesReconciliationManager.match_payments(members, [make_income(REFERENCE)]) == 0


def test_zero_dues_amount_is_kept():
    assert Member.from_dict({"name": "A", "dues_amount": 0}).dues_amount == 0


def test_reference_year():
    assert normalize_reference(REFERENCE) == "202600000110"
    assert is_reference_of_year(REFERENCE, 2026)
    assert not is_reference_of_year(REFERENCE, 2025)
