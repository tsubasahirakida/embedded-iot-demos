"""観測と行動の形を確かめる。"""
import numpy as np

from env import make_env

env = make_env()
obs, _ = env.reset(seed=0)
np.set_printoptions(suppress=True)
print("observation:", np.round(obs, 1))
print("action space:", env.action_space)
print("max steps:", env.spec.max_episode_steps)
obs, reward, terminated, truncated, info = env.step(np.array([256, 256]))
print("after 1 step:", np.round(obs, 1), "reward:", round(float(reward), 3))
