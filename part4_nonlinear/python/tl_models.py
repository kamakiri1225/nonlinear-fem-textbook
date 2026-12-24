"""第3部 第3章の計算モデル：鋼の片持ちはり（長さ100、高さ10、幅20 mm）と、両端を固定した薄いはり"""
import numpy as np
import scipy.sparse as sp
import fem2d as fe, fem_common as fc, fem_dyn as dy

E, nu, RHO = 205000.0, 0.3, 7.85e-9          # MPa, -, t/mm³（mm・N・s にそろえると、質量は トン）


class Beam:
    def __init__(self, L=100.0, H=10.0, W=20.0, nx=80, ny=8, fix="left", lumped=True):
        self.L, self.H, self.W = L, H, W
        self.nodes, self.elems = fe.rect_mesh(L, H, nx, ny)
        n = len(self.nodes)
        self.D = fe.d_matrix(E, nu)
        self.ke = [fe.element_stiffness(self.nodes[c], self.D, W) for c in self.elems]
        self.me = [dy.element_mass(self.nodes[c], RHO, W, lumped) for c in self.elems]
        self.Kall, self.Mall = fc.assemble(self.elems, self.ke, n, 2), fc.assemble(self.elems, self.me, n, 2)
        x = self.nodes[:, 0]
        on = {"left": x == 0, "both": (x == 0) | (x == L), "none": x < -1}[fix]
        self.fixed = np.where(on)[0]
        self.free = np.setdiff1d(np.arange(2 * n), np.r_[2 * self.fixed, 2 * self.fixed + 1])
        self.K, self.M = self.Kall[self.free][:, self.free], self.Mall[self.free][:, self.free]

    def node(self, x, y):
        return int(np.argmin(np.hypot(self.nodes[:, 0] - x, self.nodes[:, 1] - y)))

    def load(self, x, total):
        """x の断面に、下向きの力を一様に分ける（全自由度）"""
        f = np.zeros(2 * len(self.nodes))
        idx = np.where(np.isclose(self.nodes[:, 0], x))[0]
        w = np.ones(len(idx)); w[[0, -1]] = .5
        f[2 * idx + 1] = -total * w / w.sum()
        return f

    def full(self, q):
        """拘束を除いたベクトルを、全自由度に戻す"""
        a = np.zeros(q.shape[:-1] + (2 * len(self.nodes),), q.dtype)
        a[..., self.free] = q
        return a

    def at(self, x, y):
        """拘束を除いた自由度の中での、点 (x, y) の上下方向の番号"""
        return int(np.where(self.free == 2 * self.node(x, y) + 1)[0][0])


def euler_freq(L, H, fix="left", n=3):
    """細いはりの理論の固有振動数 [Hz]"""
    bl = {"left": [1.87510407, 4.69409113, 7.85475744], "both": [4.73004074, 7.85320462, 10.9956078]}[fix][:n]
    return np.array(bl)**2 / (2 * np.pi * L**2) * np.sqrt(E * H**2 / 12 / RHO)


half_sine = lambda T: (lambda t: np.sin(np.pi * t / T) if t < T else 0.0)
ramp = lambda T: (lambda t: min(t / T, 1.0))
