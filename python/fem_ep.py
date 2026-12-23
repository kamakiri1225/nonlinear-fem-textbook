"""弾塑性の 8 節点立体要素（微小ひずみ、ミーゼス、等方硬化と移動硬化）と、ニュートン・ラフソン法"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from fem_tl import shape_dn, G
import fem2d as fe

ONE = np.array([1., 1, 1, 0, 0, 0])                    # 並びは xx, yy, zz, xy, yz, zx（せん断ひずみは工学ひずみ）
SH = np.array([1., 1, 1, 2, 2, 2])                     # 応力どうしの内積で、せん断を 2 回数える
IDEV = np.diag([1, 1, 1, .5, .5, .5]) - np.outer(ONE, ONE) / 3


def mises(s):
    d = s - s[..., :3].mean(-1, keepdims=True) * ONE
    return np.sqrt(1.5 * (d**2 * SH).sum(-1))


class J2:
    """ミーゼスの降伏条件。sy：降伏応力、H：等方硬化係数、Hk：移動硬化係数"""

    def __init__(self, E, nu, sy, H=0.0, Hk=0.0):
        self.mu, self.K, self.sy, self.H, self.Hk = E / (2 * (1 + nu)), E / (3 * (1 - 2 * nu)), sy, H, Hk

    def start(self, shape):
        """塑性ひずみ、相当塑性ひずみ、背応力"""
        return np.zeros(shape + (6,)), np.zeros(shape), np.zeros(shape + (6,))

    def __call__(self, eps, state, consistent=True):
        """ひずみと前の状態から、応力、接線、新しい状態を返す（ラジアルリターン）"""
        mu, K = self.mu, self.K
        ep, p, beta = state
        e = eps - ep                                                    # 塑性が進まないとしたときの弾性ひずみ
        s = 2 * mu * e @ IDEV                                           # 試しの偏差応力
        xi = s - beta
        q = np.sqrt(1.5 * (xi**2 * SH).sum(-1))
        f = q - (self.sy + self.H * p)
        pl = f > 1e-10 * self.sy
        h = 3 * mu + self.H + self.Hk
        dp = np.where(pl, f / h, 0.0)                                   # 相当塑性ひずみの増分
        qq = np.where(q > 0, q, 1.0)
        n = np.sqrt(1.5) * xi / qq[..., None]                           # 戻す向き（長さ 1）
        sig = s - np.sqrt(6) * mu * dp[..., None] * n + K * (e[..., :3].sum(-1, keepdims=True)) * ONE
        r = dp / qq if consistent else 0 * dp                           # 0 にすると「連続体の接線」
        D = (K * np.outer(ONE, ONE) + 2 * mu * (1 - 3 * mu * r)[..., None, None] * IDEV
             + 6 * mu**2 * np.where(pl, r - 1 / h, 0)[..., None, None] * n[..., None] * n[..., None, :])
        g = np.sqrt(1.5) * dp[..., None] * n
        return sig, D, (ep + g * SH, p + dp, beta + 2 / 3 * self.Hk * g)


class Solid:
    def __init__(self, nodes, elems, mat, bbar=True):
        self.mat, self.nd, ne = mat, nodes.size, len(elems)
        self.dof = (elems[:, :, None] * 3 + np.arange(3)).reshape(ne, 24)
        self.I = np.repeat(self.dof, 24, 1).ravel(); self.J = np.tile(self.dof, (1, 24)).ravel()
        s = np.column_stack([np.tile(np.column_stack([fe.XI_NODE, fe.ETA_NODE]), (2, 1)), np.repeat([-1, 1], 4)])
        grad = lambda dN: (lambda Jm: (np.linalg.solve(Jm, np.broadcast_to(dN, (ne, 3, 8))), np.linalg.det(Jm)))(np.einsum("ia,eaj->eij", dN, nodes[elems]))
        g0 = grad(s.T / 8)[0]                                           # 要素の中心での微分（B-bar 用）
        self.B, self.dV = np.zeros((ne, 8, 6, 24)), np.zeros((ne, 8))
        for q, (_, dN) in enumerate(shape_dn(3)):
            g, self.dV[:, q] = grad(dN)
            B = self.B[:, q]
            for c in range(3):
                B[:, c, c::3] = g[:, c]
            for r, (i, j) in ((3, (0, 1)), (4, (1, 2)), (5, (2, 0))):
                B[:, r, i::3] = g[:, j]; B[:, r, j::3] = g[:, i]
            if bbar:                                                    # 体積ひずみだけ、中心の値に替える
                for c in range(3):
                    B[:, :3, c::3] += ((g0[:, c] - g[:, c]) / 3)[:, None]
        self.state = mat.start((ne, 8)); self.sig = np.zeros((ne, 8, 6))

    def __call__(self, u, consistent=True):
        eps = np.einsum("eqij,ej->eqi", self.B, u[self.dof])
        sig, D, new = self.mat(eps, self.state, consistent)
        f = np.bincount(self.dof.ravel(), np.einsum("eqij,eqi,eq->ej", self.B, sig, self.dV).ravel(), self.nd)
        k = np.einsum("eqki,eqkj->eij", self.B, np.einsum("eqkl,eqlj->eqkj", D, self.B) * self.dV[..., None, None])
        return f, sp.csc_matrix((k.ravel(), (self.I, self.J)), (self.nd, self.nd)), sig, new


def newton(model, u, f, free, tol=1e-9, consistent=True, maxit=40, du0=None):
    """1 荷重段階を解く。du0 は拘束した自由度に与える変位の増分。返すのは変位、反力、残差の履歴"""
    hist, u = [], u.copy()
    f_old, K, *_ = model(u, consistent)
    b = (f - f_old)[free]
    if du0 is not None:
        b = b - (K @ du0)[free]; u += du0
    for _ in range(maxit):
        u[free] += spl.spsolve(K[free][:, free], b)
        fi, K, sig, new = model(u, consistent)
        b = (f - fi)[free]
        hist.append(np.linalg.norm(b) / max(np.linalg.norm(f), np.linalg.norm(fi), 1e-30))
        if hist[-1] < tol:
            model.state, model.sig = new, sig                           # 収束してから、塑性の状態を確定する
            return u, fi - f, hist
    raise RuntimeError("収束しない：最後の残差 %.2e" % hist[-1])


def nodal(model, elems, v, n):
    """積分点の値を、8 点から節点へ延ばして平均する"""
    s = np.column_stack([np.tile(np.column_stack([fe.XI_NODE, fe.ETA_NODE]), (2, 1)), np.repeat([-1, 1], 4)])
    A = np.linalg.inv(np.array([N for N, _ in shape_dn(3)]))            # 節点の値 → 積分点の値、の逆
    a = np.einsum("nq,eq...->en...", A, v)
    a = a.reshape(-1, *v.shape[2:]); c = np.bincount(elems.ravel(), minlength=n)
    out = np.zeros((n,) + v.shape[2:]); np.add.at(out, elems.ravel(), a)
    return out / c.reshape((-1,) + (1,) * (v.ndim - 2))
