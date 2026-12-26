"""同じ係数のまま、制御の周期だけを変える。"""
import random

from arm import TARGET, pd_gravity_control, plt, save, simulate


def summary(label, angles):
    tail = angles[-1000:]  # 最後の 1 秒
    print(f"{label:22} max={max(angles):+9.3f}  last 1s: {min(tail):+9.3f} .. {max(tail):+9.3f}")


print("-- fixed period")
results = {}
for period in (1, 20, 35, 55, 60):
    results[period] = simulate(pd_gravity_control, (period,))
    summary(f"{period} ms", results[period][1])

print("-- jitter: each period is 5, 20, 35 or 80 ms (average 35 ms)")
runs = []
for seed in range(10):  # 並び順を10通り試す。同じ番号なら同じ並びになる
    periods = random.Random(seed).choices((5, 20, 35, 80), k=200)
    runs.append(simulate(pd_gravity_control, periods))
    summary(f"jitter seed={seed}", runs[-1][1])
jitter = runs[0]

print("-- torque limit 5 Nm")
summary("60 ms, limit 5 Nm", simulate(pd_gravity_control, (60,), limit=5.0)[1])

fig, (top, middle, bottom) = plt.subplots(3, 1, figsize=(10, 10), layout="constrained")

for period, style in ((1, "-"), (35, "--"), (55, "-.")):
    times, angles = results[period]
    top.plot(times, angles, style, linewidth=2, label=f"周期 {period} ミリ秒")
top.set_title("周期を粗くする（1、35、55 ミリ秒）")

middle.plot(*results[35], "--", linewidth=2, label="35 ミリ秒の固定")
middle.plot(*jitter, "-", linewidth=2, label="5、20、35、80 ミリ秒が混ざる（seed=0）")
middle.set_title("周期がばらつくと、行きすぎることがある")

bottom.plot(*results[60], "-", color="tab:red", linewidth=1.5, label="周期 60 ミリ秒")
bottom.set_title("周期 60 ミリ秒では発散する（縦軸の桁が違う）")

for ax in (top, middle, bottom):
    ax.axhline(TARGET, color="black", linewidth=1, linestyle=":", label="目標 0.5")
    ax.set_xlabel("時間（秒）")
    ax.set_ylabel("角度（ラジアン）")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right" if ax is not bottom else "upper left")

save(fig, "control-loop-period.png")
