"""gym-pusht を作り、方策を回すための共通部分。"""
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import gymnasium as gym
import gym_pusht  # noqa: F401  環境を登録する
import numpy as np


def make_env():
    return gym.make("gym_pusht/PushT-v0", obs_type="state", render_mode="rgb_array")


def nudge(env, rng):
    """ブロックを縦横それぞれ最大 60 ずらす（誰かがぶつかった想定）。"""
    block = env.unwrapped.block
    x, y = block.position
    dx, dy = rng.uniform(-60, 60, size=2)
    # 壁の近く（100〜412 の外側）へは、それ以上押し出さない
    block.position = (
        float(np.clip(x + dx, min(x, 100), max(x, 412))),
        float(np.clip(y + dy, min(y, 100), max(y, 412))),
    )
    return env.unwrapped.get_obs()


NUDGE_UNTIL = 240  # このステップより後（最後の6秒）はずらさない


def run_episode(env, policy, seed, think_every=1, hold=False, nudge_every=0):
    """1エピソード（最大 300 ステップ = 30 秒）を回す。

    think_every ステップに1回だけ policy を呼ぶ。間のステップでは、
    hold=False なら受け取った行動の列を順に使い、
    hold=True なら列の先頭の行動を出し続ける。
    """
    rng = np.random.default_rng(seed)
    obs, _ = env.reset(seed=seed)
    rewards, calls, actions = [], 0, None
    step, done = 0, False
    while not done:
        if nudge_every and step < NUDGE_UNTIL and step % nudge_every == nudge_every // 2:
            obs = nudge(env, rng)
        if step % think_every == 0:
            actions = policy(obs)  # 観測を渡し、行動をもらう
            calls += 1
        index = 0 if hold else step % think_every
        obs, reward, terminated, truncated, info = env.step(actions[index])  # 物理が 0.1 秒進む
        rewards.append(float(reward))
        step += 1
        done = terminated or truncated
    return {
        "max": max(rewards),
        "final": rewards[-1],
        "success": bool(info["is_success"]),
        "calls": calls,
    }


def summarize(env, label, make_policy, seeds=100, **options):
    """初期配置を seeds 通り変えて回し、平均を1行で表示する。"""
    results = [run_episode(env, make_policy(seed), seed, **options) for seed in range(seeds)]
    final = np.array([r["final"] for r in results])
    calls = np.mean([r["calls"] for r in results])
    print(
        f"{label:24} calls={calls:5.1f}  final={final.mean():.3f}"
        f"  over0.5={(final > 0.5).sum():3}  success={sum(r['success'] for r in results):3}"
    )
