"""8 章：メッシュを細かくすると、どの答えが落ち着くか。  python3 ch08_01_calc.py"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import fem2d
from mesh import grid
from ch06_models import grid as quad, merge
from static3d import static
from fistr_solid import ROOT, write_vtu
E, nu, F, W, t, LB, ZM = 205000., .3, 50., 40., 3., 50., 30.
def solve(X, C, fix, load, D, th):
    """fem2d の要素を、疎行列でまとめて解く（節点が多いとき用）"""
    p = X[C]; n = len(X); K = np.zeros((len(C), 8, 8)); Bs = []
    for xi, eta, w in fem2d.gauss_points():
        dN = fem2d.shape(xi, eta)[1]; J = np.einsum("ai,eib->eab", dN, p); det = np.linalg.det(J); g = np.linalg.solve(J, np.broadcast_to(dN, (len(C), 2, 4))); B = np.zeros((len(C), 3, 8)); B[:, 0, 0::2] = B[:, 2, 1::2] = g[:, 0]; B[:, 1, 1::2] = B[:, 2, 0::2] = g[:, 1]
        K += np.einsum("eai,ab,ebj,e->eij", B, D, B, det * w * th); Bs.append(B)
    dof = np.stack([2 * C, 2 * C + 1], 2).reshape(len(C), 8); i, j = np.repeat(dof, 8, 1).ravel(), np.tile(dof, (1, 8)).ravel(); A = coo_matrix((K.ravel(), (i, j))).tocsr(); f = np.zeros(2 * n)
    for (a, k), v in load.items(): f[2 * a + k] += v
    fr = np.setdiff1d(np.arange(2 * n), [2 * a + k for a, k in fix]); u = np.zeros(2 * n); u[fr] = spsolve(A[fr][:, fr], f[fr])
    s = np.stack([np.einsum("ab,ebi,ei->ea", D, B, u[dof]) for B in Bs], 1)                  # 積分点の応力。節点の値は 4 点から外へ延ばして平均する
    r3 = np.sqrt(3); g = np.array([[.25 * (1 + r3 * fem2d.XI_NODE[a] * x * r3) * (1 + r3 * fem2d.ETA_NODE[a] * y * r3) for x, y, _ in fem2d.gauss_points()] for a in range(4)]); sn = np.einsum("ag,egk->eak", g, s)
    S = np.zeros((n, 3)); c = np.zeros(n); np.add.at(S, C, sn); np.add.at(c, C, 1); return u.reshape(-1, 2), S / c[:, None]
D = fem2d.d_matrix(E, nu, "plane_strain"); rows = {"sharp": [], "round": []}; keep = {}
def principal(s): return (s[:, 0] + s[:, 1]) / 2 + np.hypot((s[:, 0] - s[:, 1]) / 2, s[:, 2])
def run2(kind, m):
    """厚さを m に分ける。sharp は内側が直角、round は内側の半径 3 mm"""
    h = t / m
    if kind == "sharp":
        a = lambda e: np.unique(np.r_[np.linspace(0, t, m + 1), np.linspace(t, e, int(round((e - t) / h)) + 1)]); f25 = np.linspace(25, LB, int(round(25 / h)) + 1); X, C = grid(np.unique(np.r_[a(25), f25].round(9)), a(ZM), keep=lambda c: (c[:, 0] < t) | (c[:, 1] < t))
    else:
        w = np.linspace(0, np.pi / 2, int(np.ceil(4.5 * np.pi / 2 / h)) + 1); r = np.linspace(6, 3, m + 1); R, T = np.meshgrid(r, w, indexing="ij"); a = quad(6 - R * np.cos(T), 6 - R * np.sin(T))
        d = np.linspace(0, t, m + 1); b = quad(*np.meshgrid(np.r_[np.linspace(6, 25, int(round(19 / h)) + 1), np.linspace(25, LB, int(round(25 / h)) + 1)[1:]], d, indexing="ij")); c = quad(*np.meshgrid(d, np.linspace(6, ZM, int(round(24 / h)) + 1), indexing="ij")); X, C = merge([a, b, c])
    p = X[C]; neg = np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 1]) < 0; C[neg] = C[neg][:, ::-1]
    fix = {(i, k): 0. for i in np.where(X[:, 0] >= 25 - 1e-6)[0] for k in (0, 1) if X[i, 0] >= 25}; top = np.where(np.isclose(X[:, 1], ZM))[0]; wt = np.ones(len(top)); wt[(X[top, 0] == X[top, 0].min()) | (X[top, 0] == X[top, 0].max())] = .5
    load = {(i, 0): -F * v / wt.sum() for i, v in zip(top, wt)}; return X, C, fix, load, top
for kind in rows:
    for m in (1, 2, 4, 8, 16, 32):
        X, C, fix, load, top = run2(kind, m); u, s = solve(X, C, fix, load, D, W); p = principal(s); z = X[:, 0] < 20; i = np.where(z)[0][p[z].argmax()] if kind == "round" else int(np.argmin(np.hypot(X[:, 0] - t, X[:, 1] - t))); rows[kind].append((t / m, len(X), -u[top, 0].mean() * 1e3, p[i])); keep[kind, m] = (X, C, u, p); print(kind, f"要素 {t / m:.3f} mm  節点 {len(X):6d}  軸の動き {rows[kind][-1][2]:.3f} µm  応力（直角は角の点、丸いほうは最大） {p[i]:.2f} MPa  場所 {X[i].round(2)}")
R = {k: np.array(v) for k, v in rows.items()}
for k in R:
    for c, n in ((2, "動き"), (3, "応力")):
        a, b, d = R[k][-3:, c]; o = np.log2(abs((b - a) / (d - b))); print(k, n, f"次数 {o:.2f}  行き先の予想 {d + (d - b) / (2**o - 1):.3f}" if o > 0 else f"差が縮まらない {b - a:.3f} {d - b:.3f}")
for m in (2, 4, 8):
    X, C, fix, load, top = run2("round", m); u, r, s, mi = static(f"08{m // 2}_profile_round", X, C, E, nu, fix, load, "plane_strain", W); p = (s[:, 0] + s[:, 1]) / 2 + np.hypot((s[:, 0] - s[:, 1]) / 2, s[:, 2 if s.shape[1] < 6 else 3]); print("FrontISTR", m, f"動き {-u[top, 0].mean() * 1e3:.3f}  応力 {p[X[:, 0] < 20].max():.2f}", s.shape)
print("細長い要素と曲げ：3 mm の板の片持ち（長さ 30）"); th = F * 30**3 / (3 * E * W * t**3 / 12)
for nx, ny in ((10, 1), (10, 8), (120, 1), (30, 1), (30, 2), (30, 4), (60, 4), (120, 8)):
    X, C = grid(np.linspace(0, 30, nx + 1), np.linspace(0, 3, ny + 1)); fix = {(i, k): 0. for i in np.where(X[:, 0] == 0)[0] for k in (0, 1)}; e = np.where(X[:, 0] == 30)[0]; ld = {(i, 1): F / len(e) for i in e}; u, _ = solve(X, C, fix, ld, fem2d.d_matrix(E, nu, "plane_stress"), W); print(nx, ny, f"理論の {u[e, 1].mean() / th * 100:.1f} %")
np.savez(ROOT / "results/ch08/calc.npz", sharp=R["sharp"], round=R["round"])
for (k, m), (X, C, u, p) in keep.items():
    if m in (2, 4, 8, 16): write_vtu(ROOT / f"results/ch08/{k}_{m}.vtu", X, C, dict(u=u, s1=p))
