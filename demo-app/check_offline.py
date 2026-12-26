"""REQ-5：切れ方を4通り試し、status が offline になるまでの時間を測る。

make start のあとに実行する。終わると、元の動いている状態に戻す。
"""
import os
import signal
import subprocess
import sys
import time

import paho.mqtt.client as mqtt

STATUS = "devices/dev-001/status"
events: list[tuple[float, str]] = []


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(STATUS, qos=1)


def on_message(client, userdata, message):
    events.append((time.monotonic(), message.payload.decode()))


def wait_for(value: str, since: float, timeout: float = 20) -> float:
    while time.monotonic() - since < timeout:
        for at, payload in events:
            if at >= since and payload == value:
                return at - since
        time.sleep(0.05)
    sys.exit(f"{value} が {timeout:.0f} 秒以内に来ない")


def pid(name: str) -> int:
    with open(f"build/{name}.pid") as file:
        return int(file.read())


watcher = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
watcher.on_connect = on_connect
watcher.on_message = on_message
started = time.monotonic()
watcher.connect("127.0.0.1", 1883)
watcher.loop_start()
wait_for("online", started)  # retain なので、動いていればすぐ届く

CASES = [
    ("機器（QEMU）を終了", "qemu", signal.SIGKILL),
    ("機器（QEMU）を凍らせる", "qemu", signal.SIGSTOP),
    ("ゲートウェイを強制終了", "gateway", signal.SIGKILL),
    ("ゲートウェイを凍らせる", "gateway", signal.SIGSTOP),
]

for label, name, how in CASES:
    time.sleep(3)
    cut = time.monotonic()
    os.kill(pid(name), how)
    print(f"{wait_for('offline', cut):4.1f} 秒  {label}", flush=True)

    back = time.monotonic()
    if how == signal.SIGSTOP:
        os.kill(pid(name), signal.SIGCONT)
    else:
        os.remove(f"build/{name}.pid")
        subprocess.run(["make", "--no-print-directory", f"start-{name}"], check=True, stdout=subprocess.DEVNULL)
    wait_for("online", back)

watcher.loop_stop()
