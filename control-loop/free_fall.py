"""力を与えないと、腕は重力で落ちて振り子のように揺れる。"""
from arm import simulate

times, angles = simulate(lambda angle, speed: 0.0, seconds=1.0)

for i in range(99, 1000, 100):
    print(f"t={times[i]:.1f}s  angle={angles[i]:+.3f} rad")
