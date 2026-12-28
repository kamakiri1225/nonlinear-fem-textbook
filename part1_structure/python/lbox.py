"""10 章：板を組み合わせた L 形の金具（内側の角は直角、三角のリブを付けられる）。床の面が z=0、立てた板の外側が x=0（mm）"""
import numpy as np
from mesh import grid
W, LB, HT, ZM, BX = 40., 50., 50., 30., 30.          # 幅、底の板の長さ、立てた板の高さ、軸の高さ、外側の面からボルトまで
YB, RW = 10., 4.5                                   # 真ん中からボルトまで（左右）、座金の半径。自分の寸法に変えるときは、この 2 行を直す


def lbox(t, rib=0., Lg=min(HT, LB) - 8, h=1.25, nt=4):
    """t: 板の厚さ、rib: 両わきのリブの厚さ（0 ならなし）。ボルト穴は開けず、座金の当たる四角を固定する。力は、軸のまわりの輪にかける（重みは w）"""
    assert ZM - 10 > t and ZM + 10 <= HT and BX - RW > t and BX + RW < LB and YB + RW < W / 2 - rib, "寸法がぶつかっています"
    line = lambda *p: np.unique(np.concatenate([np.linspace(a, b, max(1, int(np.ceil((b - a) / h - 1e-9))) + 1) for a, b in zip(p, p[1:])]).round(9))
    f = np.linspace(0, t, nt + 1); g = t + Lg if rib else BX + RW
    x = np.unique(np.r_[f, line(*sorted({t, BX - RW, BX + RW, g, LB}))].round(9)); z = np.unique(np.r_[f, line(t, *([g] if rib else []), HT)].round(9)) if g < HT or not rib else np.unique(np.r_[f, line(t, HT)].round(9))
    b = W / 2; y = line(*sorted({s * v for s in (-1, 1) for v in (YB - RW, YB + RW, b - rib, b)}))
    X, C = grid(x, y, z, keep=lambda c: (c[:, 0] < t) | (c[:, 2] < t) | ((rib > 0) & (abs(c[:, 1]) > b - rib) & (c[:, 0] < g) & (c[:, 2] < g)))
    m = (X[:, 0] > t + 1e-6) & (X[:, 2] > t + 1e-6); a, b = (X[m, 0] - t) / Lg, (X[m, 2] - t) / Lg; k = .55     # 四角を、角を落とした三角へ写す
    X[m, 0] = t + Lg * (a * (1 - b) + k * a * b); X[m, 2] = t + Lg * (b * (1 - a) + k * a * b)
    w = (abs(X[:, 0] - BX) < RW + 1e-6) & (abs(abs(X[:, 1]) - YB) < RW + 1e-6) & (np.isclose(X[:, 2], 0) | np.isclose(X[:, 2], t)); r = np.hypot(X[:, 1], X[:, 2] - ZM)
    q = X[C]; vol = np.prod(q.max(1) - q.min(1), 1); lump = np.zeros(len(X)); np.add.at(lump, C, vol[:, None] / 8); lump *= (X[:, 0] <= t + 1e-6) * np.clip(1 - abs(r - 6.5) / 3.5, 0, None); rim = np.where(lump > 0)[0]
    return X, C, dict(washer=np.where(w)[0], rim=rim, w=lump[rim] / lump.sum(), top=np.where(np.isclose(X[:, 2], HT) & np.isclose(X[:, 0], 0))[0], vol=(W * t * LB + W * t * (HT - t) + (2 * rib * Lg**2 * k if rib else 0)))
