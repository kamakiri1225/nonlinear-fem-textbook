"""接触（微小変形）：節点が面を突き抜けない条件。ラグランジュ乗数法とペナルティ法、クーロン摩擦"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import fem_ep as ep


def stiffness(N, E, Em, nu, bbar=False):
    """線形弾性の剛性行列"""
    return ep.Solid(N, E, ep.J2(Em, nu, 1e30), bbar)(np.zeros(N.size))[1]


def project(x, X):
    """点 x を 4 節点の面 X に投影する。返すのは形状関数、すき間、法線"""
    s, t = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1]); a = np.zeros(2)
    for _ in range(20):
        N = (1 + s*a[0]) * (1 + t*a[1]) / 4; d1, d2 = (s * (1 + t*a[1]) / 4) @ X, (t * (1 + s*a[0]) / 4) @ X
        r = x - N @ X; A = np.array([[d1 @ d1, d1 @ d2], [d1 @ d2, d2 @ d2]]); da = np.linalg.solve(A, [r @ d1, r @ d2]); a = a + da
        if abs(da).max() < 1e-12: break
    n = np.cross(d1, d2); n /= np.linalg.norm(n); N = (1 + s*a[0]) * (1 + t*a[1]) / 4
    return N, (x - N @ X) @ n, n, abs(a).max() < 1.01


class Contact:
    """slave：節点の番号、master：面（4 節点、外向き）。すき間 g = g0 + Cn u"""

    def __init__(self, N, slave, master, tdir=None):
        self.slave, nd = np.asarray(slave), N.size
        C, T, self.g0, self.n = sp.lil_matrix((len(slave), nd)), sp.lil_matrix((len(slave), nd)), np.full(len(slave), 1e30), np.zeros((len(slave), 3))
        mid, size = N[master].mean(1), np.linalg.norm(N[master[:, 0]] - N[master[:, 2]], axis=1).max()
        for i, s in enumerate(slave):
            near = np.where(np.linalg.norm(mid - N[s], axis=1) < 1.5 * size)[0]
            hit = [(m, *h) for m in near for h in [project(N[s], N[master[m]])] if h[3 - 0]]
            if not hit: continue
            m, w, g, n, _ = min(hit, key=lambda h: abs(h[2]))
            n = np.mean([h[3] for h in hit if abs(h[2] - g) < 1e-6 * size], 0); n /= np.linalg.norm(n)   # 面の境目では、法線を平均する
            self.g0[i], self.n[i] = g, n
            for M, v in ((C, n), (T, tdir if tdir is not None else np.zeros(3))):
                for k in range(3):
                    M[i, 3*s + k] += v[k]
                    for q in range(4): M[i, 3*master[m][q] + k] -= w[q] * v[k]
        self.C, self.T = C.tocsr(), T.tocsr()


def solve(K, f, free, ct, u0=None, method="lagrange", eps=None, act=None, maxit=60):
    """摩擦なし。当たっている節点の組を、変わらなくなるまで入れ替える。返すのは変位、接触力、反復の回数"""
    u = np.zeros(K.shape[0]) if u0 is None else u0.copy(); act = ct.g0 <= 0 if act is None else act.copy()
    Kf, b0 = K[free][:, free], (f - K @ u)[free]; fixed = u.copy()
    for it in range(1, maxit + 1):
        a = np.where(act)[0]; C = ct.C[a]; Cf = C[:, free]; g = ct.g0[a] + C @ fixed
        if method == "lagrange":                                        # [K -C^T; C 0] を解く
            A = sp.bmat([[Kf, -Cf.T], [Cf, None]], "csc") if len(a) else Kf.tocsc()
            x = spl.spsolve(A, np.r_[b0, -g]); du, lam = x[:len(free)], x[len(free):]
        else:                                                           # 突き抜けた量 × eps の力で押し返す
            du = spl.spsolve((Kf + eps * Cf.T @ Cf).tocsc(), b0 - eps * Cf.T @ g); lam = -eps * (g + Cf @ du)
        u = fixed.copy(); u[free] += du
        p = np.zeros(len(act)); p[a] = lam
        new = np.where(act, p > 0, ct.g0 + ct.C @ u < -1e-12)           # 引っ張る節点は離し、突き抜けた節点は当てる
        if (new == act).all(): return u, p, it
        act = new
    raise RuntimeError("当たる節点の組が決まらない")


def friction(K, f, free, ct, u0, upre, st, mu, maxit=80):
    """摩擦あり、1 荷重段階。upre：動かす変位を入れた出発点、st：前の段階の状態（0 離れ、1 くっつき、±2 すべり）"""
    s = st.copy(); Kf, n = K[free][:, free], len(free); du = upre - u0
    for it in range(1, maxit + 1):
        a, k = np.where(s != 0)[0], np.where(s == 1)[0]; pos = {q: i for i, q in enumerate(a)}
        C, T = ct.C[a], ct.T[k]; sg = np.array([np.sign(s[q]) if abs(s[q]) == 2 else 0 for q in a])
        Ts = sp.diags(-sg * mu) @ ct.T[a]                               # すべる節点：力の大きさは μ × 押す力、向きは動きの逆
        A = sp.bmat([[Kf, -(C + Ts)[:, free].T, -T[:, free].T], [C[:, free], None, None], [T[:, free], None, None]], "csc") if len(a) else Kf.tocsc()
        r = np.r_[(f - K @ upre)[free], -(ct.g0[a] + C @ upre), -(T @ du)]
        x = spl.spsolve(A, r); u = upre.copy(); u[free] += x[:n]; p, q = np.zeros(len(s)), np.zeros(len(s))
        p[a] = x[n:n + len(a)]; q[k] = x[n + len(a):]; q[a] += -sg * mu * p[a]
        v = ct.T @ (u - u0); new = s.copy()
        for i in range(len(s)):
            if s[i] == 0:                                               # 当たり直した点は、動いた向きのすべりから始める
                if ct.g0[i] + ct.C[i].dot(u)[0] < -1e-12: new[i] = 2 * int(np.sign(v[i])) or 1
            elif p[i] < 0: new[i] = 0
            elif s[i] == 1 and abs(q[i]) > mu * p[i] * (1 + 1e-9): new[i] = -2 * int(np.sign(q[i]))
            elif abs(s[i]) == 2 and v[i] * np.sign(s[i]) < -1e-15: new[i] = 1
        if (new == s).all(): return u, p, q, s, it
        if it > 8:                                                      # 行ったり来たりするときは、いちばん外れた 1 点だけ替える
            bad = np.where(new != s)[0]; w = np.where(abs(s) == 2, abs(v) * abs(K.diagonal()).max(), np.maximum(abs(q) - mu * p, -p))
            j = bad[np.argmax(w[bad])]; keep = s.copy(); keep[j] = new[j]; new = keep
        s = new
    raise RuntimeError("くっつきとすべりの組が決まらない")
