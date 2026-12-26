# mqtt：切れることを前提にした通信

第14章「MQTT」のデモです。Mosquitto（Homebrew のもの）を `127.0.0.1:1883` だけで起動し、retain、Will、QoS を確かめます。無線の回線や実機は使いません。

## 必要なもの

- `brew install mosquitto`
- Python 3.12 以降。デモリポジトリのルートで実行します

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r mqtt/requirements.txt
cd mqtt
```

## 実行の順番

```
make start
python packet_size.py
make pubsub
make retain
make qos
python will_demo.py
make stop
```

`python will_demo.py` は40秒ほどかかります。終わったら必ず `make stop` でブローカーを止めてください。

## ファイルと見る所

| ファイル | 見る所 |
| --- | --- |
| `mosquitto.conf` | `127.0.0.1` だけで待ち受ける |
| `packet_size.py` | 同じ測定値を MQTT と HTTP で送ったときのバイト数 |
| `Makefile` の `retain` | retain を付けた `status` だけが、あとから届く |
| `Makefile` の `qos` | 受ける側が止まっている間の QoS 1 の1通だけが届く |
| `device.py`、`will_demo.py` | 強制終了はすぐ、凍結は keep-alive の約1.5倍で `offline` |
