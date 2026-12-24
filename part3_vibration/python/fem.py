"""立体の有限要素法の部品（第2部と同じもの。第3部では温度の代わりに質量を使う）。単位は m, kg, s, N

熱伝導:  C dT/dt + (Kc + H) T = Q      1 節点に温度 1 つ
熱応力:  K u = f + ∫ B^T D ε_th dV      1 節点に変位 2 つか 3 つ
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

SIGN = {2: np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float),
        3: np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float)}


def shape(p):
    """自然座標 p での形状関数 N と微分 dN/dξ"""
    s = SIGN[len(p)]; f = (1 + s * p) / 2
    N = f.prod(1)
    dN = np.array([s[:, i] / 2 * np.delete(f, i, 1).prod(1) for i in range(len(p))])
    return N, dN


def gauss(dim):
    """各方向 2 点のガウス積分（ξ がいちばん先に進む順）。重みはすべて 1"""
    g = np.array([-1, 1]) / np.sqrt(3)
    return np.stack([a.ravel(order="F") for a in np.meshgrid(*[g] * dim, indexing="ij")], 1)


def grad(xe, p):
    """全要素の dN/dx(要素, 方向, 節点) と det J"""
    N, dN = shape(p)
    J = np.einsum("in,enj->eij", dN, xe)
    return N, np.linalg.solve(J, np.broadcast_to(dN, (len(xe), *dN.shape))), np.linalg.det(J)


def assemble(conn, ke, n):
    """要素行列 ke(要素, m, m) を全体へ足し込む"""
    m = conn.shape[1]
    return sp.csr_matrix((ke.ravel(), (np.repeat(conn, m, 1).ravel(), np.tile(conn, (1, m)).ravel())), (n, n))


def add(conn, fe, n):
    f = np.zeros(n); np.add.at(f, conn, fe); return f


# ---- 熱伝導 ----
def conduction(nodes, elems, k, t=1.0, T=None):
    """Kc = Σ B^T k B detJ。k は数、要素ごとの配列、または温度の関数 k(T)"""
    xe = nodes[elems]; ke = 0
    for p in gauss(nodes.shape[1]):
        N, B, dJ = grad(xe, p)
        kk = k(T[elems] @ N) if callable(k) else k
        ke = ke + np.einsum("ein,eim,e->enm", B, B, dJ * kk * t)
    return assemble(elems, ke, len(nodes))


def capacity(nodes, elems, rho_c, t=1.0):
    """集中熱容量（対角だけの配列）。∫N² の比で節点へ配り、要素の熱容量の合計は変えない"""
    d = vol = 0
    for p in gauss(nodes.shape[1]):
        N, _, dJ = grad(nodes[elems], p); d = d + dJ[:, None] * N**2; vol = vol + dJ
    return add(elems, d / d.sum(1, keepdims=True) * (vol * rho_c * t)[:, None], len(nodes))


def face_mass(nodes, fn, t=1.0):
    """面の上の ∫ N^T N dA。平らな四角（または線）の面で使う"""
    x = nodes[fn]
    if fn.shape[1] == 2:
        A = np.linalg.norm(x[:, 1] - x[:, 0], axis=1) * t
        m = np.array([[2, 1], [1, 2]]) / 6
    else:
        A = np.linalg.norm(np.cross(x[:, 2] - x[:, 0], x[:, 3] - x[:, 1]), axis=1) / 2
        m = np.array([[4, 2, 1, 2], [2, 4, 2, 1], [1, 2, 4, 2], [2, 1, 2, 4]]) / 36
    return A, m


def film(nodes, fn, h, Tinf, t=1.0):
    """熱伝達 q = h (T - Tinf) の行列 H とベクトル"""
    A, m = face_mass(nodes, fn, t); n = len(nodes)
    return assemble(fn, (A * h)[:, None, None] * m, n), add(fn, (A * h * Tinf)[:, None] * m.sum(1), n)


def flux(nodes, fn, q, t=1.0):
    """面から入る熱 q [W/m²]"""
    A, m = face_mass(nodes, fn, t)
    return add(fn, (A * q)[:, None] * m.sum(1), len(nodes))


def solve(K, f, fixed=None):
    """K x = f。fixed は {番号: 値}"""
    x = np.zeros(len(f)); c = np.array(sorted(fixed or {}), int)
    if len(c):
        x[c] = [fixed[i] for i in c]
    a = np.setdiff1d(np.arange(len(f)), c); K = sp.csr_matrix(K)
    x[a] = spl.spsolve(K[a][:, a].tocsc(), f[a] - K[a][:, c] @ x[c])
    return x


def transient(C, K, f, T0, dt, n, theta=1.0, fixed=None, every=1):
    """C dT/dt + K T = f(t) を θ 法で解く。theta 0:陽解法 0.5:クランク・ニコルソン 1:後退オイラー"""
    f = f if callable(f) else (lambda t, f=f: f)
    fx = np.array(sorted(fixed or {}), int); a = np.setdiff1d(np.arange(len(T0)), fx)
    C, K = sp.diags(C), sp.csr_matrix(K); T = np.array(T0, float); out = [T.copy()]
    if len(fx):
        T[fx] = [fixed[i] for i in fx]
    A, B = (C / dt + theta * K).tocsr(), (C / dt - (1 - theta) * K).tocsr()
    lu = spl.splu(A[a][:, a].tocsc())
    for i in range(1, n + 1):
        r = B @ T + theta * f(i * dt) + (1 - theta) * f((i - 1) * dt)
        T[a] = lu.solve(r[a] - (A[a][:, fx] @ T[fx] if len(fx) else 0))
        if i % every == 0:
            out.append(T.copy())
    return np.array(out)


# ---- 熱応力 ----
def d_matrix(E, nu, kind="solid"):
    """D 行列と、熱ひずみを掛ける向き（平面ひずみは z 方向の分で 1+ν 倍）"""
    if kind == "plane_stress":
        return E / (1 - nu**2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]), np.array([1, 1, 0.])
    c = E / ((1 + nu) * (1 - 2 * nu)); g = (1 - 2 * nu) / 2
    if kind == "plane_strain":
        return c * np.array([[1 - nu, nu, 0], [nu, 1 - nu, 0], [0, 0, g]]), np.array([1 + nu, 1 + nu, 0])
    D = np.zeros((6, 6)); D[:3, :3] = nu; D[range(3), range(3)] = 1 - nu; D[range(3, 6), range(3, 6)] = g
    return c * D, np.array([1, 1, 1, 0, 0, 0.])


def b_matrix(dN):
    """ひずみと節点変位をつなぐ B。順番は x, y, xy ／ x, y, z, xy, yz, zx"""
    ne, dim, nn = dN.shape; B = np.zeros((ne, 3 if dim == 2 else 6, nn * dim))
    for i in range(dim):
        B[:, i, i::dim] = dN[:, i]
    for r, (i, j) in enumerate(((0, 1),) if dim == 2 else ((0, 1), (1, 2), (2, 0)), dim):
        B[:, r, i::dim] = dN[:, j]; B[:, r, j::dim] = dN[:, i]
    return B


class Elastic:
    """弾性体。D と α は要素ごとに変えられる（mats = [(E, ν, α), ...]、mid = 要素の材料番号）"""

    def __init__(self, nodes, elems, mats, mid=None, kind="solid", t=1.0, ic=False):
        self.nodes, self.elems, self.dim = nodes, elems, nodes.shape[1]
        mid = np.zeros(len(elems), int) if mid is None else mid
        Ds = [d_matrix(E, nu, kind) for E, nu, _ in mats]
        self.D = np.array([d[0] for d in Ds])[mid]
        self.m = np.array([d[1] * a for d, (_, _, a) in zip(Ds, mats)])[mid]      # 1 ℃ あたりの熱ひずみ
        self.kind, self.mats, self.mid = kind, mats, mid
        self.conn = (elems[:, :, None] * self.dim + np.arange(self.dim)).reshape(len(elems), -1)
        self.n = nodes.size; self.gp = []; xe = nodes[elems]
        ke = 0; nd = self.conn.shape[1]
        if ic:                                                                    # 非適合モード（曲げを硬くしすぎない）
            J0 = np.einsum("in,enj->eij", shape(np.zeros(self.dim))[1], xe); dJ0 = np.linalg.det(J0)
        for p in gauss(self.dim):
            N, dN, dJ = grad(xe, p); w = dJ * t
            if ic:
                dI = np.linalg.solve(J0, np.broadcast_to(np.diag(-2 * p), (len(xe), self.dim, self.dim)))
                dN = np.concatenate([dN, dI * (dJ0 / dJ)[:, None, None]], 2)
            B = b_matrix(dN); self.gp.append((N, B, w))
            ke = ke + np.einsum("eia,eij,ejb,e->eab", B, self.D, B, w, optimize=True)
        self.cond = None
        if ic:
            self.cond = np.linalg.solve(ke[:, nd:, nd:], ke[:, nd:, :nd]), np.linalg.inv(ke[:, nd:, nd:])
            ke = ke[:, :nd, :nd] - ke[:, :nd, nd:] @ self.cond[0]
        self.K = assemble(self.conn, ke, self.n)

    def thermal(self, dT):
        """温度の変化 dT（節点）が作る等価な力。内部の自由度の分も消去する"""
        fe = 0
        for N, B, w in self.gp:
            fe = fe + np.einsum("eia,eij,ej,e->ea", B, self.D, self.m, w * (dT[self.elems] @ N), optimize=True)
        nd = self.conn.shape[1]; self.fi = None
        if self.cond:
            self.fi = fe[:, nd:]; fe = fe[:, :nd] - np.einsum("eia,ei->ea", self.cond[0], self.fi)
        return add(self.conn, fe, self.n)

    def solve(self, f, fixed):
        return solve(self.K, f, fixed).reshape(-1, self.dim)

    def stress(self, u, dT):
        """積分点の応力 (要素, 積分点, 成分)。平面ひずみは σz も最後に足す"""
        ue = u.ravel()[self.conn]
        if self.cond:
            ue = np.concatenate([ue, np.einsum("eij,ej->ei", self.cond[1], self.fi) - np.einsum("eij,ej->ei", self.cond[0], ue)], 1)
        out = []
        for N, B, w in self.gp:
            th = dT[self.elems] @ N
            s = np.einsum("eij,ej->ei", self.D, np.einsum("eia,ea->ei", B, ue) - self.m * th[:, None])
            if self.kind == "plane_strain":
                E, nu, a = np.array(self.mats)[self.mid].T
                s = np.column_stack([s, nu * (s[:, 0] + s[:, 1]) - E * a * th])
            out.append(s)
        return np.array(out).swapaxes(0, 1)


def to_nodes(elems, val, n):
    """積分点の値を、要素で平均してから節点で平均する（図を描くため）"""
    v = val.mean(1); c = np.bincount(elems.ravel(), minlength=n)
    return np.stack([np.bincount(elems.ravel(), np.repeat(v[:, i], elems.shape[1]), n) / c for i in range(v.shape[1])], 1)
