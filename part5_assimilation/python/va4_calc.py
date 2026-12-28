"""四次元変分法の章の計算（NumPy と SciPy だけで動く。約 1 分）
  python va4_calc.py"""
import numpy as np
from scipy.optimize import minimize
from rod import Rod, gauss, hump, pick, ROOT

# --- 2 節：1 点の手計算。空気との温度差が、1 刻みで 0.8 倍になる ---
c, UB, SB, OB = .8, 40., 10., {1: 44., 2: 37.}         # 係数、初めの推定、標準偏差、温度計の読み（刻み: 温度差）


def one(u0, obs=OB):
    """評価関数、傾き、前へ計算した温度差、後ろへ運んだ λ"""
    u = [u0]
    for _ in range(2): u.append(c*u[-1])
    J, lam, o = (u0 - UB)**2/2/SB**2, 0., {}
    for k in (2, 1, 0):
        lam = c*lam
        if k in obs: J += (u[k] - obs[k])**2/2; lam += u[k] - obs[k]
        o[k] = lam
    return J, (u0 - UB)/SB**2 + lam, u, o


# --- 棒 ---
rms = lambda e: np.sqrt((np.asarray(e)**2).mean(-1)); POS, so = (.05, .15, .25), .5


class Window:
    """初めの温度 u0 = ub + L v を動かして、窓の中の読み obs = {刻み: 読み} に合わせる"""
    def __init__(s, mo, ub, L, pos, obs, so):
        s.mo, s.ub, s.L, s.s, s.obs, s.so, s.m, s.runs = mo, ub, L, pick(mo.x, pos), obs, so, max(obs), 0

    def cost(s, v):
        s.runs += 1; u = [s.ub + s.L @ v]; J = v @ v/2
        for k in range(s.m): u.append(s.mo.step(u[-1]))                  # ① 前へ：全部の時刻の温度を覚える
        lam = np.zeros(s.mo.n)
        for k in range(s.m, -1, -1):                                     # ② 後ろへ：差を足しながら戻る
            if k < s.m: lam = s.mo.jac(u[k]).T @ lam
            if k in s.obs:
                d = u[k][s.s] - s.obs[k]; J += d @ d/so2(s) / 2; lam[s.s] += d/so2(s)
        return J, v + s.L.T @ lam                                        # ③ 傾き

    def solve(s):
        h = [s.ub.copy()]; r = minimize(s.cost, np.zeros(s.mo.n), jac=True, method="L-BFGS-B", callback=lambda v: h.append(s.ub + s.L @ v), options=dict(maxiter=300, ftol=1e-14, gtol=1e-8))
        return s.ub + s.L @ r.x, r, np.array(h)


def so2(s): return s.so**2


mo = Rod(); x, n = mo.x, mo.n; ub = np.full(n, 40.); B = gauss(x, 20., .03) + 1e-6*np.eye(n); L = np.linalg.cholesky(B)
ut = hump(x); U = mo.run(ut, 240); Y = U + np.random.default_rng(4).normal(0, so, U.shape); sp = pick(x, POS); KS = range(6, 31, 3)
win = lambda pos=POS: Window(mo, ub, L, pos, {k: Y[k, pick(x, pos)] for k in KS}, so)


def kf():
    """同じ推定と読みを使うカルマンフィルタ（モデル誤差は 0）。全部の時刻の推定を返す"""
    u, P, o = ub.copy(), B.copy(), [ub.copy()]
    for k in range(1, 31):
        u, P = mo.step(u), mo.M @ P @ mo.M.T
        if k in KS:
            K = np.linalg.solve(P[np.ix_(sp, sp)] + so**2*np.eye(3), P[sp]).T; u, P = u + K @ (Y[k, sp] - u[sp]), P - K @ P[sp]; P = (P + P.T)/2
        o.append(u)
    return np.array(o)


if __name__ == "__main__":
    J, g, u, lam = one(40.); H = 1/SB**2 + c**2 + c**4; print("前へ", u, "λ", lam, "傾き", g, "差分", (one(40.001)[0] - one(39.999)[0])/.002, "2 階微分", H, "答え", 40 - g/H, "標準偏差", H**-.5, "J", J, "→", one(40 - g/H)[0])
    J, g, _, lam = one(40., {2: 37.}); H2 = .01 + c**4; print("演習 1", lam, g, 40 - g/H2, H2**-.5); print("演習 2", (.01 + .1**4)**-.5)
    W = win(); r0 = np.random.default_rng(0); v0, w = r0.normal(size=n), r0.normal(size=n); J0, g0 = W.cost(v0); chk = np.array([(e, abs((W.cost(v0 + e*w)[0] - J0)/e/(g0 @ w) - 1)) for e in 10.**-np.arange(0, 9)]); print("傾きの確かめ", chk)
    p, q = np.random.default_rng(2).normal(size=(2, n)); f, bk = p, q
    for _ in range(30): f, bk = mo.M @ f, mo.M.T @ bk
    print("転置の確かめ", f @ q, p @ bk)
    W = win(); ua, r, h = W.solve(); print("くり返し", r.nit, "傾きの計算", W.runs, "J", W.cost(np.zeros(n))[0], "→", r.fun, "読みの数", 3*len(KS)); print("誤差 初め", rms(ub - ut), "答え", rms(ua - ut), "最高", ua.max(), x[ua.argmax()], "正解", ut.max()); print("途中", [(i, round(float(W.cost(np.linalg.solve(L, h[i] - ub))[0]), 1), round(float(rms(h[i] - ut)), 1)) for i in (0, 1, 3, 10, len(h) - 1)])
    more = {}
    for nm, pos in (("3", POS), ("4", (.05, .15, .2, .25)), ("31", tuple(x))): more[nm] = win(pos).solve()[0]; print("温度計", nm, "最高", more[nm].max().round(1), "誤差", rms(more[nm] - ut).round(1))
    uk, u4 = kf(), mo.run(ua, 30); print("300 秒の誤差 KF, 4DVar", rms(uk[30] - U[30]), rms(u4[30] - U[30]), "差の最大", abs(uk[30] - u4[30]).max()); print("途中の誤差", [(10*k, rms(uk[k] - U[k]).round(1), rms(u4[k] - U[k]).round(1)) for k in (0, 6, 12, 18, 30)])
    late = {}
    for st in (3, 6, 12, 30, 60, 120):                               # 測り始める時刻。40 通りの初めの温度で平均する
        e = []
        for j in range(40):
            rr = np.random.default_rng(900 + j); w0 = ub + L @ rr.normal(size=n); V = mo.run(w0, st + 24); o = {k: V[k, sp] + rr.normal(0, so, 3) for k in range(st, st + 25, 3)}; e.append(((Window(mo, ub, L, POS, o, so).solve()[0] - w0)**2).mean())
        late[st*10] = np.sqrt(np.mean(e))
    print("測り始めと誤差", {k: v.round(1) for k, v in late.items()}); al = 50/(7850*480); print("波の残り", {int(l*1000): [round(float(np.exp(-al*(2*np.pi/l)**2*t)), 2) for t in (60, 300)] for l in (.05, .1, .2, .3, .6)})
    # 放射のある棒：モデルが正しい場合と、放射を忘れた場合
    ut2 = hump(x, 750., .2, .04); ub2 = np.full(n, 300.); L2 = np.linalg.cholesky(gauss(x, 200., .03) + 1e-3*np.eye(n)); mr, ml = (Rod(h=20., eps=e, dt=5.) for e in (.8, 0.)); Ur = mr.run(ut2, 60); Yr = Ur + np.random.default_rng(5).normal(0, 2., Ur.shape); o = {k: Yr[k, sp] for k in range(6, 61, 6)}; bad = []
    for m in (mr, ml): a, r2, _ = Window(m, ub2, L2, POS, o, 2.).solve(); bad.append(a); print("放射", m.eps, "J", r2.fun, "誤差", rms(a - ut2), "最高・最低", a.max(), a.min(), "読みの数", 3*len(o))
    (ROOT/"results/va4").mkdir(parents=True, exist_ok=True); np.savez_compressed(ROOT/"results/va4/calc.npz", chk=chk, h=h, ua=ua, uk=uk, u4=u4, m4=more["4"], m31=more["31"], lt=list(late), le=list(late.values()), Jh=[W.cost(np.linalg.solve(L, v - ub))[0] for v in h], bad=bad, ut2=ut2)
