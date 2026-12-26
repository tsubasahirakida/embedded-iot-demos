# iot-cloud：シャドウと機器ごとの証明書

第15章「デバイスとクラウド」のデモです。AWS には接続しません。シャドウは AWS IoT のデバイスシャドウの動きをまねた自作で、本物ではありません。

## 必要なもの

- `brew install mosquitto`、`openssl`（macOS 標準のものでも可）
- Python 3.12 以降。デモリポジトリのルートで実行します

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r iot-cloud/requirements.txt
cd iot-cloud
```

## 実行の順番：シャドウ

```
make start
python device.py --once
python app.py set 30.0
python app.py get
python device.py --once
python app.py get
```

古い通知を捨てる様子は、1つ目の端末で `python device.py`、2つ目の端末で `python app.py stale` を実行します。終わったら `Ctrl-C` と `make stop`。

## 実行の順番：証明書

```
make certs
make start-tls
make tls-test
make revoke
make stop
make start-tls
make revoke-test
make stop
```

もう一度失効を試すときは、`make certs` からやり直します。`certs/` には秘密鍵が入るので、コミットしません（ルートの `.gitignore` に指定済み）。

## ファイルと見る所

| ファイル | 見る所 |
| --- | --- |
| `shadow_service.py` | `desired` と `reported` の差（`delta`）と `version` |
| `device.py` | 切れていた間の指示を受けること、古い `version` を捨てること |
| `gen_certs.sh` | CA と、機器ごとの証明書の作り方 |
| `mosquitto-tls.conf`、`acl.conf` | 証明書の CN をユーザー名にして、自分のトピックに絞る |
