"""機器の切れ方を2通り試し、status が offline になるまでの時間を測る。

kill：プロセスを強制終了する（OS が TCP の接続を閉じる）
stop：プロセスを凍らせる（接続は残ったまま、何も送られない。ケーブルを抜いた状態に近い）
"""
import signal
import subprocess
import sys
import time

import paho.mqtt.client as mqtt

STATUS = "devices/dev-001/status"
events: list[tuple[float, str]] = []


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(STATUS, qos=1)


def on_message(client, userdata, msg):
    events.append((time.monotonic(), msg.payload.decode()))


def wait_for(payload: str, since: float, timeout: float) -> float | None:
    while time.monotonic() - since < timeout:
        for at, value in events:
            if at >= since and value == payload:
                return at - since
        time.sleep(0.05)
    return None


watcher = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
watcher.on_connect = on_connect
watcher.on_message = on_message
watcher.connect("127.0.0.1", 1883)
watcher.loop_start()
time.sleep(0.5)

for how, keepalive in [("kill", 10), ("stop", 10), ("stop", 5)]:
    start = time.monotonic()
    device = subprocess.Popen(
        [sys.executable, "device.py", "--keepalive", str(keepalive)],
        stdout=subprocess.DEVNULL,
    )
    try:
        if wait_for("online", start, 5) is None:
            sys.exit("online にならない。make start でブローカーを起動したか確かめる")
        time.sleep(2)

        cut = time.monotonic()
        device.send_signal(signal.SIGKILL if how == "kill" else signal.SIGSTOP)
        elapsed = wait_for("offline", cut, keepalive * 3)
        result = "来ない" if elapsed is None else f"{elapsed:5.1f} 秒後"
        print(f"{how:4}  keepalive={keepalive:2}  offline: {result}", flush=True)
    finally:
        device.kill()
        device.wait()
    time.sleep(1)

watcher.loop_stop()
