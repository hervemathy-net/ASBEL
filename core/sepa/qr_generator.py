"""
SEPA EPC-QR generator compliant with ISO 18004.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re
import unicodedata
from typing import ClassVar


def strip_accents_qr(text: str) -> str:
    """
    Remove the accents of a text and expand the ligatures (æ, œ, ß), as required by the EPC-QR payload.

    Args:
        text: Text to clean (None and empty values give an empty string).

    Returns:
        The text without accents, stripped of its surrounding spaces.
    """
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFD", str(text).strip())
    clean = "".join([c for c in nfkd if unicodedata.category(c) != "Mn"])
    return clean.replace("æ", "ae").replace("Æ", "AE").replace("œ", "oe").replace("Œ", "OE").replace("ß", "ss")


class PureQRCode:
    """Pure Python QR Code generator compliant with ISO/IEC 18004 (Byte Mode, V1-V10, BCH 15,5 and 18,6)."""

    SPECS: ClassVar[dict[tuple[int, str], tuple]] = {
        (1, "L"): (1, 26, 7, 1, 19, 0, 0, []),
        (1, "M"): (1, 26, 10, 1, 16, 0, 0, []),
        (2, "L"): (2, 44, 10, 1, 34, 0, 0, [6, 18]),
        (2, "M"): (2, 44, 16, 1, 28, 0, 0, [6, 18]),
        (3, "L"): (3, 70, 15, 1, 55, 0, 0, [6, 22]),
        (3, "M"): (3, 70, 26, 1, 44, 0, 0, [6, 22]),
        (4, "L"): (4, 100, 20, 1, 80, 0, 0, [6, 26]),
        (4, "M"): (4, 100, 36, 2, 32, 0, 0, [6, 26]),
        (5, "L"): (5, 134, 26, 1, 108, 0, 0, [6, 30]),
        (5, "M"): (5, 134, 48, 2, 43, 0, 0, [6, 30]),
        (6, "L"): (6, 172, 36, 2, 68, 0, 0, [6, 34]),
        (6, "M"): (6, 172, 64, 4, 27, 0, 0, [6, 34]),
        (7, "L"): (7, 196, 40, 2, 78, 0, 0, [6, 22, 38]),
        (7, "M"): (7, 196, 72, 4, 31, 0, 0, [6, 22, 38]),
        (8, "L"): (8, 242, 48, 2, 97, 0, 0, [6, 24, 42]),
        (8, "M"): (8, 242, 88, 2, 38, 2, 39, [6, 24, 42]),
        (9, "L"): (9, 292, 60, 2, 116, 0, 0, [6, 26, 46]),
        (9, "M"): (9, 292, 110, 3, 36, 2, 37, [6, 26, 46]),
        (10, "L"): (10, 346, 72, 2, 68, 2, 69, [6, 28, 50]),
        (10, "M"): (10, 346, 130, 4, 43, 1, 44, [6, 28, 50]),
    }

    EXP: ClassVar[list[int]] = [0] * 512
    LOG: ClassVar[list[int]] = [0] * 256
    _gf_inited = False

    @classmethod
    def _init_gf(cls):
        """Fill the exponent and logarithm tables of the Galois field GF(256)."""
        if cls._gf_inited:
            return
        x = 1
        for i in range(255):
            cls.EXP[i] = x
            cls.EXP[i + 255] = x
            cls.LOG[x] = i
            x <<= 1
            if x & 256:
                x ^= 285
        cls._gf_inited = True

    @classmethod
    def poly_mul(cls, p1, p2):
        """Multiply two polynomials over GF(256)."""
        r = [0] * (len(p1) + len(p2) - 1)
        for i, a in enumerate(p1):
            if a == 0:
                continue
            for j, b in enumerate(p2):
                if b == 0:
                    continue
                r[i + j] ^= cls.EXP[cls.LOG[a] + cls.LOG[b]]
        return r

    @classmethod
    def poly_mod(cls, msg, gen):
        """Remainder of the division of ``msg`` by the generator polynomial ``gen`` (Reed-Solomon)."""
        res = list(msg)
        for i in range(len(msg) - len(gen) + 1):
            coef = res[i]
            if coef != 0:
                for j in range(1, len(gen)):
                    if gen[j] != 0:
                        res[i + j] ^= cls.EXP[cls.LOG[coef] + cls.LOG[gen[j]]]
        return res[len(msg) - len(gen) + 1 :]

    @classmethod
    def rs_generator(cls, nbytes):
        """Reed-Solomon generator polynomial for ``nbytes`` error-correction bytes."""
        g = [1]
        for i in range(nbytes):
            g = cls.poly_mul(g, [1, cls.EXP[i]])
        return g

    @classmethod
    def bch15_5(cls, data_5bits):
        """Format information (15 bits) computed from 5 data bits with the BCH(15,5) code, masked."""
        g = 0x537
        val = data_5bits << 10
        for i in range(4, -1, -1):
            if (val >> (i + 10)) & 1:
                val ^= g << i
        return ((data_5bits << 10) | val) ^ 0x5412

    @classmethod
    def bch18_6(cls, v):
        """Version information (18 bits) computed from the version number with the BCH(18,6) code."""
        g = 0x1F25
        val = v << 12
        for i in range(5, -1, -1):
            if (val >> (i + 12)) & 1:
                val ^= g << i
        return (v << 12) | val

    @classmethod
    def is_mask_bit(cls, mask, r, c):
        """Tell whether the module at row ``r`` and column ``c`` is inverted by the mask pattern ``mask``."""
        if mask == 0:
            return (r + c) % 2 == 0
        if mask == 1:
            return r % 2 == 0
        if mask == 2:
            return c % 3 == 0
        if mask == 3:
            return (r + c) % 3 == 0
        if mask == 4:
            return ((r // 2) + (c // 3)) % 2 == 0
        if mask == 5:
            return ((r * c) % 2) + ((r * c) % 3) == 0
        if mask == 6:
            return (((r * c) % 2) + ((r * c) % 3)) % 2 == 0
        if mask == 7:
            return (((r + c) % 2) + ((r * c) % 3)) % 2 == 0
        return False

    @classmethod
    def encode_text(cls, text, ecc="M", mask=0):
        """
        Encode a text into a QR Code matrix.

        Args:
            text: Text to encode (UTF-8, byte mode).
            ecc: Error correction level, "L" or "M".
            mask: Mask pattern, from 0 to 7.

        Returns:
            A square matrix of booleans (True for a dark module). The smallest version from 1 to 10
            holding the text is used (version 10 when the text is too long).
        """
        cls._init_gf()
        data_bytes = text.encode("utf-8")
        data_len = len(data_bytes)

        version = None
        for v in range(1, 11):
            spec = cls.SPECS.get((v, ecc))
            if not spec:
                continue
            cap = (spec[3] * spec[4]) + (spec[5] * spec[6])
            if data_len + 3 <= cap:
                version = v
                break
        if not version:
            version = 10

        spec = cls.SPECS[(version, ecc)]
        _ver, _total_cw, ec_total, b1_cnt, b1_data, b2_cnt, b2_data, align_pos = spec
        total_data_bytes = (b1_cnt * b1_data) + (b2_cnt * b2_data)
        ec_per_block = ec_total // (b1_cnt + b2_cnt)

        bits = [0, 1, 0, 0]  # Byte mode
        count_bits = 8 if version < 10 else 16
        bits.extend((data_len >> i) & 1 for i in range(count_bits - 1, -1, -1))
        bits.extend((byte >> i) & 1 for byte in data_bytes for i in range(7, -1, -1))

        term_len = min(4, total_data_bytes * 8 - len(bits))
        bits.extend([0] * term_len)
        while len(bits) % 8 != 0:
            bits.append(0)

        pad_bytes = [236, 17]
        pad_idx = 0
        while len(bits) < total_data_bytes * 8:
            pb = pad_bytes[pad_idx % 2]
            bits.extend((pb >> i) & 1 for i in range(7, -1, -1))
            pad_idx += 1

        raw_bytes = []
        for i in range(0, len(bits), 8):
            b = 0
            for j in range(8):
                b = (b << 1) | bits[i + j]
            raw_bytes.append(b)

        gen = cls.rs_generator(ec_per_block)
        blocks, ec_blocks = [], []
        offset = 0
        for _ in range(b1_cnt):
            blk = raw_bytes[offset : offset + b1_data]
            offset += b1_data
            blocks.append(blk)
            ec_blocks.append(cls.poly_mod(blk + [0] * ec_per_block, gen))
        for _ in range(b2_cnt):
            blk = raw_bytes[offset : offset + b2_data]
            offset += b2_data
            blocks.append(blk)
            ec_blocks.append(cls.poly_mod(blk + [0] * ec_per_block, gen))

        final_stream = []
        max_dlen = max(len(b) for b in blocks)
        for i in range(max_dlen):
            final_stream.extend(b[i] for b in blocks if i < len(b))
        for i in range(ec_per_block):
            final_stream.extend(ec[i] for ec in ec_blocks)

        size = 21 + (version - 1) * 4
        matrix = [[None] * size for _ in range(size)]

        for r, c in [(0, 0), (0, size - 7), (size - 7, 0)]:
            for i in range(7):
                for j in range(7):
                    matrix[r + i][c + j] = i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4)
            for i in range(-1, 8):
                for j in range(-1, 8):
                    if 0 <= r + i < size and 0 <= c + j < size:
                        if matrix[r + i][c + j] is None:
                            matrix[r + i][c + j] = False

        for r in align_pos:
            for c in align_pos:
                if matrix[r][c] is not None:
                    continue
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        matrix[r + i][c + j] = abs(i) == 2 or abs(j) == 2 or (i == 0 and j == 0)

        for i in range(size):
            if matrix[6][i] is None:
                matrix[6][i] = i % 2 == 0
            if matrix[i][6] is None:
                matrix[i][6] = i % 2 == 0

        if version >= 7:
            v_val = cls.bch18_6(version)
            idx_v = 0
            for col in range(6):
                for row in range(3):
                    v_bit = bool((v_val >> idx_v) & 1)
                    idx_v += 1
                    matrix[size - 11 + row][col] = v_bit
                    matrix[col][size - 11 + row] = v_bit

        ecc_bits = 0 if ecc == "M" else 1
        f_val = cls.bch15_5((ecc_bits << 3) | mask)
        f_bits = [(f_val >> i) & 1 for i in range(14, -1, -1)]
        coords1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8), (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
        coords2 = [
            (size - 1, 8),
            (size - 2, 8),
            (size - 3, 8),
            (size - 4, 8),
            (size - 5, 8),
            (size - 6, 8),
            (size - 7, 8),
            (8, size - 8),
            (8, size - 7),
            (8, size - 6),
            (8, size - 5),
            (8, size - 4),
            (8, size - 3),
            (8, size - 2),
            (8, size - 1),
        ]
        for idx_c, (r, c) in enumerate(coords1):
            matrix[r][c] = bool(f_bits[idx_c])
        for idx_c, (r, c) in enumerate(coords2):
            matrix[r][c] = bool(f_bits[idx_c])
        matrix[size - 8][8] = True

        bit_idx = 0
        total_bits = len(final_stream) * 8
        col_idx = size - 1
        up = True
        while col_idx > 0:
            if col_idx == 6:
                col_idx -= 1
            for row in range(size - 1, -1, -1) if up else range(size):
                for c in (col_idx, col_idx - 1):
                    if matrix[row][c] is None:
                        bit_val = False
                        if bit_idx < total_bits:
                            byte_i = bit_idx // 8
                            bit_i = 7 - (bit_idx % 8)
                            bit_val = bool((final_stream[byte_i] >> bit_i) & 1)
                            bit_idx += 1
                        if cls.is_mask_bit(mask, row, c):
                            bit_val = not bit_val
                        matrix[row][c] = bit_val
            col_idx -= 2
            up = not up

        return matrix


def matrix_to_qpixmap(matrix: list[list[bool]], target_px: int = 260, border: int = 4):
    """
    Convert a QR Code matrix into a Qt ``QPixmap``.

    Args:
        matrix: Square matrix of booleans (True for a dark module).
        target_px: Approximate size of the image in pixels.
        border: Width of the quiet zone, in modules.

    Returns:
        The ``QPixmap``, or None when the matrix is empty or Qt is not available.
    """
    try:
        from ui.qt_compat import QColor, QImage, QPainter, QPixmap, Qt

        if not matrix:
            return None
        size = len(matrix)
        total_mod = size + 2 * border
        scale = max(2, target_px // total_mod)
        full_size = total_mod * scale

        img = QImage(full_size, full_size, QImage.Format_RGB32)
        img.fill(QColor(255, 255, 255))
        painter = QPainter(img)
        if hasattr(QPainter, "Antialiasing"):
            painter.setRenderHint(QPainter.Antialiasing, False)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0))

        for r in range(size):
            for c in range(size):
                if matrix[r][c]:
                    x = (c + border) * scale
                    y = (r + border) * scale
                    painter.drawRect(x, y, scale, scale)
        painter.end()
        return QPixmap.fromImage(img)
    except Exception:
        return None


def generate_sepa_qr(iban: str, beneficiary_name: str, amount: float, reference: str) -> dict:
    """
    Build the payload and the matrix of a SEPA credit transfer EPC-QR code.

    Args:
        iban: IBAN of the beneficiary (spaces are ignored).
        beneficiary_name: Name of the beneficiary (accents removed, 70 characters at most).
        amount: Amount in euros. A zero amount is replaced by EUR 0.01, the minimum accepted by the EPC standard.
        reference: Structured communication (``+++XXX/XXXX/XXXXX+++``) or free text.

    Returns:
        A dictionary with the keys ``iban``, ``name``, ``amount`` (float), ``amount_text`` (for example
        ``"EUR12.50"``), ``reference`` (cleaned), ``payload`` (EPC text) and ``matrix`` (QR Code modules).
    """
    clean_iban = str(iban or "").replace(" ", "").strip().upper()
    clean_name = strip_accents_qr(str(beneficiary_name or "ASBL").strip())[:70]
    amount_value = abs(float(amount or 0.0))
    amount_text = f"EUR{amount_value:.2f}" if amount_value > 0 else "EUR0.01"
    clean_reference = strip_accents_qr(str(reference or "").strip())
    clean_reference = re.sub(r"[^a-zA-Z0-9 /?:()\.,\+\-]", "", clean_reference)

    is_structured = bool(clean_reference.startswith(("+++", "***")) or re.match(r"^\d{3}/\d{4}/\d{5}$", clean_reference))
    structured_part = clean_reference[:35] if is_structured else ""
    free_text_part = "" if is_structured else clean_reference[:140]

    lines = ["BCD", "002", "1", "SCT", "", clean_name, clean_iban, amount_text, "", structured_part, free_text_part, ""]
    payload = "\n".join(lines)
    matrix = PureQRCode.encode_text(payload, ecc="M")

    return {
        "iban": clean_iban,
        "name": clean_name,
        "amount": amount_value,
        "amount_text": amount_text,
        "reference": clean_reference,
        "payload": payload,
        "matrix": matrix,
    }
