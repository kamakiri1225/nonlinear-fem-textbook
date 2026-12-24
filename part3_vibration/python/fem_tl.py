"""大変形の要素（トータルラグランジュ法）。2次元4節点と、3次元8節点を同じ式で計算する"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import fem2d as fe

PAIR = {2: [(0, 0), (1, 1), (0, 1)], 3: [(0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (2, 0)]}
G = 1 / np.sqrt(3)


def d_solid(E, nu):
    """立体の D行列(6,6)。並びは xx, yy, zz, xy, yz, zx"""
    lam, mu = E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))
    D = np.diag([2 * mu] * 3 + [mu] * 3); D[:3, :3] += lam
    return D


def shape_dn(dim):
    """2点積分の (形状関数, 自然座標での微分)。重みはすべて 1"""
    s = np.column_stack([fe.XI_NODE, fe.ETA_NODE])
    if dim == 3:
        s = np.vstack([np.column_stack([s, [-1] * 4]), np.column_stack([s, [1] * 4])])
    for q in s * G:
        a = (1 + s * q) / 2                                             # 各方向の 1次元の形状関数
        yield a.prod(1), np.array([s[:, i] / 2 * np.delete(a, i, 1).prod(1) for i in range(dim)])


class TL:
    """ひずみはグリーン・ラグランジュ E、応力は第2ピオラ・キルヒホッフ S = D E"""

    def __init__(self, nodes, elems, D, t=1.0, rho=0.0):
        n, self.dim = nodes.shape
        self.D, self.nd, self.nn = D, self.dim * n, elems.shape[1]
        nd = self.nn * self.dim
        self.dof = (elems[:, :, None] * self.dim + np.arange(self.dim)).reshape(len(elems), nd)
        self.I = np.repeat(self.dof, nd, 1).ravel(); self.J = np.tile(self.dof, (1, nd)).ravel()
        self.gp, m = [], np.zeros((len(elems), self.nn))
        tot = np.zeros(len(elems))
        for N, dN in shape_dn(self.dim):
            Jm = np.einsum("ia,eaj->eij", dN, nodes[elems])
            dV = np.linalg.det(Jm) * t
            self.gp.append((np.linalg.solve(Jm, np.broadcast_to(dN, (len(elems),) + dN.shape)), dV))
            m += rho * N**2 * dV[:, None]; tot += rho * dV
        m *= (tot / np.maximum(m.sum(1), 1e-300))[:, None]                # 集中質量
        self.mass = np.repeat(np.bincount(elems.ravel(), m.ravel(), n), self.dim)

    def __call__(self, u, tangent=True):
        """内力、接線剛性行列、ひずみエネルギー"""
        d, nd = self.dim, self.nn * self.dim
        ue = u[self.dof].reshape(-1, self.nn, d)
        f, k, W = np.zeros((len(ue), nd)), np.zeros((len(ue), nd, nd)), 0.0
        for dNdx, dV in self.gp:
            H = np.einsum("eai,eja->eij", ue, dNdx)                      # 変位の勾配 ∂u/∂X
            F = H + np.eye(d)
            E2 = H + H.transpose(0, 2, 1) + np.einsum("eki,ekj->eij", H, H)   # 2E = H + H^T + H^T H
            E = np.stack([E2[:, i, i] / 2 if i == j else E2[:, i, j] for i, j in PAIR[d]], 1)
            S = E @ self.D
            B = np.zeros((len(ue), len(PAIR[d]), nd))                    # 変位によって変わる B 行列
            for r, (i, j) in enumerate(PAIR[d]):
                for c in range(d):
                    B[:, r, c::d] = F[:, c, i, None] * dNdx[:, j]
                    if i != j:
                        B[:, r, c::d] += F[:, c, j, None] * dNdx[:, i]
            f += np.einsum("eki,ek,e->ei", B, S, dV)
            W += 0.5 * np.einsum("ek,ek,e->", S, E, dV)
            if tangent:
                k += np.einsum("eki,ekj->eij", B, np.einsum("kl,elj->ekj", self.D, B) * dV[:, None, None])   # 材料の剛性
                Sm = np.zeros((len(ue), d, d))
                for r, (i, j) in enumerate(PAIR[d]):
                    Sm[:, i, j] = Sm[:, j, i] = S[:, r]
                g = np.einsum("eia,eib->eab", dNdx, np.einsum("eij,ejb->eib", Sm, dNdx) * dV[:, None, None])  # 応力による剛性
                for c in range(d):
                    k[:, c::d, c::d] += g
        fi = np.bincount(self.dof.ravel(), f.ravel(), self.nd)
        return fi, (sp.csc_matrix((k.ravel(), (self.I, self.J)), (self.nd, self.nd)) if tangent else None), W


def newmark_nl(model, load, dt, n, free, alpha=0.0, beta=0.25, gamma=0.5, tol=1e-8):
    """M a + αM v + f_int(u) = f(t) を、時刻ごとにニュートン法で解く"""
    m = model.mass
    u, v, a = np.zeros(model.nd), np.zeros(model.nd), np.zeros(model.nd)
    a[free] = load(0.0)[free] / m[free]
    a1 = 1 / (beta * dt**2); Mf = sp.diags(m[free])
    log = dict(t=[0.0], u=[u.copy()], W=[0.0], T=[0.0], P=[0.0], it=[0])
    for i in range(1, n + 1):
        up, vp = u + dt * v + dt**2 * (0.5 - beta) * a, v + dt * (1 - gamma) * a
        f, f0, u0, x = load(i * dt), load((i - 1) * dt), u, u.copy()
        for it in range(1, 30):
            fi, KT, W = model(x)
            an = a1 * (x - up)
            vn = vp + gamma * dt * an
            R = (f - fi - m * (an + alpha * vn))[free]                   # 残差：外力 - 内力 - 慣性力 - 減衰力
            if it > 1 and np.linalg.norm(R) < tol * max(np.linalg.norm((m * an)[free]), np.linalg.norm(f), 1e-30):
                break
            x = x.copy(); x[free] += spl.spsolve(KT[free][:, free] + (a1 + alpha * gamma * dt * a1) * Mf, R)
        else:
            raise RuntimeError(f"ニュートン法が収束しない：step {i}")
        u, a, v = x, an, vn
        for k, val in zip(("t", "u", "W", "T", "P", "it"),
                          (i * dt, u.copy(), W, 0.5 * (m * v) @ v, log["P"][-1] + 0.5 * (f + f0) @ (u - u0), it - 1)):
            log[k].append(val)
    return {k: np.array(x) for k, x in log.items()}
