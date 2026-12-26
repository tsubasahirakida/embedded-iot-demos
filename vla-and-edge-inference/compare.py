"""でたらめな方策と、手で書いた方策を比べる。"""
import numpy as np

from env import make_env, summarize
from policies import hand_policy, random_policy

env = make_env()
summarize(env, "random", lambda seed: random_policy(np.random.default_rng(seed)))
summarize(env, "hand-written", lambda seed: hand_policy)
