# zephyr（第8章）

Zephyr v4.5.1 の hello_world と、スレッドを2つ動かすアプリを、QEMU で動かします。Zephyr SDK は使わず、Homebrew の `arm-none-eabi-gcc` でビルドします。実機では確かめていません。

## 必要な道具

- `qemu`、`arm-none-eabi-gcc`、`cmake`、`ninja`、`dtc`（`brew install qemu arm-none-eabi-gcc cmake ninja dtc python@3.13`）
- Python 3.12 以降（公式の推奨は 3.12。ここでは 3.13 で確認した）
- 約 2 GB の空き

## 置き場所の注意

**パスに空白が含まれる場所では動きません。** `~/embedded-iot-demos` のように、空白のないパスに clone してください。`/tmp` の下も避けてください。

`make` は、パスに空白があると最初にメッセージを出して止まります。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make setup` | 初回だけ。venv、west、Zephyr 本体、CMSIS のモジュールを取得する。Python を選ぶときは `make setup PYTHON=python3.13` |
| `make run-hello` | hello_world。ビルドの最後の FLASH と RAM の使用量 |
| `make run-hello-mps2` | 同じソースを `mps2/an385` 向けにビルドする |
| `make uart-address` | 最終のデバイスツリーで、ボードごとの UART の番地を見る |
| `make run-hello-single` | `CONFIG_MULTITHREADING=n` で小さくなる |
| `make hello-assert` | `CONFIG_ASSERT=y` で大きくなる |
| `make run-threads` | 優先度の違うスレッドを2つ動かす |

QEMU は自分で終了しないので、`make run-*` は3秒後に止めます。

取得した Zephyr（`workspace/`、`.venv/`）はコミットしません。
