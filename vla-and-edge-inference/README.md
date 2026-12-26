# vla-and-edge-inference：モデルが入る場所（第20章）

2次元の課題 gym-pusht（丸で T 字のブロックを押して目標に重ねる）で、
「観測を受け取り、行動を返す関数」（方策）を差し替えて比べます。
学習済みモデルは動かしていません。モデルの学習もしません。実機は使いません。

## 必要なもの

Python 3.12 以降（macOS 26.2、Apple M1、Python 3.13、gym-pusht 0.1.8 で確認）。

リポジトリのルートで実行します。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r vla-and-edge-inference/requirements.txt
cd vla-and-edge-inference
```

## 実行の順番

| コマンド | 見る所 |
| --- | --- |
| `python look.py` | 観測と行動の形 |
| `python compare.py` | でたらめな方策と、手書きの方策の報酬 |
| `python slow.py` | 考える回数を減らす。行動をまとめて返す場合と、同じ行動を出し続ける場合 |
| `python safety.py` | 方策の外側に置いた上限で、丸の速さの最大が下がる |
| `python figure.py` | 開始と終了の画面を `out/` に PNG で保存 |

`make run` は5つをまとめて実行します。

## 警告について

macOS では `objc[...]: Class SDL... is implemented in both ...` という警告が多数出ます。
opencv-python と pygame が、それぞれ同じ名前のライブラリ（SDL2）を持っているためです。
この章の実行は、警告が出たまま最後まで動きます。
