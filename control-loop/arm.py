"""1関節のアームを動かすための共通部分。"""
import math
import sys
from itertools import cycle
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 画面を開かずに PNG を書く
import matplotlib.pyplot as plt
import mujoco

HERE = Path(__file__).parent
MODEL = mujoco.MjModel.from_xml_path(str(HERE / "arm.xml"))
TARGET = 0.5  # 目標の角度（ラジアン）。0 が水平で、プラスが上
KP = 20.0
KD = 2.0

plt.rcParams["font.family"] = ["Hiragino Sans", "DejaVu Sans"]


def gravity_torque(angle):
    """重力を支えるのに要る力。質量 1 kg × 9.81 × 重心までの 0.2 m。"""
    return 1.0 * 9.81 * 0.2 * math.cos(angle)


def p_control(angle, speed):
    return KP * (TARGET - angle)


def pd_control(angle, speed):
    return KP * (TARGET - angle) - KD * speed


def pd_gravity_control(angle, speed):
    return pd_control(angle, speed) + gravity_torque(angle)


def simulate(controller, periods_ms=(1,), seconds=3.0, limit=None):
    """制御ループを回し、時刻と角度の列を返す。

    periods_ms は「次に指令を更新するまでの時間」の列で、くり返し使う。
    物理の計算は常に 1 ミリ秒刻みで、指令はその間そのまま保つ。
    """
    data = mujoco.MjData(MODEL)
    periods = cycle(periods_ms)
    next_update = 0
    times, angles = [], []
    for step in range(round(seconds * 1000)):
        if step == next_update:
            angle = data.qpos[0]  # 測る
            speed = data.qvel[0]
            torque = controller(angle, speed)  # 計算する
            if limit is not None:
                torque = max(-limit, min(limit, torque))
            data.ctrl[0] = torque  # 動かす
            next_update += next(periods)
        mujoco.mj_step(MODEL, data)  # 物理の世界が 1 ミリ秒進む
        times.append(data.time)
        angles.append(float(data.qpos[0]))
    return times, angles


def save(fig, name):
    """第1引数のフォルダ（なければ out/）に PNG を書く。"""
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out"
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / name, dpi=160, facecolor="white")
    print(f"saved: {name}")
