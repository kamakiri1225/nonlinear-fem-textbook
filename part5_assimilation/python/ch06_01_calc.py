"""第6章：3DVar。評価関数の最小化が OI と同じになること、解き方の速さ、曲がった関係の測定（放射温度計）"""
from rod import *
from scipy.optimize import minimize
# 手計算：1 変数
J = lambda u: (u - 60)**2 / (2 * 16) + (66 - u)**2 / (2 * 4); print("J(60), J(64.8), J(66)", J(60), J(64.8), J(66), "傾き J'(60)", (60 - 60) / 16 - (66 - 60) / 4)
u = 60.; h = []
for i in range(6): g = (u - 60) / 16 - (66 - u) / 4; h.append((u, J(u), g)); u -= 2. * g
print("傾きを下る（歩幅 2）", [tuple(round(float(v), 3) for v in a) for a in h], "1 歩で着く歩幅（2 階微分の逆数）", 1 / (1 / 16 + 1 / 4))
# 棒：第1章と同じデータ
d = load("ch01"); x, ut, ub, y, s = (d[k] for k in ("x", "ut", "ub", "y", "s")); n = len(x); so = .5; B = gauss(x, 15., .04) + 1e-6 * np.eye(n); Bi = np.linalg.inv(B); L = np.linalg.cholesky(B)
def cost(u): a, b = u - ub, u[s] - y; g = Bi @ a; g[s] += b / so**2; return a @ Bi @ a / 2 + b @ b / so**2 / 2, g
def costv(v): u = ub + L @ v; b = u[s] - y; g = v + L[s].T @ b / so**2; return v @ v / 2 + b @ b / so**2 / 2, g
HT = np.eye(n)[:, s]; exact = ub + B @ HT @ np.linalg.solve(B[np.ix_(s, s)] + so**2 * np.eye(3), y - ub[s]); A1 = Bi + HT @ HT.T / so**2; A2 = np.eye(n) + L.T @ HT @ HT.T @ L / so**2; print("条件数 そのまま", f"{np.linalg.cond(A1):.2e}", "置きかえ後", f"{np.linalg.cond(A2):.2e}")
def track(f, u0, back, it=200):
    o = [back(u0)]; r = minimize(f, u0, jac=True, method="L-BFGS-B", callback=lambda v: o.append(back(v)), options=dict(maxiter=it, ftol=1e-15, gtol=1e-10, maxfun=5000)); return np.array(o), r
o1, r1 = track(cost, ub.copy(), lambda u: u); o2, r2 = track(costv, np.zeros(n), lambda v: ub + L @ v); e1, e2 = (rms(o - exact) for o in (o1, o2)); print("OI との差 そのまま", e1[[0, 5, 20, min(100, len(e1) - 1), -1]], len(e1) - 1, "回；置きかえ", e2[[0, 1, 2, 3, -1]], len(e2) - 1, "回"); print("誤差 計算", rms(ub - ut), "3DVar", rms(o2[-1] - ut))
# 放射温度計：信号は絶対温度の 4 乗に比例（1000 K で 1）。ばらつき 0.05
f = lambda T: ((T + 273.15) / 1000)**4; df = lambda T: 4 * ((T + 273.15) / 1000)**3 / 1000; sb, sr = 150., .05; Tt = 700.; ys = f(Tt); b0 = 400.; T = np.linspace(200, 1200, 2001); Jn = lambda T: (T - b0)**2 / 2 / sb**2 + (f(T) - ys)**2 / 2 / sr**2
K = sb**2 * df(b0) / (sb**2 * df(b0)**2 + sr**2); a1 = b0 + K * (ys - f(b0)); it = [b0]
for _ in range(6): g = df(it[-1]); it.append(b0 + sb**2 * g / (sb**2 * g**2 + sr**2) * (ys - f(it[-1]) + g * (it[-1] - b0)))
print("放射温度計 本当 700 ℃ 信号", ys, "計算 400 ℃ の信号", f(b0), "1 回だけ直線（OI）", a1, "直線を引き直す", np.round(it, 1), "最小", T[Jn(T).argmin()])
save("ch06", x=x, ut=ut, ub=ub, y=y, s=s, o2=o2, e1=e1, e2=e2, T=T, J=Jn(T), J1=(T - b0)**2 / 2 / sb**2 + (f(b0) + df(b0) * (T - b0) - ys)**2 / 2 / sr**2, it=np.array(it), a1=a1)
