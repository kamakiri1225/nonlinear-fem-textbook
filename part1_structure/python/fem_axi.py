"""平面ひずみと軸対称で使う 4節点要素（fem2d の形状関数をそのまま使う）"""
import numpy as np
import fem2d as fe


def d4(E, nu):
    """4成分 (x, y, 厚さまたは周, せん断) の D行列。平面ひずみと軸対称で共通"""
    lam, mu = E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))
    D = np.diag([2 * mu] * 3 + [mu])
    D[:3, :3] += lam
    return D


def b4(xy, xi, eta, axi):
    """4×8 の B行列と、積分の重みになる「厚さ」。軸対称では 2πr"""
    N, _ = fe.shape(xi, eta)
    B3, detJ = fe.b_matrix(xy, xi, eta)
    B = np.zeros((4, 8))
    B[[0, 1, 3]] = B3
    if not axi:
        return B, detJ, 1.0
    r = N @ xy[:, 0]
    B[2, 0::2] = N / r                  # εθ = u_r / r
    return B, detJ, 2 * np.pi * r


def points(xy, axi, bbar=False):
    """積分点ごとの (B, 体積の重み, 位置)。bbar=True なら体積ひずみを要素の平均に置き換える"""
    out = []
    for xi, eta, w in fe.gauss_points(2):
        B, detJ, th = b4(xy, xi, eta, axi)
        out.append([B, detJ * w * th, fe.shape(xi, eta)[0] @ xy])
    if bbar:
        vol = lambda B: B[0] + B[1] + B[2]                  # 体積ひずみを作る行
        mean = sum(vol(B) * dV for B, dV, _ in out) / sum(dV for _, dV, _ in out)
        for o in out:
            o[0] = o[0].copy()
            o[0][:3] += (mean - vol(o[0])) / 3
    return out


def stiffness(xy, D, axi, bbar=False):
    return sum(B.T @ D @ B * dV for B, dV, _ in points(xy, axi, bbar))


def stress(nodes, elems, u, D, axi, bbar=False):
    """積分点の位置と応力 (要素, 4点, 4成分)"""
    P, S = [], []
    for c in elems:
        ue = u[fe.element_dofs(c)]
        q = points(nodes[c], axi, bbar)
        P.append([p for _, _, p in q]); S.append([D @ (B @ ue) for B, _, _ in q])
    return np.array(P), np.array(S)
