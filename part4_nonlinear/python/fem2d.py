"""2次元・4節点四角形要素の有限要素法（微小変形・線形弾性）

変位 u を解く → ひずみ ε = B u → 応力 σ = D ε → 内力 f_int = ∫ B^T σ dV
単位は mm, N, MPa (= N/mm^2)。
"""
import numpy as np

# 節点1〜4の自然座標（反時計回り）
XI_NODE = np.array([-1.0, 1.0, 1.0, -1.0])
ETA_NODE = np.array([-1.0, -1.0, 1.0, 1.0])


def shape(xi, eta):
    """形状関数 N(4) と、自然座標での微分 dN(2,4)。1行目が∂/∂ξ、2行目が∂/∂η"""
    N = 0.25 * (1 + XI_NODE * xi) * (1 + ETA_NODE * eta)
    dN = np.array([
        0.25 * XI_NODE * (1 + ETA_NODE * eta),
        0.25 * ETA_NODE * (1 + XI_NODE * xi),
    ])
    return N, dN


def b_matrix(xy, xi, eta):
    """B行列(3,8) と det J。xy(4,2) は要素の節点座標"""
    _, dN = shape(xi, eta)
    J = dN @ xy                      # ヤコビ行列 (2,2)
    detJ = np.linalg.det(J)
    if detJ <= 0:
        raise ValueError("det J <= 0：節点の順番か要素のつぶれを確かめる")
    dNdx = np.linalg.solve(J, dN)    # ∂N/∂x, ∂N/∂y (2,4)
    B = np.zeros((3, 8))
    B[0, 0::2] = dNdx[0]             # εx  = ∂u/∂x
    B[1, 1::2] = dNdx[1]             # εy  = ∂v/∂y
    B[2, 0::2] = dNdx[1]             # γxy = ∂u/∂y + ∂v/∂x
    B[2, 1::2] = dNdx[0]
    return B, detJ


def d_matrix(E, nu, kind="plane_stress"):
    """応力とひずみをつなぐ D行列(3,3)"""
    if kind == "plane_stress":
        return E / (1 - nu**2) * np.array(
            [[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    if kind == "plane_strain":
        c = E / ((1 + nu) * (1 - 2 * nu))
        return c * np.array(
            [[1 - nu, nu, 0], [nu, 1 - nu, 0], [0, 0, (1 - 2 * nu) / 2]])
    raise ValueError(kind)


def gauss_points(n=2):
    """n×n 点のガウス積分。(ξ, η, 重み) の一覧"""
    p, w = np.polynomial.legendre.leggauss(n)
    return [(p[i], p[j], w[i] * w[j]) for j in range(n) for i in range(n)]


def element_stiffness(xy, D, t, n=2):
    """要素剛性行列 k(8,8) = Σ B^T D B detJ w t"""
    k = np.zeros((8, 8))
    for xi, eta, w in gauss_points(n):
        B, detJ = b_matrix(xy, xi, eta)
        k += B.T @ D @ B * detJ * w * t
    return k


def element_dofs(conn):
    """節点番号(4) → 自由度番号(8)。節点 i の x方向は 2i、y方向は 2i+1"""
    return np.array([[2 * i, 2 * i + 1] for i in conn]).ravel()


def assemble(nodes, elems, D, t, n=2):
    """全体剛性行列 K に、要素剛性を足し込む"""
    ndof = 2 * len(nodes)
    K = np.zeros((ndof, ndof))
    for conn in elems:
        dof = element_dofs(conn)
        K[np.ix_(dof, dof)] += element_stiffness(nodes[conn], D, t, n)
    return K


def solve(K, f, fixed):
    """拘束つきで K u = f を解く。fixed は {自由度番号: 決めた変位}"""
    u = np.zeros(len(f))
    known = np.array(sorted(fixed), dtype=int)
    u[known] = [fixed[i] for i in known]
    free = np.setdiff1d(np.arange(len(f)), known)
    rhs = f[free] - K[np.ix_(free, known)] @ u[known]
    u[free] = np.linalg.solve(K[np.ix_(free, free)], rhs)
    reaction = K @ u - f             # 拘束した所に出る反力
    return u, reaction


def strain_stress(nodes, elems, u, D, n=2):
    """積分点ごとの位置・ひずみ・応力。どれも (要素, 積分点, 成分)"""
    pos, eps, sig = [], [], []
    for conn in elems:
        ue = u[element_dofs(conn)]
        p_e, e_e, s_e = [], [], []
        for xi, eta, _ in gauss_points(n):
            N, _ = shape(xi, eta)
            B, _ = b_matrix(nodes[conn], xi, eta)
            e = B @ ue               # 変位 → ひずみ
            p_e.append(N @ nodes[conn])
            e_e.append(e)
            s_e.append(D @ e)        # ひずみ → 応力
        pos.append(p_e); eps.append(e_e); sig.append(s_e)
    return np.array(pos), np.array(eps), np.array(sig)


def internal_force(nodes, elems, sig, t, n=2):
    """応力から内力を作る f_int = Σ B^T σ detJ w t"""
    f = np.zeros(2 * len(nodes))
    for conn, s_e in zip(elems, sig):
        dof = element_dofs(conn)
        for (xi, eta, w), s in zip(gauss_points(n), s_e):
            B, detJ = b_matrix(nodes[conn], xi, eta)
            f[dof] += B.T @ s * detJ * w * t
    return f


def von_mises(s):
    """平面応力のミーゼス応力。s の最後の軸が (σx, σy, τxy)"""
    x, y, q = s[..., 0], s[..., 1], s[..., 2]
    return np.sqrt(x**2 - x * y + y**2 + 3 * q**2)


def rect_mesh(L, H, nx, ny):
    """長方形を nx×ny に分ける。節点は左下から右へ、下の段から上の段へ"""
    X, Y = np.meshgrid(np.linspace(0, L, nx + 1), np.linspace(0, H, ny + 1))
    nodes = np.column_stack([X.ravel(), Y.ravel()])
    elems = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            elems.append([a, a + 1, a + nx + 2, a + nx + 1])
    return nodes, np.array(elems)


def edge_load(nodes, x_edge, H, ny, total, direction=1):
    """右端の辺に一様に分けた力を、節点の力に直す（端の節点は半分）"""
    f = np.zeros(2 * len(nodes))
    idx = np.where(np.isclose(nodes[:, 0], x_edge))[0]
    for i in idx:
        half = 0.5 if (np.isclose(nodes[i, 1], 0) or np.isclose(nodes[i, 1], H)) else 1.0
        f[2 * i + direction] = total / ny * half
    return f
