"""第5部の共通の問題：バーナーで一部を熱した鋼の丸棒（直径 10 mm）。単位は m、s、W、℃"""
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; TA, SIG = 20., 5.670374e-8
KC, RC, D = 50., 7850. * 480., .01                       # 熱伝導率、密度×比熱、直径


class Rod:
    """u(次) = A⁻¹ (c u + g - 放射)。熱伝導と空気への熱伝達は後退オイラー、放射は今の温度で計算する"""
    def __init__(s, L=.3, n=31, h=10., eps=0., dt=10.):
        s.L, s.n, s.h, s.eps, s.dt = L, n, h, eps, dt; s.x = np.linspace(0, L, n); dx = L / (n - 1); a = np.pi * D**2 / 4
        w = np.full(n, dx); w[[0, -1]] /= 2; s.c = RC * a * w / dt; s.p = np.pi * D * w; k = KC * a / dx
        K = np.diag(np.r_[k, np.full(n - 2, 2 * k), k]) - np.diag(np.full(n - 1, k), 1) - np.diag(np.full(n - 1, k), -1)
        s.Ai = np.linalg.inv(np.diag(s.c + h * s.p) + K); s.g = h * s.p * TA; s.M = s.Ai * s.c; s.f = s.Ai @ s.g       # 放射がなければ u(次) = M u + f

    def rad(s, u): return s.eps * SIG * s.p * ((u.T + 273.15)**4 - (TA + 273.15)**4)
    def step(s, u):
        """1 刻み進める。u は (n,) か (n, 本数)"""
        return s.Ai @ (s.c * u.T + s.g - s.rad(u)).T
    def jac(s, u):
        """step を u で微分した行列"""
        return s.Ai * (s.c - 4 * s.eps * SIG * s.p * (u + 273.15)**3)
    def run(s, u, m):
        o = [u]
        for _ in range(m): o.append(s.step(o[-1]))
        return np.array(o)


def hump(x, top=80., at=.2, w=.03): return TA + top * np.exp(-((x - at) / w)**2 / 2)
def gauss(x, sd, l): return sd**2 * np.exp(-(x[:, None] - x[None])**2 / (2 * l**2))        # 近い所ほど似た誤差になる共分散
def pick(x, pos): return np.array([abs(x - p).argmin() for p in pos])
rms = lambda e, ax=-1: np.sqrt((np.asarray(e)**2).mean(ax))
def save(ch, **k):
    folder = ROOT / "results" / ch
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(folder / "calc.npz", **k)
def load(ch): return np.load(ROOT / f"results/{ch}/calc.npz", allow_pickle=True)
