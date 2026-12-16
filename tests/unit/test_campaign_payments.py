"""Tests of the totals computed from the quantities and of the payment matching of the campaign orders."""

from decimal import Decimal

from core.managers.campaign import CampaignManager
from core.models.campaign import ORDER_AMOUNT_CHECK, ORDER_CANCELLED, ORDER_PAID_TRANSFER, ORDER_PENDING

REFERENCE = "+++202/6000/00117+++"


def make_order(amount=12.5, **extra):
    order = {
        "ref": "BC-2026-001",
        "name": "Dupont",
        "amount": amount,
        "structured_reference": REFERENCE,
        "status": ORDER_PENDING,
    }
    order.update(extra)
    return order


def make_payment(income, reason=REFERENCE):
    return {"date": "2026-03-01", "income": income, "reason": reason, "note": "", "counterparty": "Dupont"}


def test_compute_total_uses_the_catalog_prices():
    catalog = {"Pain": 2.5, "Dessert": 4.0}
    assert CampaignManager.compute_total(catalog, {"Pain": 3, "Dessert": 1}) == Decimal("11.50")


def test_compute_total_ignores_unknown_products():
    assert CampaignManager.compute_total({"Pain": 2.5}, {"Autre": 2}) == Decimal("0.00")
    assert CampaignManager.compute_total({"Pain": 2.5}, {}) == Decimal("0.00")


def test_exact_payment_marks_the_order_as_paid():
    orders = [make_order()]
    assert CampaignManager.match_payments(orders, [make_payment(12.5)]) == (1, 0)
    assert orders[0]["status"] == ORDER_PAID_TRANSFER
    assert orders[0]["payment_date"] == "2026-03-01"


def test_different_amount_flags_the_order_to_check():
    orders = [make_order()]
    assert CampaignManager.match_payments(orders, [make_payment(10.0)]) == (0, 1)
    assert orders[0]["status"] == ORDER_AMOUNT_CHECK
    assert orders[0]["received_amount"] == 10.0


def test_order_to_check_is_not_counted_twice():
    orders = [make_order()]
    journal = [make_payment(10.0)]
    CampaignManager.match_payments(orders, journal)
    assert CampaignManager.match_payments(orders, journal) == (0, 0)


def test_name_and_exact_amount_match_without_reference():
    orders = [make_order(structured_reference="")]
    journal = [make_payment(12.5, reason="Souper")]
    assert CampaignManager.match_payments(orders, journal) == (1, 0)


def test_name_match_with_a_different_amount_is_ignored():
    orders = [make_order(structured_reference="")]
    journal = [make_payment(10.0, reason="Souper")]
    assert CampaignManager.match_payments(orders, journal) == (0, 0)
    assert orders[0]["status"] == ORDER_PENDING


def test_settle_amount_check_when_amounts_become_equal():
    order = make_order(amount=12.5, status=ORDER_AMOUNT_CHECK, received_amount=12.5)
    CampaignManager.settle_amount_check(order)
    assert order["status"] == ORDER_PAID_TRANSFER
    assert "received_amount" not in order


def test_settle_amount_check_keeps_a_different_amount():
    order = make_order(amount=11.0, status=ORDER_AMOUNT_CHECK, received_amount=12.5)
    CampaignManager.settle_amount_check(order)
    assert order["status"] == ORDER_AMOUNT_CHECK


def test_matched_order_keeps_the_id_of_the_entry():
    orders = [make_order()]
    payment = dict(make_payment(12.5), entry_id=7)
    CampaignManager.match_payments(orders, [payment])
    assert orders[0]["journal_entry_id"] == 7


def test_summarize_closing_separates_paid_to_check_and_pending():
    orders = [
        make_order(amount=10.0, status=ORDER_PAID_TRANSFER),
        make_order(amount=20.0, status=ORDER_AMOUNT_CHECK, received_amount=15.0),
        make_order(amount=5.0),
        make_order(amount=8.0, status=ORDER_CANCELLED),
    ]
    summary = CampaignManager.summarize_closing(orders)
    assert summary["order_count"] == 3
    assert (summary["paid_count"], summary["paid_total"]) == (1, Decimal("10.00"))
    assert (summary["check_count"], summary["check_total"]) == (1, Decimal("15.00"))
    assert (summary["pending_count"], summary["pending_total"]) == (1, Decimal("5.00"))


def test_find_campaign_entries_by_id_and_by_reason():
    orders = [make_order(journal_entry_id=3)]
    journal = [
        {"entry_id": 3, "reason": "+++202/6000/00117+++"},
        {"entry_id": 4, "reason": "Souper"},
        {"entry_id": 5, "reason": "Autre"},
    ]
    found = CampaignManager.find_campaign_entries("souper", orders, journal)
    assert [entry["entry_id"] for entry in found] == [3, 4]


def test_name_match_ignores_accents_case_and_word_order():
    orders = [make_order(structured_reference="", name="Hélène Dupont")]
    journal = [dict(make_payment(12.5, reason="Souper"), counterparty="DUPONT HELENE")]
    assert CampaignManager.match_payments(orders, journal) == (1, 0)


def test_order_form_reference_in_the_communication_matches():
    orders = [make_order(structured_reference="", name="Jean Caprasse", ref="BC-2026-001")]
    journal = [dict(make_payment(12.5, reason="BC-2026-001"), counterparty="Caprasse")]
    assert CampaignManager.match_payments(orders, journal) == (1, 0)


def test_order_form_reference_with_a_different_amount_is_to_check():
    orders = [make_order(structured_reference="", name="Jean Caprasse", ref="BC-2026-001")]
    journal = [dict(make_payment(10.0, reason="bc 2026 001"), counterparty="Caprasse")]
    assert CampaignManager.match_payments(orders, journal) == (0, 1)


def test_order_form_reference_is_not_a_prefix_of_another():
    orders = [make_order(structured_reference="", name="Martin", ref="BC-2026-001")]
    journal = [dict(make_payment(12.5, reason="BC-2026-0010"), counterparty="Autre")]
    assert CampaignManager.match_payments(orders, journal) == (0, 0)


def test_reference_match_ignores_the_notation():
    orders = [make_order(name="Martin")]
    journal = [make_payment(12.5, reason="Virement 202 6000 00117 merci")]
    assert CampaignManager.match_payments(orders, journal) == (1, 0)
