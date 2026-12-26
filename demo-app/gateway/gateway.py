"""ゲートウェイ：機器のバイト列と、MQTT の JSON を翻訳する。"""
import json
import logging
import signal
import socket
import threading
import time

import paho.mqtt.client as mqtt

from frames import FrameReader, encode_command

DEVICE = ("127.0.0.1", 4321)  # QEMU の UART（実機ならシリアルや無線）
BROKER = ("127.0.0.1", 1883)
BASE = "devices/dev-001"
SILENCE_LIMIT = 5.0  # この秒数フレームが来なければ offline とみなす

log = logging.getLogger("gateway")


class Gateway:
    def __init__(self) -> None:
        self.status = "offline"
        self.device: socket.socket | None = None
        self.lock = threading.Lock()
        self.stopping = threading.Event()

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="gateway-dev-001")
        # ゲートウェイごと落ちたときは、ブローカーが代わりに offline を出す
        self.client.will_set(f"{BASE}/status", "offline", qos=1, retain=True)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_command

    def publish_status(self) -> None:
        self.client.publish(f"{BASE}/status", self.status, qos=1, retain=True)

    def set_status(self, status: str, reason: str) -> None:
        if status != self.status:
            self.status = status
            log.info("status -> %s（%s）", status, reason)
            self.publish_status()

    def on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        client.subscribe(f"{BASE}/cmd", qos=1)
        self.publish_status()  # つなぎ直すたびに、今の状態を出し直す

    def on_command(self, client, userdata, message) -> None:
        """下り：JSON を確かめてから、5バイトの命令にする。"""
        try:
            value = json.loads(message.payload)["threshold_c"]
            if type(value) not in (int, float) or not -40 <= value <= 125:
                raise ValueError("範囲外")
        except (ValueError, KeyError, TypeError) as error:
            log.warning("cmd を捨てる: %r (%s)", message.payload, error)
            return

        frame = encode_command(value)
        with self.lock:
            if self.device is None:
                log.warning("cmd を捨てる: 機器とつながっていない")
                return
            self.device.sendall(frame)
        log.info("down %s <- %s", frame.hex(" "), message.payload.decode())

    def read_device(self, sock: socket.socket) -> None:
        """上り：フレームを JSON にして publish する。接続が切れるまで戻らない。"""
        reader = FrameReader()
        dropped = 0
        last_frame = time.monotonic()
        sock.settimeout(1.0)
        while not self.stopping.is_set():
            try:
                data = sock.recv(256)
                if not data:
                    return  # 相手が接続を閉じた
            except TimeoutError:
                data = b""

            frames = reader.feed(data)
            if reader.dropped != dropped:
                log.warning("壊れた分を捨てた: %d バイト", reader.dropped - dropped)
                dropped = reader.dropped

            for frame in frames:
                last_frame = time.monotonic()
                self.set_status("online", "フレームが届いた")
                body = json.dumps({"seq": frame.seq, "temp_c": frame.temp_c, "led": frame.led})
                self.client.publish(f"{BASE}/telemetry", body, qos=0)
                log.info("up   %s -> %s", frame.raw.hex(" "), body)

            if time.monotonic() - last_frame > SILENCE_LIMIT:
                self.set_status("offline", f"{SILENCE_LIMIT:.0f}秒間フレームがない")

    def run(self) -> None:
        self.client.connect(*BROKER, keepalive=5)
        self.client.loop_start()
        waiting = False
        while not self.stopping.is_set():
            try:
                sock = socket.create_connection(DEVICE, timeout=1)
            except OSError:
                if not waiting:
                    log.info("機器を待っている")
                    waiting = True
                time.sleep(1)
                continue

            waiting = False
            log.info("機器に接続した")
            with sock:
                with self.lock:
                    self.device = sock
                try:
                    self.read_device(sock)
                except OSError as error:
                    log.warning("機器との通信に失敗: %s", error)
                finally:
                    with self.lock:
                        self.device = None
            if not self.stopping.is_set():
                self.set_status("offline", "機器との接続が切れた")
                time.sleep(1)

        # 自分で終わるときは Will が出ないので、自分で offline を出す
        self.set_status("offline", "ゲートウェイを終了する")
        time.sleep(0.2)
        self.client.disconnect()
        self.client.loop_stop()


def main() -> None:
    logging.basicConfig(format="%(asctime)s %(message)s", datefmt="%H:%M:%S", level=logging.INFO)
    gateway = Gateway()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *args: gateway.stopping.set())
    gateway.run()


if __name__ == "__main__":
    main()
