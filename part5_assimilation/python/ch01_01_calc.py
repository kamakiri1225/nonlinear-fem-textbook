"""第1章：2 つの値の重み付き平均、最適内挿（OI）、相関の長さの影響、棒のモデルの確かめ"""
from rod import *
# 1.2 手計算
xb, sb, y, so = 60., 4., 66., 2.; K = sb**2 / (sb**2 + so**2); print("重み K", K, "答え", xb + K * (y - xb), "ばらつき", np.sqrt((1 - K) * sb**2), "分散", (1 - K) * sb**2)
rng = np.random.default_rng(0); a, b = xb0 = rng.normal(0, sb, 200000), rng.normal(0, so, 200000); print("数字で確かめ：K を変えたときの誤差", [(round(k, 2), round(float(((1 - k) * a + k * b).std()), 3)) for k in (0, .2, .4, .6, .8, 1)])
# モデルの確かめ：端が断熱の棒。cos の形は形を変えずに小さくなる
r = Rod(n=31, dt=1.); lam = KC / RC * (np.pi / r.L)**2 + r.h * 4 / D / RC; u = r.run(TA + 50 * np.cos(np.pi * r.x / r.L), 600)[-1]; print("600 s 後の端の温度の上がり：計算", u[0] - TA, "理論", 50 * np.exp(-lam * 600), "伝導だけの時定数 s", 1 / (KC / RC * (np.pi / r.L)**2), "空気の時定数 s", 1 / (r.h * 4 / D / RC))
for dt, n in ((10., 31), (10., 61), (5., 31)): r = Rod(n=n, dt=dt); u = r.run(TA + 50 * np.cos(np.pi * r.x / r.L), int(600 / dt))[-1]; print("  刻み", dt, "分割", n - 1, u[0] - TA)
# 1.4 棒の OI
r = Rod(); x = r.x; ut = r.run(hump(x), 12)[-1]; ub = np.full(r.n, 40.); s = pick(x, (.05, .15, .25)); H = np.eye(r.n)[s]; so = .5; y = ut[s] + np.random.default_rng(1).normal(0, so, 3)
def oi(l, sd=15., s=s, y=y):
    H = np.eye(r.n)[s]; B = gauss(x, sd, l); K = B @ H.T @ np.linalg.inv(H @ B @ H.T + so**2 * np.eye(len(s))); return ub + K @ (y - ub[s]), np.sqrt(np.diag(B - K @ H @ B).clip(0)), K
ua, sa, K = oi(.04); print("本当", ut[s].round(1), "測定", y.round(2), "計算 40 ℃ 一様", "誤差 rms 計算", rms(ub - ut), "OI", rms(ua - ut)); print("K の列（温度計 2 本目）", K[::3, 1].round(3)); print("0.15 m と 0.20 m の値", ua[pick(x, (.15, .2))].round(1), ut[pick(x, (.15, .2))].round(1))
for l in (.005, .02, .04, .08, .2): print("相関の長さ mm", l * 1e3, "誤差", round(float(rms(oi(l)[0] - ut)), 2))
# 2×2 の手計算の例：温度計は 1 か所、2 点の誤差の相関 0.8
B = 16 * np.array([[1, .8], [.8, 1]]); h = np.array([[1., 0]]); k = B @ h.T / (B[0, 0] + 4); print("2 点の例 K", k.ravel(), "直した値", np.array([60, 50]) + k.ravel() * 6, "分散", np.diag(B - k @ h @ B))
save("ch01", x=x, ut=ut, ub=ub, y=y, s=s, ua=ua, sa=sa, u05=oi(.005)[0], u80=oi(.08)[0], u20=oi(.2)[0], K=K)
