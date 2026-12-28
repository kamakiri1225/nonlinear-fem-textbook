"""三次元変分法の章の計算（NumPy と SciPy だけで動く。数秒）
  python va3_calc.py"""
import numpy as np
from scipy.optimize import minimize
from rod import Rod, gauss, pick, ROOT

# --- 1・2 節：温度計のある 1 点 ---
TF, PF, Y, R = 60., 16., 66., 4.                      # 予測値と分散、温度計の読みと分散


def J1(T): return (T - TF)**2/(2*PF) + (T - Y)**2/(2*R)
def dJ1(T): return (T - TF)/PF + (T - Y)/R


def descend(step=2., n=8, T=TF):
    """傾きの反対向きに、少しずつ動かす"""
    o = [T]
    for _ in range(n): o.append(o[-1] - step*dJ1(o[-1]))
    return np.array(o)


# --- 3 節：長さ 1 m の棒（局所化の章と同じ棒と温度計） ---
mo = Rod(L=1., n=101); x, n = mo.x, mo.n
xf = np.full(n, 50.); B = gauss(x, 15., .04) + 1e-6*np.eye(n)       # 予測は一様に 50 ℃、誤差の標準偏差 15 ℃
L = np.linalg.cholesky(B); Bi = np.linalg.inv(B)
s = pick(x, (.1, .26, .42, .58, .74, .9)); so = .5; H = np.eye(n)[s]
_r = np.random.default_rng(10090); xt = xf + L @ _r.normal(size=n); y = xt[s] + _r.normal(0, so, len(s))


def cost_x(u):
    """温度をそのまま動かすときの、評価関数と傾き"""
    a, d = u - xf, u[s] - y
    return a @ Bi @ a/2 + d @ d/so**2/2, Bi @ a + H.T @ d/so**2


def cost_v(v):
    """温度を x = xf + L v と置きかえたときの、評価関数と傾き"""
    d = (xf + L @ v)[s] - y
    return v @ v/2 + d @ d/so**2/2, v + L.T @ (H.T @ d)/so**2


def solve(f, z0, back):
    o = [back(z0)]
    minimize(f, z0, jac=True, method="L-BFGS-B", callback=lambda z: o.append(back(z)), options=dict(maxiter=200, maxfun=5000, ftol=1e-15, gtol=1e-10))
    return np.array(o)


def kalman(): return xf + B @ H.T @ np.linalg.solve(H @ B @ H.T + so**2*np.eye(len(s)), y - xf[s])


rms = lambda e: np.sqrt((np.asarray(e)**2).mean(-1))

# --- 5 節：放射温度計。信号は絶対温度の 4 乗に比例（1000 K で 1） ---
h = lambda T: ((T + 273.15)/1000)**4
dh = lambda T: 4*((T + 273.15)/1000)**3/1000
TB, SB, SR, TT = 400., 150., .05, 700.
JR = lambda T: (T - TB)**2/2/SB**2 + (h(T) - h(TT))**2/2/SR**2
JL = lambda T: (T - TB)**2/2/SB**2 + (h(TB) + dh(TB)*(T - TB) - h(TT))**2/2/SR**2        # 400 ℃ の接線で直線に直したもの


def gauss_newton(m=6):
    o = [TB]
    for _ in range(m):
        g, T = dh(o[-1]), o[-1]
        o.append(TB + SB**2*g/(SB**2*g**2 + SR**2)*(h(TT) - h(T) + g*(T - TB)))
    return np.array(o)


if __name__ == "__main__":
    print("J(60), J(64.8), J(66)", J1(60), round(J1(64.8), 3), J1(66)); T = descend()
    print("坂を下る", T.round(2)[:6], "J", J1(T).round(2)[:6], "傾き", dJ1(T).round(3)[:6]); print("歩幅 7", descend(7.).round(1)[:6])
    print("2 階微分", 1/PF + 1/R, "その逆数", 1/(1/PF + 1/R), "カルマンフィルタの分散", (1 - PF/(PF + R))*PF)
    k = kalman(); a = solve(cost_x, xf.copy(), lambda u: u); b = solve(cost_v, np.zeros(n), lambda v: xf + L @ v)
    print("棒：予測の誤差", rms(xf - xt).round(2), " 最小化の誤差", rms(b[-1] - xt).round(2), " カルマンフィルタの修正との差の最大", abs(b[-1] - k).max())
    print("そのまま：答えとの差", {i: rms(a[i] - k).round(2) for i in (0, 5, 20, 50, 100, len(a) - 1) if i < len(a)}, " 置きかえ：", {i: float(f"{rms(b[i] - k):.1e}") for i in range(len(b))})
    A1, A2 = Bi + H.T @ H/so**2, np.eye(n) + L.T @ H.T @ H @ L/so**2; print(f"条件数　そのまま {np.linalg.cond(A1):.1e}　置きかえ {np.linalg.cond(A2):.1e}"); print("J", cost_v(np.zeros(n))[0].round(1), "→", cost_v(np.linalg.solve(L, b[-1] - xf))[0].round(2))
    print("放射温度計　信号", round(h(TT), 4), "400 ℃ の信号", round(h(TB), 4), " 接線を引き直す", gauss_newton().round(1)); g = np.linspace(200, 1200, 100001); print("最小", g[JR(g).argmin()].round(1))
    (ROOT/"results/va3").mkdir(parents=True, exist_ok=True); np.savez_compressed(ROOT/"results/va3/calc.npz", a=a, b=b, k=k)
