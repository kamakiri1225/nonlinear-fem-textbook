"""モーターを支える L 形の金具（板を曲げた形）。平らな板の格子を作り、曲げて立体にする（長さは mm）
床の面が z=0、立てた板の外側の面が x=0。軸（モーターの中心）は高さ 30 mm"""
import numpy as np
from ch06_models import grid as quad, merge
W, LB, HT, ZM = 40., 50., 50., 30.          # 幅、底の板の長さ、立てた板の高さ、軸の高さ


def patch(cx, cy, half, r, n):
    """正方形（中心 cx, cy、1 辺 2 half）に丸い穴（半径 r）。1 辺を n に分ける"""
    th = np.arange(4 * n + 1) / (4 * n) * 2 * np.pi - np.pi / 4; s = np.linspace(-half, half, n + 1)
    e = np.r_[np.c_[np.full(n, half), s[:-1]], np.c_[-s[:-1], np.full(n, half)], np.c_[np.full(n, -half), -s[:-1]], np.c_[s[:-1], np.full(n, -half)]]; e = np.vstack([e, e[:1]])
    m = max(3, n // 2); g = np.linspace(0, 1, m + 1)[:, None] ** 1.25; c = r * np.c_[np.cos(th), np.sin(th)]
    P = c[None] * (1 - g[..., None]) + e[None] * g[..., None]; return quad(P[..., 0] + cx, P[..., 1] + cy)


def bracket(t=3., ri=3., nt=4, n=8, bolt=30., rb=2.25, rm=6.):
    """nt: 厚さの分割、n: 20 mm の分割、bolt: 角の外側の面からボルト中心まで。返すのは 節点, 要素, 目印"""
    ro = ri + t; arc = (ri + t / 2) * np.pi / 2; h = 20 / n; cut = lambda a, b: np.linspace(a, b, max(2, int(np.ceil((b - a) / h))) + 1); yy = np.linspace(-20, 20, 2 * n + 1)
    fl = lambda a, b, k=None: quad(*np.meshgrid(cut(a, b) if k is None else np.linspace(a, b, k + 1), yy, indexing="ij"))
    s0 = LB - ro; sb = LB - bolt; s2 = s0 + arc; sm = s2 + ZM - ro; end = s2 + HT - ro       # s は底の板の先から測った長さ
    parts = [patch(sb, y, 10, rb, n) for y in (-10, 10)] + [fl(0, sb - 10), fl(sb + 10, s0), fl(s0, s2, 12)]
    big = patch(sm, 0, 10, rm, n); side = [quad(*np.meshgrid(np.linspace(sm - 10, sm + 10, n + 1), np.linspace(a, b, n // 2 + 1), indexing="ij")) for a, b in ((-20, -10), (10, 20))]
    P, Q = merge(parts + [big, *side, fl(s2, sm - 10), fl(sm + 10, end)]); N = len(P)
    a, b, c, d = (P[Q[:, i]] for i in range(4)); neg = np.cross(c - a, d - b) < 0; Q[neg] = Q[neg][:, ::-1]
    S = np.vstack([np.c_[P, np.full(N, k / nt * t)] for k in range(nt + 1)]); X = np.zeros_like(S); s, y, z = S.T; X[:, 1] = y     # z は外側の面からの深さ
    f = s <= s0; X[f, 0] = LB - s[f]; X[f, 2] = z[f]
    v = s >= s2; X[v, 0] = z[v]; X[v, 2] = ro + s[v] - s2
    q = ~f & ~v; w = (s[q] - s0) / arc * np.pi / 2; X[q, 0] = ro - (ro - z[q]) * np.sin(w); X[q, 2] = ro - (ro - z[q]) * np.cos(w)
    C = np.vstack([np.c_[Q + k * N, Q + (k + 1) * N] for k in range(nt)]); p = X[C]; det = np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 3] - p[:, 0]), p[:, 4] - p[:, 0]); C[det < 0] = C[det < 0][:, [4, 5, 6, 7, 0, 1, 2, 3]]
    rr = np.min([np.hypot(X[:, 0] - bolt, X[:, 1] - k) for k in (-10, 10)], 0); low = X[:, 2] <= t + 1e-6; flat = X[:, 0] >= ro - 1e-6
    return X, C, dict(floor=np.where(np.isclose(X[:, 2], 0) & flat)[0], hole=np.where(low & flat & np.isclose(rr, rb, atol=1e-6))[0], washer=np.where(low & flat & (rr < 4.5 + 1e-6) & (np.isclose(X[:, 2], t) | np.isclose(X[:, 2], 0)))[0],
        rim=np.where(np.isclose(np.hypot(X[:, 1], X[:, 2] - ZM), rm, atol=1e-6) & (X[:, 0] <= t + 1e-6))[0], bend=np.where((s > s0) & (s < s2) & np.isclose(z, t))[0], tip=int(np.argmin(np.linalg.norm(X - (0, 0, HT), axis=1))))
