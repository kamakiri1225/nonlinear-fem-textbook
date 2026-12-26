"""アームの有限要素解析（2次元の平面応力、9 節点の四角形要素）。ほかのプログラムから呼び出して使う
単位は mm, N, t（トン）, s。力 N = t mm/s^2 なので、この組でそろえると換算がいらない"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu, eigsh

# ---- 変えない条件（全部の計算で共通） ----
L = 400.0            # 長さ [mm]
T = 20.0             # 板の厚さ [mm]
E = 206000.0         # ヤング率 [N/mm^2]（鋼）
NU = 0.3             # ポアソン比
RHO = 7.85e-9        # 質量密度 [t/mm^3]（鋼）
F = 1000.0           # 先端を下に押す力 [N]
TIP = 0.010          # 先端に付く部品の質量 [t]（10 kg）

g3, w3 = np.polynomial.legendre.leggauss(3)
shape1 = lambda s: np.array([s * (s - 1) / 2, 1 - s * s, s * (s + 1) / 2])      # 1 次元の 2 次関数
dshape1 = lambda s: np.array([s - 0.5, -2 * s, s + 0.5])
D = E / (1 - NU ** 2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])


def analyze(height, nx=40, ny=6, full=False):
    """height：根元からの距離 x [mm] を受け取り、その場所の高さ [mm] を返す関数
    返す値：mass 質量 [kg]、defl 先端のたわみ [mm]、freq 1 次固有振動数 [Hz]"""
    mx, my = 2 * nx + 1, 2 * ny + 1
    x = np.repeat(np.linspace(0, L, mx), my)
    y = np.tile(np.linspace(-0.5, 0.5, my), mx) * np.asarray(height(x), float)
    ei, ej = [v.ravel() for v in np.meshgrid(np.arange(nx) * 2, np.arange(ny) * 2, indexing="ij")]
    conn = np.stack([(ei + a) * my + ej + b for a in range(3) for b in range(3)], 1)
    dof = (conn[:, :, None] * 2 + np.arange(2)).reshape(-1, 18); n = 2 * mx * my
    X = np.stack([x[conn], y[conn]], 2)
    Ke = np.zeros((len(conn), 18, 18)); Me = np.zeros_like(Ke)
    for a, wa in zip(g3, w3):
        for b, wb in zip(g3, w3):
            N = np.outer(shape1(a), shape1(b)).ravel()
            dN = np.stack([np.outer(dshape1(a), shape1(b)).ravel(), np.outer(shape1(a), dshape1(b)).ravel()])
            J = np.einsum("ki,eij->ekj", dN, X); det = np.linalg.det(J); G = np.linalg.solve(J, np.broadcast_to(dN, (len(conn), 2, 9)))
            B = np.zeros((len(conn), 3, 18)); B[:, 0, 0::2] = G[:, 0]; B[:, 1, 1::2] = G[:, 1]; B[:, 2, 0::2] = G[:, 1]; B[:, 2, 1::2] = G[:, 0]
            w = (wa * wb * T * det)[:, None, None]
            Ke += w * (B.transpose(0, 2, 1) @ D @ B)
            NN = np.zeros((2, 18)); NN[0, 0::2] = N; NN[1, 1::2] = N; Me += w * RHO * (NN.T @ NN)
    r, c = np.repeat(dof, 18, 1).ravel(), np.tile(dof, 18).ravel()
    K = sp.csc_matrix((Ke.ravel(), (r, c)), shape=(n, n)); M = sp.csc_matrix((Me.ravel(), (r, c)), shape=(n, n))
    tip = np.arange(my) + (mx - 1) * my; w = np.ones(my); w[1:-1:2] = 4; w[2:-1:2] = 2; w /= w.sum()   # 先端の辺に均等にかける重み
    f = np.zeros(n); f[2 * tip + 1] = -F * w
    add = np.zeros(n); add[2 * tip] = add[2 * tip + 1] = TIP * w; Mt = M + sp.diags(add)
    free = np.arange(2 * my, n)                                  # 根元の辺（x = 0）を固定
    lu = splu(K[free][:, free]); u = np.zeros(n); u[free] = lu.solve(f[free])
    from scipy.sparse.linalg import LinearOperator
    lam = eigsh(K[free][:, free], 1, Mt[free][:, free].tocsc(), sigma=0, OPinv=LinearOperator((len(free),) * 2, lu.solve), v0=np.ones(len(free)))[0][0]
    out = dict(mass=Me[:, 0::2, 0::2].sum() * 1000, defl=-(w @ u[2 * tip + 1]), freq=np.sqrt(lam) / 2 / np.pi)
    if full:                                                     # 節点の応力（要素ごとに計算して平均）
        S = np.zeros((mx * my, 3)); cnt = np.zeros(mx * my)
        for k, (a, b) in enumerate([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]):
            dN = np.stack([np.outer(dshape1(a), shape1(b)).ravel(), np.outer(shape1(a), dshape1(b)).ravel()])
            G = np.linalg.solve(np.einsum("ki,eij->ekj", dN, X), np.broadcast_to(dN, (len(conn), 2, 9)))
            ue = u[dof]; ex = (G[:, 0] * ue[:, 0::2]).sum(1); ey = (G[:, 1] * ue[:, 1::2]).sum(1); gxy = (G[:, 1] * ue[:, 0::2] + G[:, 0] * ue[:, 1::2]).sum(1)
            np.add.at(S, conn[:, k], np.stack([ex, ey, gxy], 1) @ D); np.add.at(cnt, conn[:, k], 1)
        S /= cnt[:, None]
        out.update(x=x, y=y, u=u.reshape(-1, 2), mises=np.sqrt(S[:, 0] ** 2 - S[:, 0] * S[:, 1] + S[:, 1] ** 2 + 3 * S[:, 2] ** 2), sx=S[:, 0], mx=mx, my=my)
    return out


def straight(h):
    """高さが h で一定のアーム"""
    return lambda x: np.full_like(x, h)


def taper(h1, h2):
    """根元の高さ h1、先端の高さ h2 のまっすぐなテーパ"""
    return lambda x: h1 + (h2 - h1) * x / L
