"""ダッシュボードのスクリーンショットを、画面なしの Chrome で撮る。

demo-app で make start したあとに実行する。
使い方: python screenshot.py 出力.png Chromeの作業用フォルダ
必要なもの: Google Chrome、Python の websockets
"""
import asyncio
import base64
import json
import subprocess
import sys
import time
import urllib.request

from websockets.asyncio.client import connect

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9333


async def main(output: str) -> None:
    for _ in range(50):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list") as response:
                page = next(t for t in json.load(response) if t["type"] == "page")
            break
        except (OSError, StopIteration):
            time.sleep(0.2)

    async with connect(page["webSocketDebuggerUrl"], max_size=None) as ws:
        number = 0

        async def call(method: str, **params):
            nonlocal number
            number += 1
            await ws.send(json.dumps({"id": number, "method": method, "params": params}))
            while True:
                reply = json.loads(await ws.recv())
                if reply.get("id") == number:
                    return reply["result"]

        async def run(script: str):
            return (await call("Runtime.evaluate", expression=script, returnByValue=True))["result"].get("value")

        metrics = {"width": 760, "deviceScaleFactor": 2, "mobile": False}
        await call("Emulation.setDeviceMetricsOverride", height=700, **metrics)
        await call("Page.navigate", url="http://127.0.0.1:5173/")
        await asyncio.sleep(3)
        await run("document.querySelector('#threshold').value = '29.0';"
                  "document.querySelector('#threshold-form').requestSubmit()")
        await asyncio.sleep(34)  # 測定値がグラフにたまるのを待つ
        height = await run("Math.ceil(document.querySelector('main').getBoundingClientRect().height)")
        await call("Emulation.setDeviceMetricsOverride", height=height, **metrics)
        shot = await call("Page.captureScreenshot", format="png")
        with open(output, "wb") as file:
            file.write(base64.b64decode(shot["data"]))


chrome = subprocess.Popen(
    [CHROME, "--headless=new", f"--remote-debugging-port={PORT}", "--remote-debugging-address=127.0.0.1",
     f"--user-data-dir={sys.argv[2]}", "--no-first-run", "--hide-scrollbars", "about:blank"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
try:
    asyncio.run(main(sys.argv[1]))
finally:
    chrome.terminate()
    chrome.wait(10)
