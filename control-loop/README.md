# control-loop：制御ループ（第18章）

1関節のアームを MuJoCo で動かします。画面は開かず、結果は数値と PNG で出します。
実機では確かめていません。シミュレーションの時間は実時間ではありません。

## 必要なもの

Python 3.12 以降（macOS 26.2、Apple M1、Python 3.13、MuJoCo 4.2.0 で確認）。

リポジトリのルートで実行します。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r control-loop/requirements.txt
cd control-loop
```

## 実行の順番

| コマンド | 見る所 |
| --- | --- |
| `python free_fall.py` | 力を与えないと腕が落ちて揺れる |
| `python p_pd.py` | P は行きすぎて揺れ、PD は揺れずに目標の手前で止まり、重力の分を足すと目標に届く |
| `python period.py` | 周期を粗くすると行きすぎ、60 ミリ秒で発散する |

`make run` は3つをまとめて実行します。PNG は `out/` に出ます。
