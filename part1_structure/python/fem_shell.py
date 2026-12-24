"""4節点シェル要素（MITC4）。1節点に 移動3 + 回転3 = 6自由度

変位  u(ξ,η,ζ) = Σ N_a ( u_a + ζ t/2 θ_a × V_a )      V_a は節点での板の法線
FrontISTR の要素 741 と同じ作り方（せん断補正 5/6、面内回転のばね 0.001 G）。
"""
import numpy as np
import fem2d as fe


def skew(v):
    """v × a を行列のかけ算 skew(v) a にする"""
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def normals(X):
    """各節点での法線 V3 と、面内の向き V1, V2"""
    g0 = fe.shape(0, 0)[1][0] @ X
    V = []
    for xi, eta in zip(fe.XI_NODE, fe.ETA_NODE):
        g = fe.shape(xi, eta)[1] @ X
        v3 = np.cross(g[0], g[1]); v3 /= np.linalg.norm(v3)
        v2 = np.cross(v3, g0); v2 /= np.linalg.norm(v2)
        V.append([np.cross(v2, v3), v2, v3])
    return np.array(V)                                       # (節点, 1〜3, xyz)


def basis(X, V3, t, xi, eta, z):
    """接線ベクトル g(3,3) と、∂u/∂(ξ,η,ζ) を節点の6自由度から作る行列 G(3,3,24)"""
    N, dN = fe.shape(xi, eta)
    h = 0.5 * t
    Y = X + z * h * V3
    g = np.array([dN[0] @ Y, dN[1] @ Y, N @ (h * V3)])
    G = np.zeros((3, 3, 24))
    for a in range(4):
        R = -h * skew(V3[a])                                 # t/2 θ×V = R θ
        for i in range(2):
            G[i][:, 6*a:6*a+3] = dN[i, a] * np.eye(3)
            G[i][:, 6*a+3:6*a+6] = dN[i, a] * z * R
        G[2][:, 6*a+3:6*a+6] = N[a] * R
    return g, G


def b_cov(g, G):
    """自然座標の向きで測ったひずみ (ξξ, ηη, 2ξη, 2ηζ, 2ζξ) の B行列"""
    return np.array([g[0] @ G[0], g[1] @ G[1], g[0] @ G[1] + g[1] @ G[0],
                     g[1] @ G[2] + g[2] @ G[1], g[0] @ G[2] + g[2] @ G[0]])


def d_shell(E, nu):
    """面内は平面応力、面外せん断は 5/6 倍"""
    G = E / (2 * (1 + nu))
    D = np.zeros((5, 5))
    D[:3, :3] = fe.d_matrix(E, nu)
    D[3, 3] = D[4, 4] = 5 / 6 * G
    return D


def b_local(X, V3, t, xi, eta, z, mitc=True):
    """板に沿った直交座標 (1,2,法線) でのひずみの B行列(5,24)、向き e、detJ、∂u/∂x"""
    g, G = basis(X, V3, t, xi, eta, z)
    Bc = b_cov(g, G)
    if mitc:                                                 # 面外せん断は辺の中点の値をつなぐ
        s = lambda a, b, row: b_cov(*basis(X, V3, t, a, b, 0.0))[row]
        Bc[3] = (1 - xi) / 2 * s(-1, 0, 3) + (1 + xi) / 2 * s(1, 0, 3)
        Bc[4] = (1 - eta) / 2 * s(0, -1, 4) + (1 + eta) / 2 * s(0, 1, 4)
    detJ = np.linalg.det(g)
    cg = np.linalg.inv(g).T                                  # 反変基底 g^i
    e3 = g[2] / np.linalg.norm(g[2])
    e1 = np.cross(g[1], e3); e1 /= np.linalg.norm(e1)
    e = np.array([e1, np.cross(e3, e1), e3])
    a = e @ cg.T                                             # a[i,k] = e_i・g^k
    ij = [(0, 0), (1, 1), (0, 1), (1, 2), (2, 0)]
    T = np.zeros((5, 5))
    for r, (i, j) in enumerate(ij):
        for c, (k, l) in enumerate(ij):
            v = a[i, k] * a[j, l] + (a[i, l] * a[j, k] if k != l else 0)
            T[r, c] = v * (0.5 if r < 2 and k != l else 1 if r < 2 or k != l else 2)   # せん断は 2ε で数える
    dudx = np.einsum("km,kij->imj", cg, G)                   # ∂u_i/∂x_m
    return T @ Bc, e, detJ, dudx


def stiffness(X, E, nu, t, mitc=True, drill=1e-3):
    V = normals(X)
    D, Gs = d_shell(E, nu), E / (2 * (1 + nu))
    K = np.zeros((24, 24))
    for z in (-1 / 3**.5, 1 / 3**.5):                        # 厚さ方向 2点（重みは 1）
        for xi, eta, w in fe.gauss_points(2):
            B, _, detJ, dudx = b_local(X, V[:, 2], t, xi, eta, z, mitc)
            K += B.T @ D @ B * detJ * w
            # 面内回転 θ3 を、面の回転 (∂v/∂x - ∂u/∂y)/2 に弱いばねで結ぶ
            N, _ = fe.shape(xi, eta)
            v1, v2, v3 = np.einsum("a,aij->ij", N, V)
            c = -0.5 * (np.einsum("i,m,imj->j", v2, v1, dudx) - np.einsum("i,m,imj->j", v1, v2, dudx))
            for a in range(4):
                c[6*a+3:6*a+6] += N[a] * v3
            K += drill * Gs * np.outer(c, c) * detJ * w
    return K


def surface_load(X, q):
    """面に働く力 q（xyz の3成分、面積あたり）を節点の力にする"""
    f = np.zeros(24)
    for xi, eta, w in fe.gauss_points(2):
        N, dN = fe.shape(xi, eta)
        g = dN @ X
        dA = np.linalg.norm(np.cross(g[0], g[1])) * w
        for a in range(4):
            f[6*a:6*a+3] += N[a] * np.asarray(q) * dA
    return f


def stress_at(X, ue, E, nu, t, xi, eta, z, mitc=True):
    """応力テンソル（全体座標 3×3）。z = 1 が表（法線の側）、-1 が裏、0 が中央"""
    B, e, _, _ = b_local(X, normals(X)[:, 2], t, xi, eta, z, mitc)
    s = d_shell(E, nu) @ B @ ue
    S = np.array([[s[0], s[2], s[4]], [s[2], s[1], s[3]], [s[4], s[3], 0]])
    return e.T @ S @ e


def nodal_stress(nodes, elems, u, E, nu, t, z, mitc=True):
    """節点での応力を要素ごとに計算し、隣と平均する。(節点, 6) = xx, yy, zz, xy, yz, zx"""
    acc, cnt = np.zeros((len(nodes), 6)), np.zeros(len(nodes))
    for c in elems:
        ue = u.reshape(-1, 6)[c].ravel()
        for n, xi, eta in zip(c, fe.XI_NODE, fe.ETA_NODE):
            S = stress_at(nodes[c], ue, E, nu, t, xi, eta, z, mitc)
            acc[n] += [S[0, 0], S[1, 1], S[2, 2], S[0, 1], S[1, 2], S[2, 0]]
            cnt[n] += 1
    return acc / cnt[:, None]


def mises6(s):
    x, y, z, a, b, c = np.moveaxis(s, -1, 0)
    return np.sqrt(((x - y)**2 + (y - z)**2 + (z - x)**2) / 2 + 3 * (a*a + b*b + c*c))
