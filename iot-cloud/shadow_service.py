"""AWS IoT のデバイスシャドウの動きをまねた、自作の小さなサービス。

本物との違い：状態はメモリに持つだけで、再起動すると消える。入れ子の JSON、
名前付きシャドウ、サイズの上限、get/rejected などのエラーは扱わない。
"""
import json

import paho.mqtt.client as mqtt

# 機器ごとの状態。{"desired": {...}, "reported": {...}, "version": 0}
shadows: dict[str, dict] = {}


def delta_of(shadow: dict) -> dict:
    """desired のうち、reported と違うものだけを返す。"""
    return {
        key: value
        for key, value in shadow["desired"].items()
        if shadow["reported"].get(key) != value
    }


def publish(client, device_id: str, suffix: str, body: dict) -> None:
    client.publish(f"devices/{device_id}/shadow/{suffix}", json.dumps(body), qos=1)


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe("devices/+/shadow/update", qos=1)
    client.subscribe("devices/+/shadow/get", qos=1)
    print("shadow service ready", flush=True)


def on_message(client, userdata, msg):
    _, device_id, _, action = msg.topic.split("/")
    shadow = shadows.setdefault(device_id, {"desired": {}, "reported": {}, "version": 0})

    if action == "get":
        state = {"desired": shadow["desired"], "reported": shadow["reported"]}
        if delta_of(shadow):
            state["delta"] = delta_of(shadow)
        publish(client, device_id, "get/accepted", {"state": state, "version": shadow["version"]})
        return

    request = json.loads(msg.payload)["state"]
    for section in ("desired", "reported"):
        for key, value in request.get(section, {}).items():
            if value is None:  # null を書くと、その項目が消える
                shadow[section].pop(key, None)
            else:
                shadow[section][key] = value
    shadow["version"] += 1  # 書き換えるたびに1増える

    publish(client, device_id, "update/accepted", {"state": request, "version": shadow["version"]})
    if delta_of(shadow):
        publish(client, device_id, "update/delta", {"state": delta_of(shadow), "version": shadow["version"]})
    print(f"{device_id} v{shadow['version']} desired={shadow['desired']} reported={shadow['reported']}", flush=True)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="shadow-service")
client.on_connect = on_connect
client.on_message = on_message
client.connect("127.0.0.1", 1883)
client.loop_forever()
