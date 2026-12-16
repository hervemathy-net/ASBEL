"""
Encryption — password based encryption of the container backups (scrypt + AES-256-GCM)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import hashlib
import os
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Layout of an encrypted file: MAGIC, format version (1 byte), salt, nonce, then the ciphertext
# followed by its authentication tag. The header is authenticated together with the data.
MAGIC = b"ASBELENC"
FORMAT_VERSION = 1
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
HEADER_SIZE = len(MAGIC) + 1 + SALT_SIZE + NONCE_SIZE

SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_MAX_MEMORY = 128 * 1024 * 1024


class DecryptionError(Exception):
    """Raised when data cannot be decrypted (wrong password, corrupted or unknown format)."""


def _derive_key(password: str, salt: bytes) -> bytes:
    """Derive the AES-256 key from the password with scrypt."""
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        maxmem=SCRYPT_MAX_MEMORY,
        dklen=KEY_SIZE,
    )


def encrypt_data(data: bytes, password: str) -> bytes:
    """
    Encrypt data with a password.

    Args:
        data: Bytes to encrypt.
        password: Password the key is derived from.

    Returns:
        The encrypted blob (header, ciphertext and authentication tag).
    """
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    header = MAGIC + bytes([FORMAT_VERSION]) + salt + nonce
    ciphertext = AESGCM(_derive_key(password, salt)).encrypt(nonce, data, header)
    return header + ciphertext


def decrypt_data(blob: bytes, password: str) -> bytes:
    """
    Decrypt a blob produced by ``encrypt_data``.

    Args:
        blob: The encrypted blob.
        password: Password the key is derived from.

    Returns:
        The original bytes.

    Raises:
        DecryptionError: When the format is unknown, the password is wrong or the data was altered.
    """
    if len(blob) <= HEADER_SIZE or not blob.startswith(MAGIC):
        raise DecryptionError("Not an encrypted ASB€L file")
    if blob[len(MAGIC)] != FORMAT_VERSION:
        raise DecryptionError("Unsupported encryption format version")

    start = len(MAGIC) + 1
    salt = blob[start : start + SALT_SIZE]
    nonce = blob[start + SALT_SIZE : HEADER_SIZE]
    try:
        return AESGCM(_derive_key(password, salt)).decrypt(nonce, blob[HEADER_SIZE:], blob[:HEADER_SIZE])
    except InvalidTag:
        raise DecryptionError("Wrong password or corrupted data") from None


def is_encrypted_file(path: str | Path) -> bool:
    """Return True when the file exists and starts with the signature of an encrypted ASB€L file."""
    try:
        with open(path, "rb") as file:
            return file.read(len(MAGIC)) == MAGIC
    except OSError:
        return False
