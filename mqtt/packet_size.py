"""同じ測定値を MQTT と HTTP で送り、実際に線に出るバイト数を比べる。

受ける側は、バイト列を数えるだけの小さなサーバ（本物のブローカーではない）。
"""
import http.client
import socket
import threading

import paho.mqtt.client as mqtt

TOPIC = "devices/dev-001/telemetry"
PAYLOAD = b'{"seq": 12, "temp_c": 24.5, "led": false}'


def capture(reply_to_first: bytes, stop_marker: bytes):
    """127.0.0.1 の空いたポートで待ち、届いたバイト列を順に記録する。"""
    server = socket.create_server(("127.0.0.1", 0))
    chunks: list[bytes] = []
    done = threading.Event()

    def serve():
        conn, _ = server.accept()
        with conn:
            data = b""
            replied = False
            while stop_marker not in data:
                received = conn.recv(4096)
                if not received:
                    break
                chunks.append(received)
                data += received
                if not replied:
                    conn.sendall(reply_to_first)
                    replied = True
        done.set()

    threading.Thread(target=serve, daemon=True).start()
    return server.getsockname()[1], chunks, done


# MQTT：CONNECT に CONNACK（20 02 00 00）を返し、続く PUBLISH を受ける
port, chunks, done = capture(b"\x20\x02\x00\x00", PAYLOAD)
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="dev-001")
client.on_connect = lambda *args: client.publish(TOPIC, PAYLOAD, qos=0)
client.connect("127.0.0.1", port)
client.loop_start()
done.wait(5)
client.loop_stop()

sent = b"".join(chunks)
connect_size = 2 + sent[1]  # 固定ヘッダ2バイト＋残りの長さ（127以下の場合）
publish = sent[connect_size:]
print(f"payload        : {len(PAYLOAD):3} bytes")
print(f"MQTT PUBLISH   : {len(publish):3} bytes")
print(f"  先頭4バイト  : {publish[:4].hex(' ')}")
print(f"MQTT CONNECT   : {len(sent) - len(publish):3} bytes（接続のとき1回だけ）")

# HTTP：同じ中身を POST する（ヘッダは Host、Accept-Encoding、Content-Length、Content-Type の4つ）
port, chunks, done = capture(b"HTTP/1.1 204 No Content\r\n\r\n", PAYLOAD)
conn = http.client.HTTPConnection("127.0.0.1", port)
conn.request("POST", f"/{TOPIC}", body=PAYLOAD, headers={"Content-Type": "application/json"})
conn.getresponse().read()
done.wait(5)
conn.close()
print(f"HTTP POST      : {len(b''.join(chunks)):3} bytes")
