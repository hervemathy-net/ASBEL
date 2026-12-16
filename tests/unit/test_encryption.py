"""
Unit tests for the password based encryption of the container backups
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import pytest

from core.utils.encryption import DecryptionError, decrypt_data, encrypt_data, is_encrypted_file


def test_round_trip():
    blob = encrypt_data(b"donnees ASBEL", "mot-de-passe")
    assert blob != b"donnees ASBEL"
    assert decrypt_data(blob, "mot-de-passe") == b"donnees ASBEL"


def test_wrong_password_is_refused():
    blob = encrypt_data(b"donnees", "bon-mot-de-passe")
    with pytest.raises(DecryptionError):
        decrypt_data(blob, "mauvais-mot-de-passe")


def test_altered_data_is_detected():
    blob = bytearray(encrypt_data(b"donnees", "mot-de-passe"))
    blob[-1] ^= 0x01
    with pytest.raises(DecryptionError):
        decrypt_data(bytes(blob), "mot-de-passe")


def test_altered_header_is_detected():
    blob = bytearray(encrypt_data(b"donnees", "mot-de-passe"))
    blob[10] ^= 0x01
    with pytest.raises(DecryptionError):
        decrypt_data(bytes(blob), "mot-de-passe")


def test_plain_data_is_refused():
    with pytest.raises(DecryptionError):
        decrypt_data(b"PK\x03\x04 not encrypted at all, just a long enough content", "mot-de-passe")


def test_two_encryptions_differ():
    assert encrypt_data(b"donnees", "mot-de-passe") != encrypt_data(b"donnees", "mot-de-passe")


def test_is_encrypted_file(tmp_path):
    encrypted = tmp_path / "chiffre.asbel"
    encrypted.write_bytes(encrypt_data(b"donnees", "mot-de-passe"))
    plain = tmp_path / "clair.asbel"
    plain.write_bytes(b"PK\x03\x04 zip content")
    assert is_encrypted_file(encrypted)
    assert not is_encrypted_file(plain)
    assert not is_encrypted_file(tmp_path / "absent.asbel")
