"""方策の外側に、人が書いた上限を置く。"""
import numpy as np

from env import make_env
from policies import random_policy

MAX_REACH = 30.0  # 行き先は、丸の今の位置からこの距離まで


def limit(action, agent):
    """方策が何を返しても、行き先を丸の近くに制限する。"""
    if not np.isfinite(action).all():
        return agent  # NaN や無限大なら、今の位置にとどまる
    offset = action - agent
    distance = np.linalg.norm(offset)
    if distance > MAX_REACH:
        offset *= MAX_REACH / distance
    return np.clip(agent + offset, 15, 497)


def max_speed(use_limit):
    env = make_env()
    obs, _ = env.reset(seed=0)
    policy = random_policy(np.random.default_rng(0))
    fastest = 0.0
    for _ in range(300):
        action = policy(obs)[0]
        if use_limit:
            action = limit(action, obs[:2])
        obs, _, terminated, _, info = env.step(action)
        fastest = max(fastest, float(np.linalg.norm(info["vel_agent"])))
        if terminated:
            break
    return fastest


print(f"without limit: max speed {max_speed(False):6.1f}")
print(f"with limit:    max speed {max_speed(True):6.1f}")
