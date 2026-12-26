# interrupts-and-volatile（第5章）

SysTick の割り込みで、`volatile` と共有変数の更新を確かめます。QEMU の `mps2-an385` で動かします。実機では確かめていません。

## 必要な道具

`qemu`、`arm-none-eabi-gcc`。QEMU 11.2.0、arm-none-eabi-gcc 16.2.0 で確認しました。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make run` | 1ミリ秒の割り込みで数え、100 ごとに1行出す |
| `make run-novolatile` | `volatile` を外すと `boot` のあと止まる（3秒で止める） |
| `make run-novolatile-O0` | 最適化なしでは `volatile` なしでも動く |
| `make dis` / `make dis-novolatile` | 待ちループが変数を読み直しているか |
| `make run-counter` | 共有カウンタ。QEMU の既定では更新が消えない |
| `make run-counter-one` | 1命令ごとに区切ると更新が消える |
| `make run-protect-one` | 割り込みを禁止して増やすと消えない |
| `make dis-counter` | `counter++` が読む・足す・書くの3命令になっている |

消える回数や割り込みの回数は、実行のたびに変わります。
