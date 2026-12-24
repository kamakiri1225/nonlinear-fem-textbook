"""第1章の例題：形、拘束、荷重"""
import numpy as np
import fem_ep as ep
from fem_tl import shape_dn

CYL = dict(E=210000.0, nu=0.3, sy=240.0, H=0.0)         # 厚肉円筒（硬化なし）
PLT = dict(E=205000.0, nu=0.3, sy=250.0, H=2000.0)      # 穴あき板（等方硬化）
A, Bo = 100.0, 200.0                                    # 円筒の内半径、外半径
R, WD, LN, TH = 10.0, 25.0, 50.0, 4.0                   # 板：穴の半径、幅の半分、長さの半分、厚さの半分


def grid(P):
    """格子点 P[i, j, k] から、8 節点要素の節点と要素を作る（重なる節点は 1 つにまとめる）"""
    a, b, c = (n - 1 for n in P.shape[:3])
    idx = np.arange(P[..., 0].size).reshape(P.shape[:3])
    e = [[idx[i, j, k], idx[i+1, j, k], idx[i+1, j+1, k], idx[i, j+1, k], idx[i, j, k+1], idx[i+1, j, k+1], idx[i+1, j+1, k+1], idx[i, j+1, k+1]]
         for k in range(c) for j in range(b) for i in range(a)]
    return P.reshape(-1, 3), np.array(e)


def merge(parts):
    N = np.vstack([n for n, _ in parts]); off = np.cumsum([0] + [len(n) for n, _ in parts])
    E = np.vstack([e + o for (_, e), o in zip(parts, off)])
    _, first, inv = np.unique(np.round(N, 7), axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first); new = np.empty_like(order); new[order] = np.arange(len(order))
    return N[first[order]], new[inv.ravel()][E]


def cylinder(nr=10, nt=16, w=10.0):
    r, t = np.linspace(A, Bo, nr + 1), np.linspace(0, np.pi / 2, nt + 1)
    P = np.array([[[[a * np.cos(b), a * np.sin(b), z] for z in (0, w)] for b in t] for a in r])
    P[np.abs(P) < 1e-10] = 0
    N, E = grid(P)
    bc = [(i, 0, 0.0) for i in np.where(N[:, 0] == 0)[0]] + [(i, 1, 0.0) for i in np.where(N[:, 1] == 0)[0]] + [(i, 2, 0.0) for i in range(len(N))]
    f = np.zeros_like(N)                                                # 内圧 1 MPa の節点力
    on = np.isclose(np.hypot(N[:, 0], N[:, 1]), A)
    for e in E:
        if on[e].sum() == 4:
            q = e[[0, 3, 7, 4]]; X = N[q]                               # 内側の面
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                a, b = a * ep.G, b * ep.G
                s, t_ = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1])
                Nq = (1 + s*a) * (1 + t_*b) / 4
                n = np.cross((s * (1 + t_*b) / 4) @ X, (t_ * (1 + s*a) / 4) @ X)
                n *= np.sign(n @ (X.mean(0) * [1, 1, 0]))
                f[q] += Nq[:, None] * n
    return N, E, bc, f


def plate(nr=12, nt=16, nz=2, nx=8):
    """x 方向に引っ張る穴あき板の 1/8。穴の中心が原点"""
    z = np.linspace(0, TH, nz + 1); s = np.linspace(0, 1, nr + 1)**1.5  # 穴のまわりを細かくする
    P = np.zeros((nr + 1, nt + 1, nz + 1, 3))
    for j, t in enumerate(np.linspace(0, np.pi / 2, nt + 1)):
        q = 2 * j / nt
        out = np.array([WD, WD * q]) if q <= 1 else np.array([WD * (2 - q), WD])
        a = R * np.array([np.cos(t), np.sin(t)])
        P[:, j, :, :2] = (a + s[:, None] * (out - a))[:, None]
    P[..., 2] = z; P[np.abs(P) < 1e-10] = 0
    ny = nt // 2
    Q = np.array([[[[x, y, c] for c in z] for y in np.linspace(0, WD, ny + 1)] for x in np.linspace(WD, LN, nx + 1)])
    N, E = merge([grid(P), grid(Q)])
    bc = [(i, k, 0.0) for k in range(3) for i in np.where(N[:, k] == 0)[0]]
    f = np.zeros_like(N)                                                # 端面に 1 MPa
    on = np.where(np.isclose(N[:, 0], LN))[0]
    w = np.where(np.isclose(N[on, 1] % WD, 0), .5, 1) * np.where(np.isclose(N[on, 2] % TH, 0), .5, 1)
    f[on, 0] = w / w.sum() * WD * TH
    return N, E, bc, f


def free_dofs(N, bc):
    return np.setdiff1d(np.arange(N.size), [3 * i + k for i, k, _ in bc])


def march(model, N, bc, f, factors, **kw):
    """荷重の倍率を順に変えて解く。返すのは変位、応力、相当塑性ひずみ、残差の履歴"""
    u, fr, out = np.zeros(N.size), free_dofs(N, bc), []
    for c in factors:
        u, _, h = ep.newton(model, u, c * f.ravel(), fr, **kw)
        out.append(dict(c=c, u=u.reshape(-1, 3).copy(), sig=model.sig.copy(), p=model.state[1].copy(), hist=h))
    return out


# ---- 厚肉円筒の理論解（平面ひずみ、硬化なし）----
P_LIM = 2 / np.sqrt(3) * CYL["sy"] * np.log(Bo / A)


def p_of_c(c):
    return 2 / np.sqrt(3) * CYL["sy"] * (np.log(c / A) + (1 - c**2 / Bo**2) / 2)


def c_of_p(p):
    lo, hi = A, Bo
    if p <= p_of_c(A): return A
    for _ in range(80):
        m = (lo + hi) / 2; lo, hi = (m, hi) if p_of_c(m) < p else (lo, m)
    return (lo + hi) / 2


def u_out(p):
    c, k = c_of_p(p), 2 / np.sqrt(3) * CYL["sy"]
    if c <= A: return 2 * p * Bo * (1 - CYL["nu"]**2) / (CYL["E"] * (Bo**2 / A**2 - 1))
    return k * c**2 * (1 - CYL["nu"]**2) / (CYL["E"] * Bo)


def cyl_stress(r, p):
    c, k = c_of_p(p), 2 / np.sqrt(3) * CYL["sy"]
    if c <= A:
        q = p / (Bo**2 / A**2 - 1); return q * (1 - Bo**2 / r**2), q * (1 + Bo**2 / r**2)
    el = k * c**2 / (2 * Bo**2)
    pl = r < c
    sr = np.where(pl, k * (-.5 - np.log(c / r) + c**2 / (2 * Bo**2)), el * (1 - Bo**2 / r**2))
    st = np.where(pl, k * (.5 - np.log(c / r) + c**2 / (2 * Bo**2)), el * (1 + Bo**2 / r**2))
    return sr, st
