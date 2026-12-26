# memory（第6章）

KB 単位のメモリで何が起きるかを確かめます。QEMU の `mps2-an385`（RAM は 16 KB に絞っています）で動かします。実機では確かめていません。

## 必要な道具

`qemu`、`arm-none-eabi-gcc`。QEMU 11.2.0、arm-none-eabi-gcc 16.2.0 で確認しました。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make size` | 1 KB の配列を足すと bss が増える。初期値を付けると data に移る |
| `make symbols` | どの変数と関数が何バイトか |
| `make overflow` | スタックがあふれて別の変数が黙って書き換わる |
| `make overflow-log` | RAM の外への書き込みを QEMU が捨てている |
| `make overflow-nosp` | HardFault のハンドラがスタックを戻さないと、QEMU がロックアップで異常終了する（意図した動作） |
| `make stack-usage` | 関数1回分のスタックの大きさ |
| `make wrap` | 整数の回り込みと、時間切れの比較の正しい書き方 |
| `make endian` | バイトの並び順 |
| `make pool` | 固定サイズのプール |
