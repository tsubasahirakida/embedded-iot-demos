# embedded-iot-demos

Zenn の本「組み込み・IoT・フィジカルAI を「実機なしの Mac」で学ぶ（組み込み編）」のデモです。
実機（マイコンボード）は使いません。Mac（Apple Silicon）の上で、エミュレータとシミュレータで動かします。

## 必要なもの

```
brew install qemu arm-none-eabi-gcc mosquitto
```

章によっては、追加で Python（venv）や rustup が必要です。各章のフォルダの `README.md` に書いています。

## フォルダ

章ごとに、章の slug と同じ名前のフォルダがあります。実行の順番と見る所は、各フォルダの `README.md` にあります。
