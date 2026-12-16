"""
BankParserManager — Import of bank statements (Belgian CSV exports): detection, parsing and PCMN classification
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import csv
import json
import logging
import os
import re
from decimal import Decimal, InvalidOperation
from typing import Any, ClassVar

from core.managers.i18n import SUPPORTED_LANGUAGES, I18nManager
from core.managers.pcmn import PCMNManager
from core.managers.session import SessionManager
from core.models.journal_entry import ACCOUNT_BANK, JournalEntry
from core.utils.filenames import IMPORT_PRESETS_FILE
from core.utils.money import quantize_money

logger = logging.getLogger("ASBEL.BankParserManager")

# Language-independent codes of the date formats stored in the presets (translated by the UI through ``ip_fmt_*``).
DATE_FORMAT_DMY_SLASH = "dmy_slash"
DATE_FORMAT_YMD_DASH = "ymd_dash"
DATE_FORMAT_DMY_DASH = "dmy_dash"

# Date format codes that write the day first.
_DAY_FIRST_DATE_FORMATS = (DATE_FORMAT_DMY_SLASH, DATE_FORMAT_DMY_DASH)

# Code of the generic preset: kept as saved when the presets are loaded (its label is the ``ip_preset_custom`` key).
CUSTOM_PRESET = "custom"

# Date as stored in a journal entry.
_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class BankParserManager:
    """
    Detects the layout of a bank statement CSV, parses it and turns each line into a ``JournalEntry``
    classified with a PCMN account.

    A column mapping (preset) is a dictionary with the keys ``delimiter``, ``start_line`` (1-based line
    of the first data row), ``date_format`` (``dmy_slash``, ``ymd_dash`` or ``dmy_dash``), ``encoding``,
    ``amount_mode`` ("single" = one signed amount
    column, "double" = separate debit and credit columns) and the 1-based column numbers ``col_date``,
    ``col_counterparty``, ``col_reason``, ``col_amount``, ``col_debit``, ``col_credit`` and ``col_balance``
    (0 = column not used).

    A preset created by the user may also carry ``header``: the normalised header row of the file it was
    made for, used to recognise that layout again.
    """

    DEFAULT_IMPORT_PRESETS: ClassVar[dict[str, dict[str, Any]]] = {
        "beobank": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "ISO-8859-1",
            "amount_mode": "double",
            "col_date": 1,
            "col_debit": 3,
            "col_credit": 4,
            "col_counterparty": 5,
            "col_balance": 6,
            "col_reason": 7,
            "col_amount": 0,
        },
        "belfius": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 2,
            "col_counterparty": 5,
            "col_amount": 11,
            "col_reason": 15,
            "col_debit": 0,
            "col_credit": 0,
            "col_balance": 0,
        },
        "bnp_paribas_fortis": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 2,
            "col_amount": 4,
            "col_counterparty": 9,
            "col_reason": 10,
            "col_debit": 0,
            "col_credit": 0,
            "col_balance": 0,
        },
        "kbc_cbc": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "ISO-8859-1",
            "amount_mode": "double",
            "col_date": 6,
            "col_balance": 10,
            "col_credit": 11,
            "col_debit": 12,
            "col_counterparty": 15,
            "col_reason": 18,
            "col_amount": 0,
        },
        "ing_belgium": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 5,
            "col_amount": 7,
            "col_counterparty": 9,
            "col_reason": 11,
            "col_debit": 0,
            "col_credit": 0,
            "col_balance": 0,
        },
        "argenta": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 2,
            "col_amount": 6,
            "col_counterparty": 10,
            "col_reason": 11,
            "col_debit": 0,
            "col_credit": 0,
            "col_balance": 0,
        },
        CUSTOM_PRESET: {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "UTF-8",
            "amount_mode": "single",
            "col_date": 1,
            "col_counterparty": 2,
            "col_reason": 3,
            "col_amount": 4,
            "col_debit": 0,
            "col_credit": 0,
            "col_balance": 0,
        },
    }

    @classmethod
    def load_import_presets(cls) -> dict[str, dict[str, Any]]:
        """
        Return the presets saved in the active container, completed with the built-in ones.

        The built-in bank presets always override the saved ones so that they stay up to date;
        the custom preset and the presets created by the user are kept as saved. A saved preset
        whose settings are invalid (unknown date format or amount mode) is ignored.
        """
        path = SessionManager.get_path(IMPORT_PRESETS_FILE)
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        merged = dict(cls.DEFAULT_IMPORT_PRESETS)
                        for name, preset in data.items():
                            if cls.is_builtin_preset(name) and name != CUSTOM_PRESET:
                                continue
                            if cls._is_valid_preset(preset):
                                merged[name] = preset
                            else:
                                logger.warning(f"Ignored invalid import preset: {name}")
                        return merged
            except Exception as err:
                logger.warning(f"Cannot read {IMPORT_PRESETS_FILE}: {err}")
        return dict(cls.DEFAULT_IMPORT_PRESETS)

    @classmethod
    def is_builtin_preset(cls, code: str) -> bool:
        """Return True when the code is one of the built-in presets (banks and custom)."""
        return code in cls.DEFAULT_IMPORT_PRESETS

    @staticmethod
    def _is_valid_preset(preset: Any) -> bool:
        """Return True when a saved preset carries a known date format and amount mode."""
        return (
            isinstance(preset, dict)
            and preset.get("date_format") in (DATE_FORMAT_DMY_SLASH, DATE_FORMAT_YMD_DASH, DATE_FORMAT_DMY_DASH)
            and preset.get("amount_mode") in ("single", "double")
        )

    @classmethod
    def validate_preset_name(cls, name: str, presets: dict[str, dict[str, Any]]) -> str | None:
        """
        Check the name given to a new preset.

        Args:
            name: Name typed by the user.
            presets: Presets already known.

        Returns:
            The ``TRANSLATIONS`` key of the error message, or None when the name is acceptable.
        """
        clean = str(name or "").strip()
        if not clean:
            return "ip_name_empty"

        reserved = {code.casefold() for code in cls.DEFAULT_IMPORT_PRESETS}
        for code in cls.DEFAULT_IMPORT_PRESETS:
            reserved.update(I18nManager.tr(f"ip_preset_{code}", lang).casefold() for lang in SUPPORTED_LANGUAGES)
        if clean.casefold() in reserved:
            return "ip_name_reserved"

        if clean.casefold() in {str(code).casefold() for code in presets}:
            return "ip_name_exists"
        return None

    @classmethod
    def read_header(cls, filepath: str, preset: dict[str, Any]) -> list[str]:
        """
        Read the header row of a statement, with the delimiter, encoding and start line of a preset.

        Args:
            filepath: Path of the CSV file.
            preset: Column mapping giving ``delimiter``, ``encoding`` and ``start_line``.

        Returns:
            The cells of the line before the first data row, stripped and lowercased
            (empty when the file has no header line or cannot be read).
        """
        start_line = int(preset.get("start_line", 2))
        if start_line < 2 or not filepath or not os.path.exists(filepath):
            return []
        try:
            with open(filepath, encoding=preset.get("encoding", "ISO-8859-1"), errors="replace") as f:
                lines = f.readlines()
            if start_line - 2 >= len(lines):
                return []
            row = next(csv.reader([lines[start_line - 2]], delimiter=preset.get("delimiter", ";")), [])
        except (OSError, LookupError, csv.Error) as err:
            logger.debug(f"Cannot read the header of {filepath}: {err}")
            return []
        return [cell.replace("\ufeff", "").strip().lower() for cell in row]

    @classmethod
    def find_user_preset(cls, filepath: str) -> tuple[str, dict[str, Any]] | None:
        """
        Find the preset created by the user whose stored header row matches the file.

        Returns:
            A tuple ``(preset name, preset)``, or None when no preset matches.
        """
        for code, preset in cls.load_import_presets().items():
            if cls.is_builtin_preset(code):
                continue
            header = preset.get("header")
            if header and cls.read_header(filepath, preset) == header:
                return code, preset
        return None

    @classmethod
    def save_import_presets(cls, presets: dict[str, dict[str, Any]]):
        """Write the presets to the active container (failures are logged, never raised)."""
        path = SessionManager.get_path(IMPORT_PRESETS_FILE)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(presets, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Cannot save {IMPORT_PRESETS_FILE}: {err}")

    @staticmethod
    def get_preset_label(code: str) -> str:
        """Return the translated label of a preset code (the code itself when it has no label)."""
        key = f"ip_preset_{code}"
        label = I18nManager.tr(key)
        return code if label == key else label

    @classmethod
    def normalize_date(cls, date_str: str, date_format: str = DATE_FORMAT_DMY_SLASH) -> str:
        """
        Convert a date written in a bank export to ISO format (YYYY-MM-DD).

        Args:
            date_str: Raw date (``31/12/2026``, ``31-12-2026``, ``2026-12-31``...).
            date_format: Format code of the preset; day-first formats are read as DD/MM/YYYY.

        Returns:
            The ISO date, or the input unchanged when it cannot be interpreted.
        """
        raw = str(date_str or "").strip()
        if not raw:
            return ""
        if re.match(r"^\d{4}-\d{2}-\d{2}$", raw):
            return raw
        parts = re.split(r"[/.\\-]", raw)
        if len(parts) == 3:
            first, second, third = parts[0].zfill(2), parts[1].zfill(2), parts[2]
            if len(third) == 4 and date_format in _DAY_FIRST_DATE_FORMATS:
                return f"{third}-{second}-{first}"
            elif len(first) == 4:
                return f"{first}-{second}-{third.zfill(2)}"
        return raw

    @staticmethod
    def _parse_decimal(raw: Any) -> Decimal | None:
        """
        Parse an amount written in a bank export.

        Spaces (including non-breaking ones) and the euro sign are ignored. The last separator
        found is taken as the decimal one, so ``1.234,56`` and ``1,234.56`` both give 1234.56.

        Returns:
            The amount quantized to 2 decimals, or None when it is empty or invalid.
        """
        text = str(raw or "").replace("€", "")
        text = re.sub(r"[\s\u00a0\u202f]", "", text)
        if not text:
            return None
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
        try:
            return quantize_money(Decimal(text))
        except InvalidOperation:
            return None

    @classmethod
    def _preset_config(cls, name: str, encoding: str, **overrides: Any) -> dict[str, Any]:
        """Build a detected configuration from a built-in preset, with the detected encoding."""
        config = {"preset": name, **cls.DEFAULT_IMPORT_PRESETS[name]}
        config["encoding"] = encoding
        config.update(overrides)
        return config

    @classmethod
    def auto_detect_config(cls, filepath: str) -> dict[str, Any] | None:
        """
        Guess the column mapping of a bank statement CSV from its file name and header line.

        The encoding and the delimiter are detected on the first lines. A known bank layout
        (Beobank, BNP Paribas Fortis, Belfius, KBC/CBC, ING, Argenta) is recognised from the file name
        or the header; otherwise the columns are guessed from the header labels.

        Returns:
            A column mapping with an extra ``preset`` key (name of the matching preset),
            or None when the file does not exist or cannot be read.
        """
        if not filepath or not os.path.exists(filepath):
            return None

        encodings = ["ISO-8859-1", "UTF-8", "CP1252"]
        best_encoding = "ISO-8859-1"
        lines = []

        for encoding in encodings:
            try:
                with open(filepath, encoding=encoding) as f:
                    lines = [f.readline() for _ in range(25)]
                lines = [line for line in lines if line.strip()]
                if lines:
                    best_encoding = encoding
                    break
            except Exception as err:
                logger.debug(f"Encoding {encoding} failed for {filepath}: {err}")

        if not lines:
            return None

        best_delimiter = ";"
        max_columns = 0
        for delimiter in [";", ",", "\t"]:
            counts = [len(line.split(delimiter)) for line in lines[:5]]
            if counts and min(counts) > 1 and min(counts) > max_columns:
                max_columns = min(counts)
                best_delimiter = delimiter

        header_keywords = ["date", "datum", "tiers", "libellé", "libelle", "nom", "montant", "débit", "debit", "crédit", "credit", "solde", "compte"]
        start_line = 2
        header_row = []
        for index, line in enumerate(lines, 1):
            cells = [cell.strip().lower() for cell in line.split(best_delimiter)]
            if any(keyword in "".join(cells) for keyword in header_keywords):
                start_line = index + 1
                header_row = cells
                break

        file_name = os.path.basename(filepath).lower()
        header_text = "".join(header_row)

        if "beobank" in file_name or ("débit" in header_row and "crédit" in header_row and "libellé" in header_row):
            return cls._preset_config("beobank", best_encoding)
        elif "fortis" in file_name or "bnp" in file_name or "numéro de séquence" in header_text or "date d'exécution" in header_text:
            return cls._preset_config("bnp_paribas_fortis", best_encoding)
        elif "belfius" in file_name or "date de comptabilisation" in header_text or "nom contrepartie" in header_text:
            return cls._preset_config("belfius", best_encoding, start_line=start_line)
        elif (
            "kbc" in file_name
            or "cbc" in file_name
            or "nom de la rubrique" in header_text
            or ("crédit" in header_text and "débit" in header_text and "contrepartie" in header_text)
        ):
            return cls._preset_config("kbc_cbc", best_encoding)
        elif "ing" in file_name or ("date comptable" in header_text and "détails du mouvement" in header_text):
            return cls._preset_config("ing_belgium", best_encoding)
        elif "argenta" in file_name or "date de l'opération" in header_text or "communication 1" in header_text:
            return cls._preset_config("argenta", best_encoding)

        col_date = 1
        col_counterparty = 2
        col_reason = 3
        col_amount = 4
        col_debit = 0
        col_credit = 0
        col_balance = 0
        amount_mode = "single"

        if header_row:
            for index, label in enumerate(header_row, 1):
                if any(keyword in label for keyword in ["date", "datum", "execution", "comptabilisation"]):
                    col_date = index
                elif any(keyword in label for keyword in ["libelle", "libellé", "contrepartie", "tiers", "nom"]):
                    col_counterparty = index
                elif any(keyword in label for keyword in ["motif", "communication", "remarque", "detail", "message"]):
                    col_reason = index
                elif "debit" in label or "débit" in label:
                    col_debit = index
                    amount_mode = "double"
                elif "credit" in label or "crédit" in label:
                    col_credit = index
                    amount_mode = "double"
                elif any(keyword in label for keyword in ["montant", "bedrag", "amount"]):
                    col_amount = index
                elif "solde" in label or "saldo" in label:
                    col_balance = index

        return {
            "preset": CUSTOM_PRESET,
            "delimiter": best_delimiter,
            "start_line": start_line,
            "encoding": best_encoding,
            "amount_mode": amount_mode,
            "col_date": col_date,
            "col_counterparty": col_counterparty,
            "col_reason": col_reason,
            "col_amount": col_amount,
            "col_debit": col_debit,
            "col_credit": col_credit,
            "col_balance": col_balance,
        }

    @staticmethod
    def _balance_gaps(entries: list[JournalEntry], order: list[int]) -> dict[int, Decimal]:
        """Return, by entry index, the gap of each entry whose balance does not follow the previous one in the given order."""
        gaps: dict[int, Decimal] = {}
        for previous_index, index in zip(order, order[1:], strict=False):
            previous, current = entries[previous_index], entries[index]
            if previous.balance is None or current.balance is None:
                continue
            gap = current.balance - (previous.balance + current.net_amount)
            if gap != Decimal("0.00"):
                gaps[index] = gap
        return gaps

    @staticmethod
    def _chain_day(entries: list[JournalEntry], indexes: list[int], start: Decimal) -> list[int]:
        """Return the entry indexes of a day that follow one another by balance, starting from the balance ``start``."""
        chain: list[int] = []
        remaining = list(indexes)
        balance = start
        while True:
            following = next(
                (i for i in remaining if entries[i].balance is not None and entries[i].balance == balance + entries[i].net_amount),
                None,
            )
            if following is None:
                return chain
            chain.append(following)
            remaining.remove(following)
            balance = entries[following].balance

    @classmethod
    def _order_day(cls, entries: list[JournalEntry], indexes: list[int], start: Decimal | None) -> list[int]:
        """
        Order the entries of one day so that their balances follow one another.

        Args:
            entries: All the entries of the statement.
            indexes: Indexes of the entries of the day, in file order.
            start: Balance at the end of the previous day, or None when unknown.

        Returns:
            The longest chain found, then the entries that do not fit in it in file order.
        """
        with_balance = [i for i in indexes if entries[i].balance is not None]
        starts = [] if start is None else [start]
        starts += [entries[i].balance - entries[i].net_amount for i in with_balance]
        best: list[int] = []
        for candidate in starts:
            chain = cls._chain_day(entries, indexes, candidate)
            if len(chain) > len(best):
                best = chain
            if len(best) == len(with_balance):
                break
        return best + [i for i in indexes if i not in best]

    @classmethod
    def _chronological_order(cls, entries: list[JournalEntry]) -> list[int]:
        """Return the entry indexes from the oldest to the newest, the lines of a same day being chained by their balances."""
        days: dict[str, list[int]] = {}
        for index, entry in enumerate(entries):
            days.setdefault(entry.date, []).append(index)

        order: list[int] = []
        balance: Decimal | None = None
        for date in sorted(days):
            day_order = cls._order_day(entries, days[date], balance)
            order.extend(day_order)
            last = next((entries[i].balance for i in reversed(day_order) if entries[i].balance is not None), None)
            if last is not None:
                balance = last
        return order

    @classmethod
    def find_balance_gaps(cls, entries: list[JournalEntry]) -> dict[int, Decimal]:
        """
        Check that each balance of a statement equals the previous balance plus the income minus the expense.

        The lines are sorted by date, whatever the order of the file. Inside a day, they are ordered so that
        the balances follow one another. A line without balance cannot be checked. A missing operation
        breaks the chain only once.

        Args:
            entries: Entries parsed from one statement, in file order.

        Returns:
            For each entry that does not follow the previous one (by index in ``entries``), the gap
            ``balance - expected balance``.
        """
        return cls._balance_gaps(entries, cls._chronological_order(entries))

    @classmethod
    def get_closing_balance(cls, entries: list[JournalEntry]) -> tuple[str, Decimal] | None:
        """
        Return the balance of the most recent line of a statement that carries a balance.

        Args:
            entries: Entries parsed from one statement, in file order.

        Returns:
            A tuple ``(ISO date, balance)``, or None when no line has a balance.
        """
        for index in reversed(cls._chronological_order(entries)):
            if entries[index].balance is not None:
                return entries[index].date, entries[index].balance
        return None

    @classmethod
    def get_opening_index(cls, entries: list[JournalEntry]) -> int | None:
        """
        Return the index of the oldest line of a statement.

        Args:
            entries: Entries parsed from one statement, in file order.

        Returns:
            The index in ``entries`` of the chronologically first line, or None when there is no entry.
        """
        order = cls._chronological_order(entries)
        return order[0] if order else None

    @classmethod
    def parse_file(cls, filepath: str, preset: dict[str, Any] | None = None) -> list[JournalEntry]:
        """
        Parse a bank statement CSV into journal entries.

        Rows without a date or without a non-zero amount are skipped. Each entry is posted on the
        bank account, with the translated "bank" category and a PCMN code guessed from its reason.

        Args:
            filepath: Path of the CSV file.
            preset: Column mapping to use. When omitted, it is detected with ``auto_detect_config``.

        Returns:
            The entries found (empty when the file is missing, unreadable or its layout is unknown).
            ``balance`` is None when the line has no balance, and ``balance_gap`` is set on the lines whose
            balance does not follow the previous line (see ``find_balance_gaps``).
        """
        if not filepath or not os.path.exists(filepath):
            logger.error(f"Bank statement not found: {filepath}")
            return []

        config = preset or cls.auto_detect_config(filepath)
        if not config:
            logger.warning(f"Cannot determine the layout of {filepath}")
            return []

        delimiter = config.get("delimiter", ";")
        start_line = int(config.get("start_line", 2))
        date_format = config.get("date_format", DATE_FORMAT_DMY_SLASH)
        encoding = config.get("encoding", "ISO-8859-1")
        is_double = config.get("amount_mode", "single") == "double"

        idx_date = int(config.get("col_date", 1)) - 1
        idx_counterparty = int(config.get("col_counterparty", 2)) - 1
        idx_reason = int(config.get("col_reason", 3)) - 1
        idx_amount = int(config.get("col_amount", 4)) - 1
        idx_debit = int(config.get("col_debit", 0)) - 1
        idx_credit = int(config.get("col_credit", 0)) - 1
        idx_balance = int(config.get("col_balance", 0)) - 1

        entries = []
        lines = []
        try:
            with open(filepath, encoding=encoding, errors="replace") as f:
                lines = f.readlines()
        except Exception as err:
            logger.warning(f"Reading with encoding {encoding} failed, falling back to latin1: {err}")
            try:
                with open(filepath, encoding="latin1", errors="replace") as f:
                    lines = f.readlines()
            except Exception as err2:
                logger.error(f"Cannot read the file: {err2}")
                return []

        if start_line - 1 >= len(lines):
            return entries

        def cell(row: list[str], index: int) -> Decimal | None:
            """Amount of a column, or None when the column is unused, missing or invalid."""
            if 0 <= index < len(row):
                return cls._parse_decimal(row[index])
            return None

        for row in csv.reader(lines[start_line - 1 :], delimiter=delimiter):
            if not row:
                continue

            max_required = max(idx_date, idx_counterparty, idx_reason)
            max_required = max(max_required, idx_debit, idx_credit) if is_double else max(max_required, idx_amount)
            if len(row) <= max_required:
                continue

            date_value = cls.normalize_date(row[idx_date].strip() if idx_date < len(row) else "", date_format)
            counterparty = row[idx_counterparty].strip() if idx_counterparty < len(row) else I18nManager.tr("jr_default_counterparty")
            reason = row[idx_reason].strip() if idx_reason < len(row) else I18nManager.tr("jr_import_reason")
            balance = cell(row, idx_balance)

            income = Decimal("0.00")
            expense = Decimal("0.00")
            if is_double:
                credit = cell(row, idx_credit)
                debit = cell(row, idx_debit)
                if credit is not None:
                    income = abs(credit)
                if debit is not None:
                    expense = abs(debit)
            else:
                amount = cell(row, idx_amount)
                if amount is None:
                    logger.debug(f"Invalid amount in CSV row: {row}")
                elif amount < Decimal("0.00"):
                    expense = abs(amount)
                else:
                    income = amount

            if (income > Decimal("0.00") or expense > Decimal("0.00")) and date_value:
                entries.append(
                    JournalEntry(
                        date=date_value,
                        counterparty=counterparty,
                        reason=reason,
                        category=I18nManager.tr("bank"),
                        pcmn_code=PCMNManager.detect_pcmn_code(reason, counterparty, is_income=income > Decimal("0.00")),
                        income=income,
                        expense=expense,
                        balance=balance,
                        account=ACCOUNT_BANK,
                        note=I18nManager.tr("jr_import_note").format(preset=cls.get_preset_label(config.get("preset", "CSV"))),
                        supporting_doc="—",
                    )
                )

        for index, gap in cls.find_balance_gaps(entries).items():
            entries[index].balance_gap = gap

        return entries

    @classmethod
    def parse_known_file(cls, filepath: str) -> tuple[str, list[JournalEntry]] | None:
        """
        Parse a bank statement CSV only when its layout matches a preset created by the user
        (same header row) or a built-in bank preset.

        Args:
            filepath: Path of the CSV file.

        Returns:
            A tuple ``(preset code, entries)``, or None when the layout is unknown (or only a generic
            guess), when the file cannot be read, when no row is extracted or when a row does not
            carry a valid date.
        """
        try:
            user_match = cls.find_user_preset(filepath)
            if user_match:
                config = {**user_match[1], "preset": user_match[0]}
            else:
                config = cls.auto_detect_config(filepath)
                if not config or config.get("preset") == CUSTOM_PRESET:
                    return None
            entries = cls.parse_file(filepath, config)
        except Exception as err:
            logger.warning(f"Cannot read {filepath} with a known preset: {err}")
            return None
        if not entries or any(not _ISO_DATE.match(str(entry.date)) for entry in entries):
            return None
        return config["preset"], entries
