# debugging-and-watchdog（第10章）

QEMU の `mps2-an385` にデバッガをつなぎ、ウォッチドッグでのリセットを確かめます。実機では確かめていません。

## 必要な道具

`qemu`、`arm-none-eabi-gcc`、`lldb`（macOS の開発者ツール）。QEMU 11.2.0、arm-none-eabi-gcc 16.2.0、lldb-2100.0.16.4 で確認しました。

## デバッガ

1つ目のターミナルで `make debug-server`、2つ目で `make debug`。`make debug-script` は、`session.lldb` の操作を一度に流します。TCP の 1234 番ポートを使います（`PORT=` で変える場合は `session.lldb` も直してください）。

## ウォッチドッグ

| コマンド | 見る所 |
| --- | --- |
| `make wdog` | 固まったあとリセットされ、`boot #2` に理由が出る |
| `make wdog-tick` | キックを割り込みに入れると、リセットされない（6秒で止める） |
