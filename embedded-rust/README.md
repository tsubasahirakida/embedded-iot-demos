# embedded-rust

第9章「同じファームウェアを Rust で書く」のコード。QEMU の `lm3s6965evb`（Cortex-M3）で動かす。実機では確かめていない。

## 必要なもの

- QEMU（`qemu-system-arm`）と `arm-none-eabi-gcc`（大きさと逆アセンブルを見るため）
- rustup で入れた Rust と、ターゲット `thumbv7m-none-eabi`（`rustup target add thumbv7m-none-eabi`）

Makefile は `~/.cargo/bin/cargo` を使う。別の場所なら `make run CARGO=cargo` のように指定する。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make run` | `boot board=7` が出て終了する |
| `make run-ticks` | SysTick の割り込みで数える |
| `make static-mut` | コンパイルエラー E0133 になる（それが正しい） |
| `make run-static-mut-unsafe` | `boot` のあと止まる（3秒後に自動で終了） |
| `make dis-static-mut-unsafe` | 自分自身に飛ぶ命令がある |
| `make run-counter` / `make run-counter-one` | 後者は `load + store` で更新が消える |
| `make run-bounds` | 範囲外アクセスでパニックする |
| `make run-overflow-debug` / `make run-overflow-release` | デバッグはパニック、リリースは回り込む |
| `make run-wrong-address` | 番地をまちがえても、エラーなしで何も出ない |
| `make size` | 大きさ |
