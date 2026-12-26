# update-and-power

第11章「アップデートと電力」のコード。ブートローダの判断を PC 上の Python で模擬したもので、実物のブートローダではない。実機では確かめていない。

## 準備（リポジトリのルートで）

Python 3.12 以降が必要です。`python3 --version` で確かめてください。ここで作る仮想環境は、ほかの章でも使います。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r update-and-power/requirements.txt
```

Python 3.13 で確認した。

## 実行（このフォルダで）

| コマンド | 見る所 |
| --- | --- |
| `make cut` | 操作の途中で電源を切ったとき、起動できない場合の数 |
| `make rollback` | 確定されない版が戻る。改ざんや別の鍵のイメージは起動しない |
| `make battery` | 起きる間隔と寝ている間の電流で、持ちの日数がどう変わるか |

Makefile は `../.venv/bin/python` を使う。別の Python なら `make cut PYTHON=python3`。

## ファイル

- `flash.py`：ファイルで模擬したフラッシュメモリと電源断
- `image.py`：署名つきのイメージ（Ed25519）
- `boot.py`：1面方式と2面方式の判断
