"""確定されない版は戻る。署名が合わない版は起動しない。"""

from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import boot
import image
from flash import Flash

KEY = Ed25519PrivateKey.generate()
PUBLIC = KEY.public_key()
FILE = Path(__file__).parent / "build" / "flash.bin"


def fresh() -> Flash:
    FILE.parent.mkdir(exist_ok=True)
    flash = Flash(FILE, boot.TOTAL)
    boot.install(flash, image.build(KEY, 1))
    return flash


print("--- 起動直後に固まる版を配った ---")
flash = fresh()
boot.update(flash, image.build(KEY, 2))
print("再起動  : v", boot.boot(flash, PUBLIC), sep="")
print("（固まって confirm を呼べないまま、再起動がかかる）")
print("再起動  : v", boot.boot(flash, PUBLIC), sep="")

print("--- 正常な版 ---")
flash = fresh()
boot.update(flash, image.build(KEY, 2))
print("再起動  : v", boot.boot(flash, PUBLIC), sep="")
boot.confirm(flash)
print("再起動  : v", boot.boot(flash, PUBLIC), sep="")

print("--- 1バイト書き換えたイメージ ---")
tampered = bytearray(image.build(KEY, 2))
tampered[1000] ^= 0x01
flash = fresh()
boot.update(flash, bytes(tampered))
print("再起動  : v", boot.boot(flash, PUBLIC), sep="")

print("--- 別の鍵で署名したイメージ ---")
flash = fresh()
boot.update(flash, image.build(Ed25519PrivateKey.generate(), 2))
print("再起動  : v", boot.boot(flash, PUBLIC), sep="")
