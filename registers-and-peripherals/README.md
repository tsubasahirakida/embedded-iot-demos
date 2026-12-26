# registers-and-peripherals（第4章）

UART と LED のレジスタを番地で直接操作します。QEMU の `mps2-an385` で動かします。実機では確かめていません。

## 必要な道具

`qemu`、`arm-none-eabi-gcc`。QEMU 11.2.0、arm-none-eabi-gcc 16.2.0 で確認しました。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make run` | UART で `hello, uart` を送る |
| `make run-notxen` | 送信を有効にし忘れると何も出ない（QEMU の警告が出る。3秒で止める） |
| `make run-bits` | `\|=`、`&= ~`、`=` で CTRL レジスタがどう変わるか |
| `make run-echo` | `type>` のあとに文字を打って Enter。大文字で返る |
| `make run-led` | LED の点灯と消灯が QEMU の記録に出る |

`make run-echo` はキーボードから打ってください。`printf ... | make run-echo` のようにパイプで渡すと、入力が読まれず止まることを確認しています。
止まらないときは `Ctrl-A` のあと `X` で QEMU を終了します。
