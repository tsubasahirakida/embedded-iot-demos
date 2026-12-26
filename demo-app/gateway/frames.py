"""機器との間のフレームを、読み書きする。firmware/frame.h と同じ約束。"""
import struct
from dataclasses import dataclass

FRAME_START = 0xA5
FRAME_TELEMETRY = 0x01
TELEMETRY_SIZE = 8
COMMAND_START = 0x5A
COMMAND_THRESHOLD = 0x01


def xor_sum(data: bytes) -> int:
    total = 0
    for byte in data:
        total ^= byte
    return total


@dataclass
class Telemetry:
    raw: bytes
    seq: int
    temp_c: float
    led: bool


class FrameReader:
    """TCP から来る切れ目のないバイト列を、8バイトのフレームに区切る。"""

    def __init__(self) -> None:
        self.buffer = bytearray()
        self.dropped = 0  # 捨てたバイト数

    def feed(self, data: bytes) -> list[Telemetry]:
        self.buffer += data
        frames = []
        while len(self.buffer) >= TELEMETRY_SIZE:
            raw = bytes(self.buffer[:TELEMETRY_SIZE])
            start, kind, seq, temp, flags, _, checksum = struct.unpack("<BBBhBBB", raw)
            if start != FRAME_START or kind != FRAME_TELEMETRY or xor_sum(raw[:-1]) != checksum:
                del self.buffer[0]  # REQ-4：1バイトだけ捨てて、次の目印を探す
                self.dropped += 1
                continue
            del self.buffer[:TELEMETRY_SIZE]
            frames.append(Telemetry(raw, seq, temp / 10, bool(flags & 1)))
        return frames


def encode_command(threshold_c: float) -> bytes:
    body = struct.pack("<BBh", COMMAND_START, COMMAND_THRESHOLD, round(threshold_c * 10))
    return body + bytes([xor_sum(body)])
