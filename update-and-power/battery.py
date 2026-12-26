"""電池の持ちの計算。実測ではなく、式に値を入れるだけ。"""

SLEEP_MA = 0.010   # ESP32 の Deep-sleep 10 µA（データシート v5.3 の表4-2）
ACTIVE_MA = 80.0   # 仮の数字：起きて測って送る間の電流
ACTIVE_S = 2.0     # 仮の数字：1回起きている時間
BATTERY_MAH = 2000 # 仮の数字：電池の容量


def days(interval_s: float, sleep_ma: float) -> tuple[float, float]:
    """(平均の電流 mA, 持ちの日数)。interval_s は起きる間隔"""
    active = ACTIVE_MA * ACTIVE_S
    sleep = sleep_ma * (interval_s - ACTIVE_S)
    average = (active + sleep) / interval_s
    return average, BATTERY_MAH / average / 24


print("起きる間隔 | 平均の電流 | 持ち（寝ている間 10 µA） | 持ち（寝ている間 1 mA）")
for label, interval in [("10秒", 10), ("1分", 60), ("10分", 600), ("1時間", 3600)]:
    average, good = days(interval, SLEEP_MA)
    _, bad = days(interval, 1.0)  # 仮の数字：基板のほかの部品が電気を使う場合
    print(f"{label:>6} | {average:8.3f} mA | {good:8.1f} 日 | {bad:8.1f} 日")

print(f"寝ずに動き続ける: {BATTERY_MAH / ACTIVE_MA / 24:.1f} 日")
