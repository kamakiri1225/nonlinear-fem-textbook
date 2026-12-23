"""8章：荷重を決める、変位を決める、弧長法。モデルは fem_tl.TL など（mo(u) が内力と接線を返すもの）"""
import numpy as np
import scipy.sparse.linalg as spl


def load_step(mo, u, f, free, tol=1e-7, maxit=100):
    """荷重 f でつり合う変位を探す"""
    u = u.copy()
    for it in range(1, maxit + 1):
        fi, K = mo(u)[:2]; r = (f - fi)[free]
        if np.linalg.norm(r) < tol * np.linalg.norm(f): return u, it - 1
        u[free] += spl.spsolve(K[free][:, free], r)
    raise RuntimeError("収束しない")


def disp_step(mo, u, d, f0, free, c, tol=1e-7, maxit=50):
    """c 番の変位を d にする。荷重 = 倍率 × f0 の、倍率も未知数にする"""
    u, lam = u.copy(), None
    for it in range(1, maxit + 1):
        fi, K = mo(u)[:2]
        if lam is None: lam = fi @ f0 / (f0 @ f0)
        r = (lam * f0 - fi)[free]
        if it > 1 and np.linalg.norm(r) < tol * max(np.linalg.norm(lam * f0), 1e-6 * np.linalg.norm(f0)): return u, lam, it - 1
        lu = spl.splu(K[free][:, free]); a, b = np.zeros_like(u), np.zeros_like(u); a[free], b[free] = lu.solve(r), lu.solve(f0[free])
        s = (d - u[c] - a[c]) / b[c]; u += a + s * b; lam += s
    raise RuntimeError("収束しない")


def arc_length(mo, f0, free, ds, n, tol=1e-7, maxit=30):
    """弧長法。荷重の倍率 lam と変位 u を、一緒に動かす。ds：1 歩で動く変位の大きさ"""
    u, lam, last, out = np.zeros(mo.nd), 0.0, None, []
    for _ in range(n):
        K = mo(u)[1]; v = np.zeros(mo.nd); v[free] = spl.spsolve(K[free][:, free], f0[free])
        s = ds / np.linalg.norm(v)
        if last is not None and v @ last < 0: s = -s                    # 前の歩みと同じ向きへ進む
        du, dl = s * v, s                                               # 予測：接線の向きに ds だけ進む
        for it in range(1, maxit + 1):
            fi, K = mo(u + du)[:2]; r = ((lam + dl) * f0 - fi)[free]
            if np.linalg.norm(r) < tol * np.linalg.norm(f0): break
            lu = spl.splu(K[free][:, free]); a, b = np.zeros(mo.nd), np.zeros(mo.nd); a[free], b[free] = lu.solve(r), lu.solve(f0[free])
            c = -(du @ a) / (du @ b); du += a + c * b; dl += c          # 修正：進む向きと直角に動いて、つり合いへ戻る
        else: raise RuntimeError("収束しない")
        u, lam, last = u + du, lam + dl, du; out.append((u.copy(), lam, it))
    return out
