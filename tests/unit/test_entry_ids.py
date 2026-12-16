"""Tests of the identifiers given to the journal entries."""

from core.utils.entry_ids import assign_entry_ids, next_entry_id


def test_next_entry_id_follows_the_highest_one():
    assert next_entry_id([]) == 1
    assert next_entry_id([{"entry_id": 4}, {"entry_id": None}, {}]) == 5


def test_assign_entry_ids_keeps_existing_ones():
    entries = [{"entry_id": 2}, {}, {"entry_id": None}]
    assert assign_entry_ids(entries) is True
    assert [entry["entry_id"] for entry in entries] == [2, 3, 4]


def test_assign_entry_ids_reports_nothing_to_do():
    entries = [{"entry_id": 1}, {"entry_id": 2}]
    assert assign_entry_ids(entries) is False
    assert [entry["entry_id"] for entry in entries] == [1, 2]
