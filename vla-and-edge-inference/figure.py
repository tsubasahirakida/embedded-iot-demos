"""開始の画面と、2つの方策の終了の画面を1枚の PNG にする。"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from env import make_env
from policies import hand_policy, random_policy

SEED = 4
plt.rcParams["font.family"] = ["Hiragino Sans", "DejaVu Sans"]


def play(policy):
    env = make_env()
    obs, _ = env.reset(seed=SEED)
    start = env.render()
    done, reward = False, 0.0
    while not done:
        obs, reward, terminated, truncated, _ = env.step(policy(obs)[0])
        done = terminated or truncated
    return start, env.render(), float(reward)


start, random_end, random_reward = play(random_policy(np.random.default_rng(SEED)))
_, hand_end, hand_reward = play(hand_policy)

fig, axes = plt.subplots(1, 3, figsize=(11, 4.2), layout="constrained")
panels = [
    (start, "開始"),
    (random_end, f"でたらめ（30秒後、報酬 {random_reward:.2f}）"),
    (hand_end, f"手書き（30秒後、報酬 {hand_reward:.2f}）"),
]
for ax, (image, title) in zip(axes, panels):
    ax.imshow(image)
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out"
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / "vla-and-edge-inference-pusht.png", dpi=150, facecolor="white")
print(f"seed={SEED}  random={random_reward:.3f}  hand={hand_reward:.3f}")
