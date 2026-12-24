"""7・8 章の指令：10 mm を 0.2 m/s、5 m/s² で動かす台形の速さ。smooth(T) は、時間 T の移動平均でなめらかにする"""
import numpy as np
from servo import R
V, AC, D = .2, 5., .01; T1, T2 = V / AC, D / V


def pos(t):
    t = np.clip(t, 0, T1 + T2); a = np.minimum(t, T1); b = np.maximum(t - T2, 0)
    return AC * a * a / 2 + V * np.maximum(t - T1, 0) - AC * b * b / 2


def vel(t):
    return np.clip(np.minimum(t, T1 + T2 - t) * AC, 0, V)


def acc(t):
    return AC * ((t >= 0) & (t < T1)) - AC * ((t >= T2) & (t < T1 + T2))


def trap(t):
    """返すのは モーターの角度、速さ、角加速度"""
    return pos(t) / R, vel(t) / R, acc(t) / R


def smooth(T, n=40):
    k = (np.arange(n) + .5) / n * T
    return lambda t: (pos(t - k).mean() / R, vel(t - k).mean() / R, acc(t - k).mean() / R)
