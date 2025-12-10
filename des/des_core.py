# des_core.py
import random
import string
import math
from collections import Counter

# -----------------------
# DES tables (unchanged)
# -----------------------
PC1 = [
    57, 49, 41, 33, 25, 17, 9,
    1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27,
    19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
    7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29,
    21, 13, 5, 28, 20, 12, 4
]

PC2 = [
    14, 17, 11, 24, 1, 5,
    3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8,
    16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32
]

SHIFTS = [
    1, 1, 2, 2, 2, 2, 2, 2,
    1, 2, 2, 2, 2, 2, 2, 1
]

IP = [
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7
]

FP = [
    40, 8, 48, 16, 56, 24, 64, 32,
    39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30,
    37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28,
    35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26,
    33, 1, 41, 9, 49, 17, 57, 25
]

E = [
    32, 1, 2, 3, 4, 5,
    4, 5, 6, 7, 8, 9,
    8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32, 1
]

S_BOX = [
    [
        [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
        [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
        [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
        [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]
    ],
    [
        [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
        [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
        [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]
    ],
    [
        [10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
        [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
        [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]
    ],
    [
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
        [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
        [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]
    ],
    [
        [2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
        [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
        [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
        [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]
    ],
    [
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
        [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
        [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1]
    ],
    [
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
        [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]
    ],
    [
        [13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
        [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
        [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 5, 3, 8],
        [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]
    ]
]

P = [
    16, 7, 20, 21,
    29, 12, 28, 17,
    1, 15, 23, 26,
    5, 18, 31, 10,
    2, 8, 24, 14,
    32, 27, 3, 9,
    19, 13, 30, 6,
    22, 11, 4, 25
]

# -----------------------
# Low-level helpers
# -----------------------
def permute(block, table):
    return [block[x - 1] for x in table]

def shift_left(bit_list, n):
    return bit_list[n:] + bit_list[:n]

def xor(a, b):
    return [i ^ j for i, j in zip(a, b)]

def text_to_bits(text):
    # text is python str; encode as latin-1 when it's meant to be raw bytes
    return [int(bit) for char in text.encode('latin-1') for bit in format(char, '08b')]

def bits_to_text(bits):
    chars = []
    for b in range(0, len(bits), 8):
        chars.append(int("".join(map(str, bits[b:b+8])), 2))
    try:
        return bytes(chars).decode('latin-1', errors='ignore')
    except Exception:
        return bytes(chars).decode(errors='ignore')

def generate_keys(key):
    key_bits = text_to_bits(key)
    key_bits = permute(key_bits, PC1)

    C = key_bits[:28]
    D = key_bits[28:]
    keys = []

    for shift in SHIFTS:
        C = shift_left(C, shift)
        D = shift_left(D, shift)
        keys.append(permute(C + D, PC2))

    return keys

def sbox_substitution(bits48):
    output = []
    for i in range(8):
        block = bits48[i * 6:(i + 1) * 6]
        row = (block[0] << 1) | block[5]
        col = int("".join(map(str, block[1:5])), 2)
        val = S_BOX[i][row][col]
        output.extend([int(b) for b in format(val, '04b')])
    return output

def des_block_encrypt(block64, round_keys):
    block64 = permute(block64, IP)
    L = block64[:32]
    R = block64[32:]
    for key in round_keys:
        R_expanded = permute(R, E)
        xor_out = xor(R_expanded, key)
        s_output = sbox_substitution(xor_out)
        f_output = permute(s_output, P)
        L, R = R, xor(L, f_output)
    return permute(R + L, FP)

def des_block_decrypt(block64, round_keys):
    return des_block_encrypt(block64, round_keys[::-1])

def pad(text):
    pad_len = 8 - (len(text) % 8)
    return text + chr(pad_len) * pad_len

def unpad(text):
    if not text:
        return text
    try:
        return text[:-ord(text[-1])]
    except Exception:
        return text

# -----------------------
# Key utilities & checks
# -----------------------
# make parity bit so that each byte has odd parity
def make_parity_byte(b):
    ones = bin(b & 0xFE).count("1")  # count in top 7 bits
    parity = 0 if ones % 2 == 1 else 1
    return ((b & 0xFE) | parity)

def generate_des_key(parity=True):
    """
    Return 8-byte key as bytes.
    If parity=True, set odd parity on each byte -> standard DES key (64-bit with parity).
    """
    if parity:
        raw = [(random.getrandbits(7) << 1) & 0xFE for _ in range(8)]
        key_bytes = bytes(make_parity_byte(b) for b in raw)
    else:
        key_bytes = bytes(random.getrandbits(8) for _ in range(8))
    return key_bytes

def key_to_hex(key_bytes):
    return ''.join(f"{b:02x}" for b in key_bytes)

def key_to_bin(key_bytes):
    return ' '.join(f"{b:08b}" for b in key_bytes)

def check_parity(key_bytes):
    flags = []
    for b in key_bytes:
        cnt = bin(b).count("1")
        flags.append(cnt % 2 == 1)
    return flags, all(flags)

def shannon_entropy(bytes_seq):
    if not bytes_seq:
        return 0.0
    freq = Counter(bytes_seq)
    l = len(bytes_seq)
    ent = -sum((c/l) * math.log2(c/l) for c in freq.values())
    return ent

def check_repeating_pattern(key_bytes):
    if len(set(key_bytes)) == 1:
        return "All bytes identical"
    b = bytes(key_bytes)
    for p in (1,2,4):
        if len(b) % p == 0:
            chunk = b[:p]
            if chunk * (len(b)//p) == b:
                return f"Repeating {p}-byte pattern: {chunk.hex()}"
    return None

# Known weak & semi-weak keys (hex) - common list
WEAK_KEYS = {
    "weak": [
        "0101010101010101",
        "FEFEFEFEFEFEFEFE",
        "E0E0E0E0F1F1F1F1",
        "1F1F1F1F0E0E0E0E"
    ],
    "semi_weak_pairs": [
        ("011F011F010E010E","1F011F010E010E01"),
        ("01E001E001F101F1","E001E001F101F101"),
        ("01FE01FE01FE01FE","FE01FE01FE01FE01"),
        ("1FE01FE00EF10EF1","E01FE01FF10EF10E"),
        ("1FFE1FFE0EFE0EFE","FE1FFE1FFE0EFE0E"),
        ("E0FEE0FEF1FEF1FE","FEE0FEE0FEF1FEF1")
    ]
}

def evaluate_key_strength(key_bytes):
    reports = []
    hexk = key_to_hex(key_bytes).lower()

    # parity
    flags, overall = check_parity(key_bytes)
    reports.append(
        ("parity", overall,
         "Parity hợp lệ (odd parity trên mỗi byte)" if overall else
         "Parity không đúng trên một số byte")
    )

    # repeating pattern
    rep = check_repeating_pattern(key_bytes)
    reports.append(
        ("pattern", rep is None,
         rep if rep else "Không phát hiện mẫu lặp đơn giản")
    )

    # entropy
    ent = shannon_entropy(list(key_bytes))
    reports.append(
        ("entropy", ent >= 3.5,
         f"{ent:.2f} bits/byte" if ent >= 3.5 else
         f"Entropy THẤP ({ent:.2f} bits/byte)")
    )

    # weak / semi-weak
    weak_list = [k.lower() for k in WEAK_KEYS["weak"]]
    if hexk in weak_list:
        reports.append(("weak", False, "Đây là KEY YẾU đã được biết"))
    else:
        found_semi = None
        for a, b in WEAK_KEYS["semi_weak_pairs"]:
            if hexk == a.lower() or hexk == b.lower():
                found_semi = (a, b)
                break

        if found_semi:
            reports.append(
                ("semi-weak", False,
                 f"Key thuộc cặp SEMI-WEAK: {found_semi}")
            )
        else:
            reports.append(("weak", True, "Không nằm trong danh sách weak/semi-weak đã biết"))

    return reports


def normalize_key_for_use(key_input):
    """
    Accepts:
      - 8-char string (latin-1) -> return as-is (str)
      - 16-hex string -> return equivalent latin-1 str (decoded bytes -> latin-1)
      - shorter/longer: pad/truncate to 8 bytes (if ascii input)
    Returns: (key_str_for_DES, key_bytes)
    """
    s = key_input.strip()
    # hex case
    if len(s) == 16 and all(c in "0123456789abcdefABCDEF" for c in s):
        kb = bytes.fromhex(s)
        try:
            return kb.decode('latin-1'), kb
        except Exception:
            return ''.join(chr(b) for b in kb), kb
    else:
        # treat as normal string; convert to bytes latin-1 (pad/truncate)
        b = s.encode('latin-1', errors='ignore')
        if len(b) < 8:
            b = b.ljust(8, b'\x00')
        elif len(b) > 8:
            b = b[:8]
        try:
            return b.decode('latin-1'), b
        except Exception:
            return ''.join(chr(bb) for bb in b), b

# -----------------------
# High-level encrypt/decrypt (block mode ECB)
# - Accepts key as 8-char string (latin-1) OR 16-hex string
# - Returns hex string for ciphertext (lowercase)
# -----------------------
def encrypt_DES(plain_text, key_input):
    # normalize key for use
    key_str, key_bytes = normalize_key_for_use(key_input)
    text = pad(plain_text)
    round_keys = generate_keys(key_str)

    result_bits = []
    for i in range(0, len(text), 8):
        block_bits = text_to_bits(text[i:i+8])
        enc_bits = des_block_encrypt(block_bits, round_keys)
        result_bits.extend(enc_bits)

    # convert bits -> bytes -> hex
    out_bytes = bytes(int("".join(map(str, result_bits[i:i+8])), 2)
                      for i in range(0, len(result_bits), 8))
    return out_bytes.hex()

def decrypt_DES(hex_data, key_input):
    key_str, key_bytes = normalize_key_for_use(key_input)
    # validate hex_data length
    hex_data = hex_data.strip()
    if any(c not in "0123456789abcdefABCDEF" for c in hex_data):
        raise ValueError("Ciphertext must be a hex string")
    if len(hex_data) % 16 != 0:
        # each 8-byte block -> 16 hex chars
        raise ValueError("Invalid ciphertext length (must be multiple of 16 hex chars for DES blocks)")
    # convert hex -> bits
    cipher_bytes = bytes.fromhex(hex_data)
    bits = [int(bit) for byte in cipher_bytes for bit in format(byte, "08b")]

    result_bits = []
    round_keys = generate_keys(key_str)

    for i in range(0, len(bits), 64):
        block = bits[i:i+64]
        dec = des_block_decrypt(block, round_keys)
        result_bits.extend(dec)

    text = bits_to_text(result_bits)
    return unpad(text)

# -----------------------
# Convenience wrappers for GUI / demo
# -----------------------
def generate_random_printable_key():
    allowed = string.ascii_letters + string.digits + string.punctuation
    return ''.join(random.choice(allowed) for _ in range(8))

def generate_keys_auto():
    key = generate_random_printable_key()
    return key, generate_keys(key)
