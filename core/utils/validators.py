"""
ASB€L — Belgian business validators (modulo 97, CBE, IBAN, NRN, e-mail, postal code)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re


def validate_modulo97(number_str: str) -> bool:
    """
    Check a Belgian modulo-97 control number.

    The last two digits must equal the remainder of the division of the preceding digits by 97
    (97 when the remainder is 0). Any non-digit character is ignored.

    Args:
        number_str: Number to check, with or without separators.

    Returns:
        True if the control digits are correct (and at least 3 digits are given).
    """
    digits = re.sub(r"\D", "", str(number_str or ""))
    if len(digits) < 3:
        return False
    base = int(digits[:-2])
    check = int(digits[-2:])
    remainder = base % 97
    expected = 97 if remainder == 0 else remainder
    return check == expected


def validate_complement97(number_str: str) -> bool:
    """
    Check a Belgian control number based on the complement to 97.

    The last two digits must equal 97 minus the remainder of the division of the preceding
    digits by 97. This is the rule of the CBE number and of the national register number.
    Any non-digit character is ignored.

    Args:
        number_str: Number to check, with or without separators.

    Returns:
        True if the control digits are correct (and at least 3 digits are given).
    """
    digits = re.sub(r"\D", "", str(number_str or ""))
    if len(digits) < 3:
        return False
    base = int(digits[:-2])
    check = int(digits[-2:])
    return check == 97 - base % 97


def validate_cbe_number(cbe_str: str) -> bool:
    """
    Check an enterprise number of the Crossroads Bank for Enterprises (CBE / BCE).

    A 9-digit number is completed with a leading zero. The number must have 10 digits,
    start with 0 or 1 and pass the complement-to-97 check.
    """
    digits = re.sub(r"\D", "", str(cbe_str or ""))
    if len(digits) == 9:
        digits = "0" + digits
    if len(digits) != 10:
        return False
    if digits[0] not in ("0", "1"):
        return False
    return validate_complement97(digits)


def validate_belgian_iban(iban_str: str) -> bool:
    """
    Check a Belgian IBAN: "BE" prefix, 16 characters, and a valid modulo-97 on the 12-digit BBAN.

    Spaces and letter case are ignored.
    """
    clean = re.sub(r"\s+", "", str(iban_str or "")).upper()
    if not clean.startswith("BE") or len(clean) != 16:
        return False
    bban = clean[4:]
    if len(bban) != 12 or not bban.isdigit():
        return False
    return validate_modulo97(bban)


def validate_structured_communication(comm_str: str) -> bool:
    """Check a Belgian structured communication (VCS): 12 digits with a valid modulo-97."""
    clean = re.sub(r"\D", "", str(comm_str or ""))
    if len(clean) != 12:
        return False
    return validate_modulo97(clean)


def validate_nrn(nrn_str: str) -> bool:
    """
    Check a Belgian National Register Number (NRN): 11 digits with a valid complement to 97.

    Persons born in or after 2000 are supported (the base is then prefixed with "2").
    """
    digits = re.sub(r"\D", "", str(nrn_str or ""))
    if len(digits) != 11:
        return False
    return validate_complement97(digits) or validate_complement97("2" + digits)


# Alias for backward compatibility
validate_national_number = validate_nrn


def validate_email(email_str: str) -> bool:
    """Check the basic syntax of an e-mail address (``local@domain.tld``)."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, str(email_str or "").strip()))


def validate_postal_code(pc_str: str) -> bool:
    """Check a Belgian postal code: 4 digits between 1000 and 9999."""
    digits = re.sub(r"\D", "", str(pc_str or ""))
    if len(digits) != 4:
        return False
    code = int(digits)
    return 1000 <= code <= 9999
