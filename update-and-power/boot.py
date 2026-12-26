"""ブートローダの判断の模擬。実物のブートローダではない。"""

import struct
import zlib
from dataclasses import dataclass, replace

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

import image
from flash import SECTOR, Flash

SLOT_SIZE = 4 * SECTOR


# ---- 1面方式：今のファームウェアの上に書く ----

def single_update(flash: Flash, new: bytes) -> None:
    flash.erase(0, SLOT_SIZE)
    flash.write(0, new)


def single_boot(flash: Flash, public: Ed25519PublicKey) -> int | None:
    return image.verify(public, flash.read(0, SLOT_SIZE))


# ---- 2面方式：使っていない面に書き、印を切り替える ----

NONE = 0xFF
RECORD = struct.Struct("<IBBB")  # 通し番号、確定の面、試す面、試したか
META_SIZE = 2 * SECTOR           # 印の置き場所（2か所）
SLOTS = (META_SIZE, META_SIZE + SLOT_SIZE)
TOTAL = META_SIZE + 2 * SLOT_SIZE


@dataclass(frozen=True)
class Meta:
    seq: int
    confirmed: int
    trial: int = NONE
    tried: int = 0


def read_meta(flash: Flash, copies: int) -> Meta | None:
    """壊れていない印のうち、通し番号が大きいものを返す"""
    found = []
    for i in range(copies):
        raw = flash.read(i * SECTOR, RECORD.size + 4)
        body, crc = raw[: RECORD.size], raw[RECORD.size :]
        if zlib.crc32(body).to_bytes(4, "little") == crc:
            found.append(Meta(*RECORD.unpack(body)))
    return max(found, key=lambda m: m.seq, default=None)


def write_meta(flash: Flash, meta: Meta, copies: int) -> None:
    """通し番号を1つ進めて、古いほうの場所に書く"""
    meta = replace(meta, seq=meta.seq + 1)
    at = (meta.seq % copies) * SECTOR
    body = RECORD.pack(meta.seq, meta.confirmed, meta.trial, meta.tried)
    flash.erase(at, SECTOR)
    flash.write(at, body + zlib.crc32(body).to_bytes(4, "little"))


def install(flash: Flash, factory: bytes, copies: int = 2) -> None:
    """工場での最初の書き込み"""
    flash.write(SLOTS[0], factory)
    write_meta(flash, Meta(seq=0, confirmed=0), copies)


def update(flash: Flash, new: bytes, copies: int = 2) -> None:
    """動いているファームウェアがする仕事"""
    meta = read_meta(flash, copies)
    spare = 1 - meta.confirmed
    flash.erase(SLOTS[spare], SLOT_SIZE)
    flash.write(SLOTS[spare], new)
    write_meta(flash, replace(meta, trial=spare, tried=0), copies)


def boot(flash: Flash, public: Ed25519PublicKey, copies: int = 2) -> int | None:
    """ブートローダの判断。起動した版を返す。None は起動できない"""
    meta = read_meta(flash, copies)
    if meta is None:
        return None

    def version_of(slot: int) -> int | None:
        return image.verify(public, flash.read(SLOTS[slot], SLOT_SIZE))

    if meta.trial != NONE:
        version = version_of(meta.trial)
        if version is not None and not meta.tried:
            # 「1回試した」と先に記録してから起動する
            write_meta(flash, replace(meta, tried=1), copies)
            return version
        # 署名が合わないか、確定されずに再起動した：古い面に戻す
        write_meta(flash, replace(meta, trial=NONE, tried=0), copies)
    return version_of(meta.confirmed)


def confirm(flash: Flash, copies: int = 2) -> None:
    """新しいファームウェアが、正常に動いたあとで呼ぶ"""
    meta = read_meta(flash, copies)
    if meta.trial != NONE and meta.tried:
        write_meta(flash, Meta(meta.seq, confirmed=meta.trial), copies)
