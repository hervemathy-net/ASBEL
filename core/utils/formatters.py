"""
Formatters — Data conversion and import helpers
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.utils.money import to_money


def clean_float(value) -> float:
    """
    Convert a user-typed or file-extracted amount to a positive float.

    The euro sign, "EUR" and spaces are removed, and the decimal comma is accepted.

    Args:
        value: Raw value (string, number or None).

    Returns:
        The absolute value of the amount, or 0.0 when the value is empty, "nan", "none",
        "null" or cannot be parsed.
    """
    if value is None:
        return 0.0
    text = str(value).strip().replace("€", "").replace("EUR", "").replace(" ", "")
    if not text or text.lower() in ["nan", "none", "null"]:
        return 0.0
    text = text.replace(",", ".")
    try:
        return abs(float(text))
    except Exception:
        return 0.0


def has_balance_gap(entry: dict) -> bool:
    """
    Tell whether a journal entry is flagged with a balance gap.

    Args:
        entry: Journal entry (dictionary).

    Returns:
        True when ``balance_gap`` is not zero, i.e. the balance of the bank statement did not follow
        the previous line.
    """
    return to_money(entry.get("balance_gap")) != 0


def format_euro(amount, show_sign: bool = False) -> str:
    """
    Format an amount for display, in the Belgian way: ``1 234,50 €``.

    The thousands separator and the space before the euro sign are non-breaking spaces, so that an
    amount never wraps over two lines.

    Args:
        amount: Amount to format (``Decimal``, number, numeric string or None, taken as 0).
            It is rounded to 2 decimals (ROUND_HALF_UP) by ``to_money``.
        show_sign: Prefix a positive amount with "+". A negative amount always keeps its "-".

    Returns:
        The formatted amount.
    """
    value = to_money(amount)
    digits = f"{abs(value):,.2f}".replace(",", "\u00a0").replace(".", ",")
    if value < 0:
        sign = "-"
    elif show_sign and value > 0:
        sign = "+"
    else:
        sign = ""
    return f"{sign}{digits}\u00a0€"


def filter_import_duplicates(existing_entries: list[dict], new_entries: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Split imported journal entries into genuinely new entries and duplicates.

    Each new entry is compared one-to-one with the existing entries: an existing entry can
    match at most one new entry, so two identical operations of the same day are both kept
    when only one of them already exists. Two entries match when they have the same date,
    the same income and expense (within half a cent) and either a similar counterparty or
    a similar reason (one contains the other, or either one mentions "import").

    Args:
        existing_entries: Entries already present in the journal (dictionaries).
        new_entries: Freshly imported entries (dictionaries).

    Returns:
        A tuple ``(non_duplicates, duplicates)`` made of entries of ``new_entries``.
    """
    if not new_entries:
        return [], []

    if not existing_entries:
        return list(new_entries), []

    pool = list(existing_entries)
    non_duplicates = []
    duplicates = []

    for new_entry in new_entries:
        new_date = str(new_entry.get("date", "")).strip()
        new_party = str(new_entry.get("counterparty", "")).strip().lower()
        new_reason = str(new_entry.get("reason", "")).strip().lower()
        new_income = float(new_entry.get("income", 0.0) or 0.0)
        new_expense = float(new_entry.get("expense", 0.0) or 0.0)

        match_idx = -1
        for idx, existing in enumerate(pool):
            if str(existing.get("date", "")).strip() != new_date:
                continue

            existing_income = float(existing.get("income", 0.0) or 0.0)
            existing_expense = float(existing.get("expense", 0.0) or 0.0)

            if abs(existing_income - new_income) > 0.005 or abs(existing_expense - new_expense) > 0.005:
                continue

            existing_party = str(existing.get("counterparty", "")).strip().lower()
            existing_reason = str(existing.get("reason", "")).strip().lower()

            party_match = (existing_party == new_party) or (new_party in existing_party) or (existing_party in new_party)
            reason_match = (
                (existing_reason == new_reason)
                or (new_reason in existing_reason)
                or (existing_reason in new_reason)
                or ("import" in existing_reason)
                or ("import" in new_reason)
            )

            if party_match or reason_match:
                match_idx = idx
                break

        if match_idx >= 0:
            pool.pop(match_idx)
            duplicates.append(new_entry)
        else:
            non_duplicates.append(new_entry)

    return non_duplicates, duplicates
