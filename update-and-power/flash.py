"""フラッシュメモリをファイルで模擬する。電源断を起こせる。"""

from pathlib import Path

SECTOR = 1024  # 消去の単位
CHUNK = 256    # 1回に書く大きさ


class PowerCut(Exception):
    """操作の途中で電源が切れた"""


class Flash:
    def __init__(self, path: Path, size: int):
        self.path = path
        self.path.write_bytes(b"\xff" * size)
        self.ops = 0                      # 消去と書き込みの回数
        self.cut_at: int | None = None    # この番号の操作の途中で切る

    def read(self, offset: int, size: int) -> bytes:
        with self.path.open("rb") as f:
            f.seek(offset)
            return f.read(size)

    def _put(self, offset: int, data: bytes) -> None:
        cut = self.ops == self.cut_at
        self.ops += 1
        if cut:
            data = data[: len(data) // 2]  # 半分だけ終わった所で切れる
        with self.path.open("r+b") as f:
            f.seek(offset)
            f.write(data)
        if cut:
            raise PowerCut

    def erase(self, offset: int, size: int) -> None:
        """消去すると全ビットが1（0xFF）になる"""
        for at in range(offset, offset + size, SECTOR):
            self._put(at, b"\xff" * SECTOR)

    def write(self, offset: int, data: bytes) -> None:
        for i in range(0, len(data), CHUNK):
            self._put(offset + i, data[i : i + CHUNK])
