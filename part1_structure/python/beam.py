"""はりの有限要素法。1 つの節点に、たわみ w と傾き θ の 2 つを持たせる（単位は mm, N, MPa）"""
import numpy as np


def beam(x, EI, q=0.0, point={}, fix={}):
    """x: 節点の位置、q: 下向きの分布荷重 [N/mm]、point: {節点: 下向きの力}、
    fix: {(節点, 0 か 1): 決めた値}（0 はたわみ、1 は傾き）。返すのは たわみ, 傾き, 反力（上向き）, 曲げモーメント"""
    n = len(x); K = np.zeros((2 * n, 2 * n)); f = np.zeros(2 * n); EI = np.broadcast_to(EI, n - 1)
    ke = lambda L, D: D / L**3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
    for e in range(n - 1):
        L = x[e + 1] - x[e]; i = slice(2 * e, 2 * e + 4)
        K[i, i] += ke(L, EI[e]); f[i] += q * L * np.array([1/2, L/12, 1/2, -L/12])
    for i, F in point.items():
        f[2 * i] += F
    u = np.zeros(2 * n); known = [2 * i + k for i, k in fix]; u[known] = list(fix.values())
    free = np.setdiff1d(np.arange(2 * n), known)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free] - K[np.ix_(free, known)] @ u[known])
    r = f - K @ u                                  # 支えが、はりを押し返す力（上向きが正）
    M = np.zeros(n)                                # 下側が引っぱられる向きを正にする
    for e in range(n - 1):
        L = x[e + 1] - x[e]; m = ke(L, EI[e]) @ u[2*e:2*e+4] - q * L * np.array([1/2, L/12, 1/2, -L/12])
        M[e] = -m[1]; M[e + 1] = m[3]
    return u[0::2], u[1::2], {i: r[2 * i] for i, k in fix if k == 0}, -M
