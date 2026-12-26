# demo-app：センサー機器からダッシュボードまで

第16章「デモアプリ」のデモです。QEMU の上のファームウェア、PC のゲートウェイ（Python）、Mosquitto、ブラウザのダッシュボード（TypeScript）を1本につなぎます。実機は使いません。温度は、ファームウェアの中の表がセンサーの代わりです。

```
QEMU（mps2-an385） --UART（TCP 4321）-- gateway.py --MQTT（1883）-- Mosquitto --WebSocket（9001）-- ブラウザ（5173）
```

どれも `127.0.0.1` だけで待ち受けます。

## 必要なもの

- `brew install qemu arm-none-eabi-gcc mosquitto`
- Node.js（20.19 以上か 22.12 以上）
- Python 3.12 以降。デモリポジトリのルートで実行します

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r demo-app/requirements.txt
cd demo-app
make setup
```

## 実行

```
make start
```

ブラウザで http://127.0.0.1:5173 を開きます。終わったら必ず `make stop` を実行してください（4つのプロセスを止めます）。

| コマンド | 内容 |
| --- | --- |
| `make status` | 何が動いているか |
| `make logs` | ゲートウェイのログの末尾 |
| `make stop-gateway` / `make start-gateway` | ゲートウェイだけ止める・起動する |
| `make stop-qemu` / `make start-qemu` | 機器だけ止める・起動する |
| `make start BAD=1` | 壊れたフレームを混ぜるファームウェアで起動する（先に `make stop`） |
| `make size` | ファームウェアの大きさ |
| `make stack-usage` | 関数ごとのスタックの使用量 |
| `python check_offline.py` | 切れ方4通りで、`offline` になるまでの時間を測る（`make start` のあと） |
| `python gateway/test_device.py` | 機器が命令を反映し、壊れた命令は捨てることを確かめる（`make stop-gateway` のあと） |

LED の変化は `build/qemu.log`、ゲートウェイのログは `build/gateway.log` に出ます。

## フォルダ

| 場所 | 中身 |
| --- | --- |
| `firmware/` | 機器。`frame.h` がフレームの約束 |
| `gateway/` | 翻訳役。`frames.py` が `frame.h` と同じ約束 |
| `dashboard/` | Vite と TypeScript の1画面 |
| `mosquitto.conf` | 1883（MQTT）と 9001（WebSocket） |

図のスクリーンショットは `figures/demo-app/screenshot.py` で撮りました。
