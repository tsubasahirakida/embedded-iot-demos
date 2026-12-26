# first-firmware（第3章）

起動して UART に1行出して終了する、OS なしのファームウェアです。QEMU の `mps2-an385`（Arm Cortex-M3）で動かします。実機では確かめていません。

## 必要な道具

`qemu`、`arm-none-eabi-gcc`（`brew install qemu arm-none-eabi-gcc`）。
QEMU 11.2.0、arm-none-eabi-gcc 16.2.0 で確認しました。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make` | `build/fw.elf` ができる |
| `make run` | `boot board=7` と出て終了する |
| `make run-nocopy` | `.data` のコピーを省くと `boot board=0` になる |
| `make size` | text / data / bss の大きさ |
| `make vectors` | ベクタテーブルの中身（スタックの初期値と `Reset_Handler` の番地） |
| `make symbols` | 関数は 0x00000000 台、変数は 0x20000000 台に置かれる |

止まらないときは `Ctrl-A` のあと `X` で QEMU を終了します。
