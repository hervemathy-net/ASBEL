"""Tests of the merge of the nomad exports."""

from core.managers.campaign import CampaignManager


def test_merge_does_not_duplicate_orders():
    existing = [{"structured_reference": "+++202/6000/00117+++", "amount": 0.0}]
    imported = [dict(existing[0])]
    assert CampaignManager.merge_orders(existing, imported) == (0, 0)
    assert len(existing) == 1


def test_merge_updates_a_modified_order_and_adds_a_new_one():
    existing = [{"structured_reference": "+++202/6000/00117+++", "amount": 0.0}]
    imported = [
        {"structured_reference": "202600000117", "amount": 12.5},
        {"structured_reference": "+++202/6000/00220+++", "amount": 3.0},
    ]
    assert CampaignManager.merge_orders(existing, imported) == (1, 1)
    assert len(existing) == 2
    assert existing[0]["amount"] == 12.5


def test_merge_without_structured_reference_uses_campaign_and_name():
    order = {"campaign": "Souper", "name": "Dupont"}
    existing = [dict(order)]
    assert CampaignManager.merge_orders(existing, [dict(order)]) == (0, 0)
    assert CampaignManager.merge_orders(existing, [dict(order, name="Martin")]) == (1, 0)
