"""方策を「ときどきしか考えない」ようにする。"""
from functools import partial

from env import make_env, summarize
from policies import hand_policy

env = make_env()
long_policy = partial(hand_policy, length=30)  # 3秒分の行動を返す

print("-- quiet world")
summarize(env, "every step", lambda s: hand_policy)
summarize(env, "every 10, plan", lambda s: hand_policy, think_every=10)
summarize(env, "every 10, hold", lambda s: hand_policy, think_every=10, hold=True)
summarize(env, "every 30, plan", lambda s: long_policy, think_every=30)
summarize(env, "every 30, hold", lambda s: long_policy, think_every=30, hold=True)

print("-- block is nudged every 3 seconds (not in the last 6 seconds)")
summarize(env, "every step", lambda s: hand_policy, nudge_every=30)
summarize(env, "every 10, plan", lambda s: hand_policy, think_every=10, nudge_every=30)
summarize(env, "every 30, plan", lambda s: long_policy, think_every=30, nudge_every=30)
