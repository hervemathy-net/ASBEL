"""Tests of the numbering of the order forms and of the merge of the nomad exports."""

from core.managers.campaign import CampaignManager


def test_next_order_number_continues_across_campaigns():
    orders = [{"ref": "BC-2026-001"}, {"ref": "BC-2026-002"}, {"ref": "BC-2025-009"}, {"ref": "autre"}]
    assert CampaignManager.next_order_number(orders, 2026) == 3
    assert CampaignManager.next_order_number(orders, 2027) == 1
    assert CampaignManager.next_order_number([], 2026) == 1


def test_next_order_number_goes_past_999():
    assert CampaignManager.next_order_number([{"ref": "BC-2026-999"}], 2026) == 1000


def test_merge_does_not_duplicate_orders():
    existing = [{"ref": "BC-2026-001", "structured_reference": "+++202/6000/00117+++", "amount": 0.0}]
    imported = [dict(existing[0])]
    assert CampaignManager.merge_orders(existing, imported) == (0, 0)
    assert len(existing) == 1


def test_merge_updates_a_modified_order_and_adds_a_new_one():
    existing = [{"ref": "BC-2026-001", "structured_reference": "+++202/6000/00117+++", "amount": 0.0}]
    imported = [
        {"ref": "BC-2026-001", "structured_reference": "202600000117", "amount": 12.5},
        {"ref": "BC-2026-002", "structured_reference": "+++202/6000/00220+++", "amount": 3.0},
    ]
    assert CampaignManager.merge_orders(existing, imported) == (1, 1)
    assert len(existing) == 2
    assert existing[0]["amount"] == 12.5


def test_merge_without_structured_reference_uses_ref_campaign_and_name():
    order = {"ref": "BC-2026-001", "campaign": "Souper", "name": "Dupont"}
    existing = [dict(order)]
    assert CampaignManager.merge_orders(existing, [dict(order)]) == (0, 0)
    assert CampaignManager.merge_orders(existing, [dict(order, name="Martin")]) == (1, 0)
