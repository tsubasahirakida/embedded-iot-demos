# can：CAN と DBC

第12章「CAN と DBC」のデモです。実機の CAN バスは使いません。python-can の仮想のインターフェースで、CAN のメッセージの形だけを扱います。調停（ID の小さいほうが勝つ仕組み）やビットの時間は再現しません。

## 必要なもの

Python 3.12 以降。デモリポジトリのルートで実行します。

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r can/requirements.txt
```

## 実行の順番

```
cd can
python encode.py
python virtual_bus.py
python mismatch.py
```

2つの端末で動かす場合は、先に受ける側を起動し、30秒以内に送る側を起動します。どちらの端末でも、ルートの `.venv` を有効にして `can` フォルダに移動してください。

端末 A：

```
python receiver.py
```

端末 B：

```
python sender.py
```

`python receiver.py vehicle_wrong.dbc` とすると、ずれた DBC で読みます。

## ファイルと見る所

| ファイル | 見る所 |
| --- | --- |
| `vehicle.dbc` | ID と、信号の開始ビット、長さ、倍率、オフセット |
| `encode.py` | 8バイトに詰めた結果と、JSON で書いた場合のバイト数 |
| `virtual_bus.py` | 1つのプロセスの中で、100ミリ秒ごとに送って受ける |
| `vehicle_wrong.dbc`、`mismatch.py` | DBC がずれても、エラーにならずにまちがった値が読める |
| `sender.py`、`receiver.py` | `udp_multicast` でプロセスをまたぐ。macOS 26.2（Apple M1）で確認 |
