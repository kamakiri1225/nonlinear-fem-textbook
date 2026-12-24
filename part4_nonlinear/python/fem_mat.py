"""第2章の材料：折れ線の硬化、粘弾性、クリープ。どれも fem_ep.Solid に渡して使う"""
import numpy as np
from fem_ep import J2, SH, ONE, IDEV


class J2Table(J2):
    """折れ線の硬化。tab は (相当塑性ひずみ, 降伏応力) の組"""

    def __init__(self, E, nu, tab):
        super().__init__(E, nu, tab[0][1])
        self.p, self.y = np.array(tab, float).T
        self.h = np.diff(self.y) / np.diff(self.p)

    def __call__(self, eps, state, consistent=True):
        mu, (ep, p, beta) = self.mu, state
        e = eps - ep; s = 2 * mu * e @ IDEV
        q = np.sqrt(1.5 * (s**2 * SH).sum(-1))
        seg = lambda x: np.clip(np.searchsorted(self.p, x, "right") - 1, 0, len(self.h) - 1)
        yld = lambda x: self.y[seg(x)] + self.h[seg(x)] * (x - self.p[seg(x)])
        pl = q - yld(p) > 1e-10 * self.sy
        x = p.copy()                                                    # 新しい相当塑性ひずみ：q - 3μ(x-p) = 降伏応力(x)
        for _ in range(len(self.p) + 2):                                # どの折れ線に乗るかを探す
            k = seg(x)
            x = np.where(pl, (q + 3 * mu * p - self.y[k] + self.h[k] * self.p[k]) / (3 * mu + self.h[k]), p)
            x = np.maximum(x, p)
        dp, H = x - p, self.h[seg(x)]
        qq = np.where(q > 0, q, 1.0); n = np.sqrt(1.5) * s / qq[..., None]; r = dp / qq
        sig = s - np.sqrt(6) * mu * dp[..., None] * n + self.K * e[..., :3].sum(-1, keepdims=True) * ONE
        D = (self.K * np.outer(ONE, ONE) + 2 * mu * (1 - 3 * mu * r)[..., None, None] * IDEV
             + 6 * mu**2 * np.where(pl, r - 1 / (3 * mu + H), 0)[..., None, None] * n[..., None] * n[..., None, :])
        return sig, D, (ep + np.sqrt(1.5) * dp[..., None] * n * SH, x, beta)


class Prony:
    """粘弾性。せん断だけが時間とともに緩む。terms は (割合 g, 緩和時間 τ) の組。dt を入れてから解く"""

    def __init__(self, E, nu, terms):
        self.mu, self.K, self.terms, self.dt = E / (2 * (1 + nu)), E / (3 * (1 - 2 * nu)), terms, 0.0

    def start(self, shape):
        return np.zeros(shape + (6,)), *(np.zeros(shape + (6,)) for _ in self.terms)      # 前の偏差ひずみ、各項の粘性の応力

    def __call__(self, eps, state, consistent=True):
        e = eps @ IDEV; g0 = 1 - sum(g for g, _ in self.terms); s, fac, new = g0 * e, g0, [e]
        for (g, tau), h in zip(self.terms, state[1:]):
            x = self.dt / tau; a = (1 - np.exp(-x)) / x if x > 0 else 1.0
            h = np.exp(-x) * h + g * a * (e - state[0]); s = s + h; fac += g * a; new.append(h)
        D = self.K * np.outer(ONE, ONE) + 2 * self.mu * fac * IDEV
        return 2 * self.mu * s + self.K * eps[..., :3].sum(-1, keepdims=True) * ONE, np.broadcast_to(D, eps.shape + (6,)), tuple(new)


class Norton(J2):
    """クリープ：相当クリープひずみの速さ = A q^n。dt を入れてから解く"""

    def __init__(self, E, nu, A, n):
        super().__init__(E, nu, 0.0); self.A, self.n, self.dt = A, n, 0.0

    def __call__(self, eps, state, consistent=True):
        mu, a, n = self.mu, self.A * self.dt, self.n; ec, p, beta = state
        e = eps - ec; s = 2 * mu * e @ IDEV; q0 = np.sqrt(1.5 * (s**2 * SH).sum(-1)); d = np.zeros_like(q0)
        for _ in range(60):                                             # d = a (q0 - 3μ d)^n を解く（後退オイラー法）
            q = q0 - 3 * mu * d; f = a * q**n; df = n * a * q**(n - 1)
            c = (f - d) / (1 + 3 * mu * df); d = d + c
            if abs(c).max() <= 1e-14 * max(abs(d).max(), 1e-30): break
        q = q0 - 3 * mu * d; df = n * a * q**(n - 1)
        qq = np.where(q0 > 0, q0, 1.0); m = np.sqrt(1.5) * s / qq[..., None]; r = d / qq
        sig = s - np.sqrt(6) * mu * d[..., None] * m + self.K * e[..., :3].sum(-1, keepdims=True) * ONE
        D = (self.K * np.outer(ONE, ONE) + 2 * mu * (1 - 3 * mu * r)[..., None, None] * IDEV
             + 6 * mu**2 * (r - df / (1 + 3 * mu * df))[..., None, None] * m[..., None] * m[..., None, :])
        return sig, D, (ec + np.sqrt(1.5) * d[..., None] * m * SH, p + d, beta)
