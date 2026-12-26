"""方策：観測を受け取り、この先の行動の列を返す関数。

学習したモデルを使う場合は、この関数の中身がモデルになる。
観測は [丸の x, y, ブロックの x, y, ブロックの角度]、
行動は丸の行き先 [x, y]（座標はどちらも 0〜512）。
"""
import math

import numpy as np

CHUNK = 10  # 1回に返す行動の数（1ステップは 0.1 秒）
SPEED = 12.0  # 1ステップで行き先を進める距離
LEAD = 2  # 丸は遅れて付いてくるので、この数だけ先の行き先を返す
T_CENTER = np.array([0.0, 45.0])  # ブロックの原点から見た重心


def rotate(vector, angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([c * vector[0] - s * vector[1], s * vector[0] + c * vector[1]])


# 目標は、位置 (256, 256)、角度 45 度で固定されている
GOAL_CENTER = np.array([256.0, 256.0]) + rotate(T_CENTER, math.pi / 4)


def random_policy(rng):
    """観測を見ずに、でたらめな行き先を返す方策を作る。"""

    def policy(obs):
        return rng.uniform(0, 512, size=(CHUNK, 2))

    return policy


def hand_policy(obs, length=CHUNK):
    """人が手で書いた方策。ブロックの裏に回り、目標の位置へ押す。角度は見ない。"""
    agent = obs[:2]
    block = obs[2:4] + rotate(T_CENTER, obs[4])  # ブロックの重心
    to_goal = GOAL_CENTER - block
    distance = np.linalg.norm(to_goal)

    actions = []
    for _ in range(length + LEAD):
        if distance < 8:  # 十分近ければ動かない
            actions.append(agent)
            continue
        push = to_goal / distance  # 押したい向き
        side = np.array([-push[1], push[0]])
        offset = agent - block
        behind = -(offset @ push)  # 正なら、丸はブロックより後ろ側にいる
        lateral = offset @ side

        if behind > 0 and abs(lateral) < 25:  # ほぼ真後ろにいるので押す
            target = agent + push * SPEED
            distance = max(distance - SPEED, 0)  # ブロックも同じだけ進むと見込む
            block = block + push * SPEED
            to_goal = push * distance
        else:
            goal_point = block - push * 110  # 後ろ側の点へ向かう
            if behind < 20:  # まっすぐ行くとぶつかるので、横へ回る
                goal_point = block + side * math.copysign(120, lateral) - push * 20
            step = goal_point - agent
            norm = max(np.linalg.norm(step), 1e-9)
            target = agent + step * min(1.0, SPEED * 2 / norm)
        agent = np.clip(target, 15, 497)  # 壁の内側
        actions.append(agent)
    return np.array(actions[LEAD:])
