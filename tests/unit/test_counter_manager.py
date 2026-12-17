"""
Unit tests for the reconciliation of a closed counter session with the journal
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.counter import CounterManager

DOCUMENT = "PJ_Feuille_Caisse.pdf"


def make_session(**closing) -> dict:
    base = {
        "closed_on": "2026-06-01",
        "net_cash": 120.0,
        "card_total": 0.0,
        "document": DOCUMENT,
        "cash_entry_id": None,
        "card_entry_id": None,
    }
    base.update(closing)
    return {"status": "closed", "closing": base}


def make_entry(entry_id: int, income: float, date: str = "2026-06-02", **fields) -> dict:
    return {"entry_id": entry_id, "date": date, "income": income, "reason": "", "note": "", "counterparty": "", **fields}


def test_no_closing_means_nothing_to_do():
    session = {"status": "open"}
    assert not CounterManager.has_pending(session, [])
    assert CounterManager.match_payments(session, [], [make_entry(1, 10.0)])["qr"] == 0


def test_qr_ticket_is_matched_by_reference():
    ticket = {"ticket_id": "TK-001", "total": 12.5, "structured_reference": "+++090/9337/55493+++"}
    entry = make_entry(7, 12.5, note="Paiement 090/9337/55493")
    result = CounterManager.match_payments(make_session(net_cash=0.0), [ticket], [entry])
    assert result["qr"] == 1
    assert result["check"] == 0
    assert ticket["journal_entry_id"] == 7
    assert entry["supporting_doc"] == DOCUMENT


def test_qr_ticket_with_another_amount_is_flagged():
    ticket = {"ticket_id": "TK-001", "total": 12.5, "structured_reference": "+++090/9337/55493+++"}
    entry = make_entry(7, 10.0, note="090/9337/55493")
    result = CounterManager.match_payments(make_session(net_cash=0.0), [ticket], [entry])
    assert result["qr"] == 1
    assert result["check"] == 1
    assert ticket["received_amount"] == 10.0


def test_cash_deposit_is_matched_on_exact_amount():
    session = make_session()
    entry = make_entry(3, 120.0)
    result = CounterManager.match_payments(session, [], [make_entry(2, 99.0), entry])
    assert result["cash"] == 1
    assert session["closing"]["cash_entry_id"] == 3
    assert entry["supporting_doc"] == DOCUMENT


def test_existing_supporting_doc_is_kept():
    entry = make_entry(3, 120.0, supporting_doc="001_Banque.pdf")
    CounterManager.match_payments(make_session(), [], [entry])
    assert entry["supporting_doc"] == "001_Banque.pdf"


def test_several_candidates_are_left_unmatched():
    session = make_session()
    result = CounterManager.match_payments(session, [], [make_entry(1, 120.0), make_entry(2, 120.0)])
    assert result["cash"] == 0
    assert result["ambiguous"] == 1
    assert session["closing"]["cash_entry_id"] is None


def test_entry_before_the_closing_is_ignored():
    session = make_session()
    result = CounterManager.match_payments(session, [], [make_entry(1, 120.0, date="2026-05-20")])
    assert result["cash"] == 0


def test_cash_and_card_with_the_same_amount_use_two_entries():
    session = make_session(net_cash=50.0, card_total=50.0)
    result = CounterManager.match_payments(session, [], [make_entry(1, 50.0), make_entry(2, 50.0)])
    # Two candidates for each group: ambiguous, nothing is guessed
    assert result["cash"] == 0
    assert result["card"] == 0
    assert result["ambiguous"] == 2


def test_entry_matched_with_a_campaign_order_is_not_a_cash_deposit():
    session = make_session()
    entry = make_entry(1, 120.0)
    foreign = CounterManager.get_foreign_ids([entry], [{"journal_entry_id": 1}], [])
    assert foreign == {"1"}
    result = CounterManager.match_payments(session, [], [entry], foreign)
    assert result["cash"] == 0
    assert session["closing"]["cash_entry_id"] is None
    assert "supporting_doc" not in entry


def test_entry_with_the_reference_of_a_member_is_not_a_cash_deposit():
    session = make_session()
    entry = make_entry(1, 120.0, note="Cotisation 090/9337/55493")
    foreign = CounterManager.get_foreign_ids([entry], [], [{"structured_reference": "+++090/9337/55493+++"}])
    assert foreign == {"1"}
    assert CounterManager.match_payments(session, [], [entry], foreign)["cash"] == 0


def test_unrelated_entry_stays_a_candidate():
    session = make_session()
    entry = make_entry(2, 120.0)
    foreign = CounterManager.get_foreign_ids([entry], [{"structured_reference": "+++090/9337/55493+++"}], [])
    assert foreign == set()
    assert CounterManager.match_payments(session, [], [entry], foreign)["cash"] == 1


def test_has_pending_until_everything_is_matched():
    session = make_session()
    ticket = {"total": 5.0, "structured_reference": "+++090/9337/55493+++"}
    assert CounterManager.has_pending(session, [ticket])
    CounterManager.match_payments(session, [ticket], [make_entry(1, 5.0, note="090/9337/55493"), make_entry(2, 120.0)])
    assert not CounterManager.has_pending(session, [ticket])
