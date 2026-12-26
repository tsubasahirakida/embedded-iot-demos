"""P 制御、PD 制御、重力の分を足した PD 制御を比べる。周期は 1 ミリ秒。"""
from arm import TARGET, p_control, pd_control, pd_gravity_control, plt, save, simulate

CASES = [
    ("P", "P 制御", p_control, "-"),
    ("PD", "PD 制御", pd_control, "--"),
    ("PD+g", "PD 制御＋重力の分", pd_gravity_control, "-."),
]

fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
ax.axhline(TARGET, color="black", linewidth=1, linestyle=":", label="目標 0.5")

for short, label, controller, style in CASES:
    times, angles = simulate(controller)
    ax.plot(times, angles, style, linewidth=2, label=label)
    at = "  ".join(f"{t}s={angles[t * 1000 - 1]:+.3f}" for t in (1, 2, 3))
    print(f"{short:5} max={max(angles):+.3f}  {at}")

_, long_p = simulate(p_control, seconds=20.0)  # P 制御だけ、長く回す
print(f"P     20s={long_p[-1]:+.3f}")

ax.set_xlabel("時間（秒）")
ax.set_ylabel("角度（ラジアン）")
ax.set_title("同じ目標に向かう3つの制御（周期 1 ミリ秒）")
ax.grid(alpha=0.3)
ax.legend(loc="lower right")
save(fig, "control-loop-p-pd.png")
