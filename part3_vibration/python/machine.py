"""工作機械に似せた形（ベッド・コラム・主軸頭・主軸）。寸法と材料は説明のために決めた値。x 左右、y 前後（0 が前）、z 上下 [m]"""
import numpy as np
from mesh import grid, outer_faces, pick
BOX = dict(ベッド=(0, 1, 0, .8, 0, .3), コラム=(.3, .7, .5, .8, .3, 1.5), 主軸頭=(.35, .65, .15, .5, .95, 1.25), 主軸=(.4, .6, .2, .4, .7, .95))
TIP = (.5, .3, .7)                                          # 主軸の先（工具を付ける所）


def part_of(p):
    """要素の中心 p がどの箱に入るか。どれでもなければ -1"""
    r = np.full(len(p), -1)
    for i, b in enumerate(BOX.values()):
        r[(r < 0) & np.all([(p[:, k] > b[2 * k]) & (p[:, k] < b[2 * k + 1]) for k in range(3)], axis=0)] = i
    return r


def machine(d=.05):
    """大きさ d の 6 面体で作る。返すのは 節点、要素、部品番号、外の面、底の節点"""
    ax = [np.linspace(0, L, int(round(L / d)) + 1) for L in (1., .8, 1.5)]
    X, el = grid(*ax, keep=lambda p: part_of(p) >= 0)
    of = outer_faces(el); air = pick(X, of, lambda p: p[:, 2] > 1e-9)
    return X, el, part_of(X[el].mean(1)), air, np.where(X[:, 2] < 1e-9)[0]
