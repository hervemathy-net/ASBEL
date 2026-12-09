"""
ASB€L v0.7.64 — Validateurs Métier Belges (Modulo 97, NRN, Email, Code postal)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re


def validate_modulo97(number_str: str) -> bool:
    digits = re.sub(r"\D", "", str(number_str or ""))
    if len(digits) < 3:
        return False
    base = int(digits[:-2])
    check = int(digits[-2:])
    remainder = base % 97
    expected = 97 if remainder == 0 else remainder
    return check == expected


def validate_bce_number(bce_str: str) -> bool:
    digits = re.sub(r"\D", "", str(bce_str or ""))
    if len(digits) == 9:
        digits = "0" + digits
    if len(digits) != 10:
        return False
    if digits[0] not in ("0", "1"):
        return False
    return validate_modulo97(digits)


def validate_belgian_iban(iban_str: str) -> bool:
    clean = re.sub(r"\s+", "", str(iban_str or "")).upper()
    if not clean.startswith("BE") or len(clean) != 16:
        return False
    bban = clean[4:]
    if len(bban) != 12 or not bban.isdigit():
        return False
    return validate_modulo97(bban)


def validate_structured_communication(comm_str: str) -> bool:
    clean = re.sub(r"\D", "", str(comm_str or ""))
    if len(clean) != 12:
        return False
    return validate_modulo97(clean)


def validate_nrn(nrn_str: str) -> bool:
    digits = re.sub(r"\D", "", str(nrn_str or ""))
    if len(digits) != 11:
        return False
    base_9 = int(digits[:9])
    check_2 = int(digits[9:])
    rem1 = base_9 % 97
    chk1 = 97 if rem1 == 0 else rem1
    if check_2 == chk1:
        return True
    base_9_2000 = int("2" + digits[:9])
    rem2 = base_9_2000 % 97
    chk2 = 97 if rem2 == 0 else rem2
    return check_2 == chk2


def validate_email(email_str: str) -> bool:
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, str(email_str or "").strip()))


def validate_postal_code(pc_str: str) -> bool:
    digits = re.sub(r"\D", "", str(pc_str or ""))
    if len(digits) != 4:
        return False
    code = int(digits)
    return 1000 <= code <= 9999


# Aliases en français pour la cohérence des modules UI et tests
valider_bce = validate_bce_number
valider_iban_belge = validate_belgian_iban
valider_communication_structuree = validate_structured_communication
valider_nrn = validate_nrn
valider_email = validate_email
valider_code_postal = validate_postal_code
