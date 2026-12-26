"""更新の手順の、すべての操作の途中で電源を切ってみる。"""

from collections import Counter
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import boot
import image
from flash import Flash, PowerCut

KEY = Ed25519PrivateKey.generate()
PUBLIC = KEY.public_key()
V1 = image.build(KEY, 1)
V2 = image.build(KEY, 2)
FILE = Path(__file__).parent / "build" / "flash.bin"


def single(cut_at: int | None) -> tuple[int | None, int]:
    flash = Flash(FILE, boot.SLOT_SIZE)
    flash.write(0, V1)
    flash.ops, flash.cut_at = 0, cut_at
    try:
        boot.single_update(flash, V2)
    except PowerCut:
        pass
    ops, flash.cut_at = flash.ops, None  # 電源を入れ直す
    return boot.single_boot(flash, PUBLIC), ops


def two_slots(cut_at: int | None, copies: int) -> tuple[int | None, int]:
    flash = Flash(FILE, boot.TOTAL)
    boot.install(flash, V1, copies)
    flash.ops, flash.cut_at = 0, cut_at
    try:
        boot.update(flash, V2, copies)   # 書いて、印を付ける
        boot.boot(flash, PUBLIC, copies)  # 再起動
        boot.confirm(flash, copies)       # 新しい版が確定する
    except PowerCut:
        pass
    ops, flash.cut_at = flash.ops, None
    return boot.boot(flash, PUBLIC, copies), ops


def sweep(title: str, run) -> None:
    _, total = run(None)  # 電源が切れない場合の操作の回数
    results = Counter(run(n)[0] for n in range(total))
    print(f"{title}: 電源を切る位置 {total} 通り")
    print(f"  v1 で起動      : {results[1]}")
    print(f"  v2 で起動      : {results[2]}")
    print(f"  起動できない   : {results[None]}")


FILE.parent.mkdir(exist_ok=True)
sweep("1面に上書き", single)
sweep("2面（印は1か所）", lambda n: two_slots(n, copies=1))
sweep("2面（印は2か所）", lambda n: two_slots(n, copies=2))
