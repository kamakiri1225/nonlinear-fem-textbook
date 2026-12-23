"""7章：ゴム（超弾性）の立体要素。内力だけを式で書き、接線は複素数の刻みで求める"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from fem_tl import shape_dn

I3 = np.eye(3)


def pk2(F, c10, c01, K):
    """変形勾配 F → 第2ピオラ・キルヒホッフ応力 S。ムーニー・リブリン（c01 = 0 ならネオフック）"""
    C = np.einsum("...ki,...kj->...ij", F, F)
    J = det3(F); Ci = np.linalg.inv(C)
    I1 = np.trace(C, axis1=-2, axis2=-1); I2 = (I1**2 - np.einsum("...ij,...ji->...", C, C)) / 2
    J, I1, I2 = (a[..., None, None] for a in (J, I1, I2))
    return (2 * c10 * J**(-2/3) * (I3 - I1 / 3 * Ci)                    # 形の変化（I1）
            + 2 * c01 * J**(-4/3) * (I1 * I3 - C - 2 / 3 * I2 * Ci)     # 形の変化（I2）
            + K * (J - 1) * J * Ci)                                     # 体積の変化


def det3(F):
    return np.einsum("...i,...i->...", F[..., 0, :], np.cross(F[..., 1, :], F[..., 2, :]))


class Hyper:
    """8 節点要素。fbar=True なら、体積の変化を要素の中で平均する（F-bar 法）"""

    def __init__(self, nodes, elems, c10, c01, K, fbar=True):
        self.mat, self.fbar, self.nd = (c10, c01, K), fbar, nodes.size
        self.dof = (elems[:, :, None] * 3 + np.arange(3)).reshape(len(elems), 24)
        self.I, self.J = np.repeat(self.dof, 24, 1).ravel(), np.tile(self.dof, (1, 24)).ravel()
        g, w = [], []
        for _, dN in shape_dn(3):
            Jm = np.einsum("ia,eaj->eij", dN, nodes[elems]); w.append(np.linalg.det(Jm))
            g.append(np.linalg.solve(Jm, np.broadcast_to(dN, (len(elems), 3, 8))))
        self.dN, self.w = np.stack(g, 1), np.stack(w, 1)                # (要素, 積分点, 3, 8)、体積

    def force(self, ue):
        """要素の節点力 (要素, 8, 3) と、積分点の F"""
        F = I3 + np.einsum("eai,eqja->eqij", ue, self.dN)
        J, w = det3(F), self.w
        if not self.fbar:
            P = F @ pk2(F, *self.mat)
            return np.einsum("eqij,eqja,eq->eai", P, self.dN, w), F
        Jm = (J * w).sum(1) / w.sum(1)                                  # 要素で平均した体積の変化
        r = (Jm[:, None] / J)**(1/3); Fb = r[..., None, None] * F
        P = Fb @ pk2(Fb, *self.mat)
        g = np.einsum("eqji,eqja->eqai", np.linalg.inv(F), self.dN)     # 変形後の座標での微分 ∂N/∂x
        gm = np.einsum("eq,eqai->eai", J * w, g) / (Jm * w.sum(1))[:, None, None]
        pf = np.einsum("eqij,eqij->eq", P, F) / 3
        f = np.einsum("eqij,eqja->eqai", P, self.dN) + pf[..., None, None] * (gm[:, None] - g)
        return np.einsum("eqai,eq->eai", f, w * r), Fb

    def __call__(self, u, tangent=True):
        ue = u[self.dof].reshape(-1, 8, 3); f, self.F = self.force(ue)
        fi = np.bincount(self.dof.ravel(), f.ravel(), self.nd)
        if not tangent: return fi, None
        k, h = np.zeros((len(ue), 24, 24)), 1e-30
        for c in range(24):                                             # c 番目の自由度だけを、虚数の向きに h 動かす
            z = ue.astype(complex); z[:, c // 3, c % 3] += 1j * h
            k[:, :, c] = self.force(z)[0].imag.reshape(-1, 24) / h
        return fi, sp.csc_matrix((k.ravel(), (self.I, self.J)), (self.nd, self.nd))

    def cauchy(self):
        """積分点の真応力（コーシー応力）(要素, 積分点, 3, 3)"""
        F = self.F; return F @ pk2(F, *self.mat) @ F.swapaxes(-1, -2) / det3(F)[..., None, None]


def newton(mo, u, free, du, tol=1e-9, maxit=30):
    """動かす変位の増分 du を与えて、つり合わせる。返すのは変位、節点力、残差の履歴"""
    f, K = mo(u); hist = []
    x = u + du; x[free] = u[free] + spl.spsolve(K[free][:, free], -(f + K @ du)[free])         # 1 回目は、接線で全体の動きを予測する
    for _ in range(maxit):
        f, K = mo(x); hist.append(np.linalg.norm(f[free]) / max(np.linalg.norm(f), 1e-30))
        if not np.isfinite(hist[-1]) or hist[-1] > 1e6: break
        if hist[-1] < tol: return x, f, hist
        x = x.copy(); x[free] -= spl.spsolve(K[free][:, free], f[free])
    raise RuntimeError(f"収束しない {hist[-3:]}")
