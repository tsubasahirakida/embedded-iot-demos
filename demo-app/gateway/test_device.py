"""機器が命令を反映し、壊れた命令は捨てることを確かめる（REQ-3、REQ-4 の下り）。

QEMU の UART の相手は1つだけなので、ゲートウェイを止めてから実行する。
LED は「命令が効かなければ違う状態になる」温度のときに確かめる。
"""
import socket
import sys

from frames import FrameReader, encode_command

sock = socket.create_connection(("127.0.0.1", 4321), timeout=5)
reader = FrameReader()
queue = []


def next_frame():
    while not queue:
        queue.extend(reader.feed(sock.recv(256)))
    return queue.pop(0)


def wait_for(condition):
    previous = next_frame()
    while True:
        frame = next_frame()
        if condition(previous, frame):
            return frame
        previous = frame


def show(label: str, frame) -> None:
    print(f"{label:22} temp={frame.temp_c} led={frame.led}")


sock.sendall(encode_command(28.0))

# 1. 28.0℃ を超えて上がっている所（LED 点灯）で 40.0 を送る。効けば消える
high = wait_for(lambda prev, now: now.temp_c > 28.0 and now.temp_c > prev.temp_c and now.led)
show("threshold 28.0", high)
sock.sendall(encode_command(40.0))
off = next_frame()
show("after 40.0", off)

# 2. 28.0℃ より低くなってから、化けた命令（10.0）を送る。捨てれば消えたまま
low = wait_for(lambda prev, now: now.temp_c < 28.0)
show("threshold 40.0", low)
broken = bytearray(encode_command(10.0))
broken[2] ^= 0x01  # 値の1ビットが化けた
sock.sendall(bytes(broken))
print(f"send broken  : {bytes(broken).hex(' ')}")
ignored = next_frame()
show("after broken command", ignored)

# 3. 雑音と途中で切れた命令のあとに、正しい命令（10.0）を送る。効けば点く
good = encode_command(10.0)
noise = bytes([0x00, 0x5A, 0x01])
sock.sendall(noise + good)
print(f"send noise+ok: {noise.hex(' ')} | {good.hex(' ')}")
applied = next_frame()
show("after good command", applied)

sock.sendall(encode_command(28.0))  # 初期値に戻す
sock.close()
ok = (
    off.temp_c > 28.0 and not off.led
    and ignored.temp_c < 28.0 and not ignored.led
    and applied.temp_c < 28.0 and applied.led
)
print("OK" if ok else "NG")
sys.exit(0 if ok else 1)
