# rtos（第7章）

FreeRTOS の POSIX ポートで、優先度の違うタスクの切り替わりと優先度逆転を見ます。Mac の上で、ふつうのプログラムとして動きます。

POSIX ポートは、タスクを Mac のスレッドで模擬したもので、実時間性はありません。実機では確かめていません。

## 必要な道具

C コンパイラ（`cc`。Xcode Command Line Tools）と `git`。QEMU は使いません。

FreeRTOS のカーネル（V11.3.3）は、最初の `make` で `FreeRTOS-Kernel/` に取得します。

## 実行の順番と見る所

| コマンド | 見る所 |
| --- | --- |
| `make` | カーネルを取得してビルドする |
| `make run-preempt` | 優先度の高い `sensor` が、`report` の計算の途中に走る |
| `make run-semaphore` | バイナリセマフォ。`high` が `middle` の仕事の分まで待つ |
| `make run-mutex` | mutex。`low` の優先度が 3 に上がり、`high` はすぐ鍵を取れる |

時間の数字は実行のたびに少し変わります。ティック（FreeRTOS の時間の単位）は、POSIX ポートでは実際の1ミリ秒より長くなります。

POSIX ポートでは、各タスクは Mac のスレッドのスタックで動きます。`xTaskCreate` に渡したスタックの大きさは、実機のようには効きません。
