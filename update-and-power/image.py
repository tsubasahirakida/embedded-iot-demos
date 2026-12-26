"""署名つきのファームウェアのイメージ。

中身は  目印4バイト | 版4バイト | 長さ4バイト | 署名64バイト | 本体
"""

import struct

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

MAGIC = b"FWIM"
HEADER = struct.Struct("<4sII64s")


def build(key: Ed25519PrivateKey, version: int, size: int = 3000) -> bytes:
    payload = bytes([version]) * size
    signed = struct.pack("<II", version, size) + payload
    return HEADER.pack(MAGIC, version, size, key.sign(signed)) + payload


def verify(public: Ed25519PublicKey, data: bytes) -> int | None:
    """正しいイメージなら版を返す。壊れていれば None"""
    magic, version, size, signature = HEADER.unpack_from(data)
    if magic != MAGIC or size > len(data) - HEADER.size:
        return None
    payload = data[HEADER.size : HEADER.size + size]
    try:
        public.verify(signature, struct.pack("<II", version, size) + payload)
    except InvalidSignature:
        return None
    return version
