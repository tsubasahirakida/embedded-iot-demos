"""アプリ（Web のバックエンドや管理画面）の役。

python app.py set 30.0   しきい値を 30.0 にしてほしい、と desired に書く
python app.py get        シャドウの全体を表示する
python app.py stale      順番が遅れた古い通知の代わりに、version=1 の delta を流す
"""
import json
import sys
import time

import paho.mqtt.client as mqtt

BASE = "devices/dev-001/shadow"


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(f"{BASE}/+/accepted", qos=1)
    client.subscribe(f"{BASE}/update/delta", qos=1)


def on_message(client, userdata, msg):
    print(f"{msg.topic.removeprefix(BASE + '/'):15} {msg.payload.decode()}", flush=True)


command = sys.argv[1]
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect if command != "stale" else None
client.on_message = on_message
client.connect("127.0.0.1", 1883)
client.loop_start()
time.sleep(0.5)

if command == "set":
    body = {"state": {"desired": {"threshold_c": float(sys.argv[2])}}}
    client.publish(f"{BASE}/update", json.dumps(body), qos=1)
elif command == "get":
    client.publish(f"{BASE}/get", "", qos=1)
elif command == "stale":
    body = {"state": {"threshold_c": 10.0}, "version": 1}
    client.publish(f"{BASE}/update/delta", json.dumps(body), qos=1).wait_for_publish()
    print("published a stale delta (version 1)")
else:
    sys.exit(__doc__)

time.sleep(1)
client.disconnect()
client.loop_stop()
