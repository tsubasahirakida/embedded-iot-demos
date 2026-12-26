"""機器の役。つないでいる間は online、不意に切れたら offline になる。"""
import argparse
import json
import time

import paho.mqtt.client as mqtt

STATUS = "devices/dev-001/status"
TELEMETRY = "devices/dev-001/telemetry"

parser = argparse.ArgumentParser()
parser.add_argument("--keepalive", type=int, default=10, help="秒")
args = parser.parse_args()


def on_connect(client, userdata, flags, reason_code, properties):
    # つながるたびに online を出す（再接続のあとにも必要）
    client.publish(STATUS, "online", qos=1, retain=True)
    print("connected", flush=True)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="dev-001")
# Will は、つなぐ前にブローカーへ預ける
client.will_set(STATUS, "offline", qos=1, retain=True)
client.on_connect = on_connect
client.connect("127.0.0.1", 1883, keepalive=args.keepalive)
client.loop_start()

seq = 0
while True:
    payload = json.dumps({"seq": seq, "temp_c": 24.5, "led": False})
    client.publish(TELEMETRY, payload)
    seq += 1
    time.sleep(1)
