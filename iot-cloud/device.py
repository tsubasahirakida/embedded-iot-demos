"""機器の役。しきい値を持ち、シャドウの delta を受けて反映する。

python device.py          Ctrl-C まで動き続ける
python device.py --once   3秒だけつないで終わる
"""
import argparse
import json
import time

import paho.mqtt.client as mqtt

BASE = "devices/dev-001/shadow"

parser = argparse.ArgumentParser()
parser.add_argument("--once", action="store_true")
args = parser.parse_args()

threshold_c = 28.0  # 機器が今使っている値（電源を入れた直後は初期値）
last_version = 0    # 受け取った中で、いちばん新しい version


def report(client) -> None:
    body = {"state": {"reported": {"threshold_c": threshold_c}}}
    client.publish(f"{BASE}/update", json.dumps(body), qos=1)
    print(f"report : threshold_c={threshold_c}", flush=True)


def apply(client, delta: dict, version: int) -> None:
    global threshold_c, last_version
    if version < last_version:  # 順番が入れ替わって届いた古い通知
        print(f"ignore : version={version} (今は {last_version})", flush=True)
        return
    last_version = version
    if "threshold_c" in delta:
        threshold_c = delta["threshold_c"]
        print(f"apply  : threshold_c={threshold_c} (version {version})", flush=True)
        report(client)


def on_connect(client, userdata, flags, reason_code, properties):
    # 先に subscribe してから、今の状態を問い合わせる
    client.subscribe(f"{BASE}/update/delta", qos=1)
    client.subscribe(f"{BASE}/get/accepted", qos=1)
    client.publish(f"{BASE}/get", "", qos=1)
    print(f"start  : threshold_c={threshold_c}", flush=True)


def on_message(client, userdata, msg):
    global last_version
    body = json.loads(msg.payload)
    if msg.topic.endswith("get/accepted"):
        delta = body["state"].get("delta")
        if delta:  # 切れていた間に頼まれたことがある
            apply(client, delta, body["version"])
        else:
            last_version = body["version"]
            report(client)
    else:
        apply(client, body["state"], body["version"])


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="dev-001")
client.on_connect = on_connect
client.on_message = on_message
client.connect("127.0.0.1", 1883)

if args.once:
    client.loop_start()
    time.sleep(3)
    client.disconnect()
    client.loop_stop()
else:
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        client.disconnect()
