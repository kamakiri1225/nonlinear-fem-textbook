"""第7章：最初から最後まで動く、小さな 4DVar。numpy と scipy だけで動く"""
import numpy as np
from scipy.optimize import minimize

# ===== 1 点の例（7.2 節の手計算） =====
a, ub1, sb1, obs1 = 0.8, 40.0, 10.0, {1: 44.0, 2: 37.0}      # 1 刻みで 0.8 倍、予想、ばらつき、測定


def cost1(u0):
    u = [u0[0]]                                              # ① 前へ
    for k in range(2):
        u.append(a * u[-1])
    J, lam = (u[0] - ub1)**2 / (2 * sb1**2), 0.0
    for k in (2, 1, 0):                                      # ②③ ずれを足しながら、後ろへ
        lam = a * lam                                        # 最後の時刻では 0 のまま
        if k in obs1:
            J += (u[k] - obs1[k])**2 / 2
            lam += u[k] - obs1[k]
    return J, np.array([(u[0] - ub1) / sb1**2 + lam])        # ④ 評価関数と勾配


r = minimize(cost1, [ub1], jac=True, method="L-BFGS-B")
print("1 点：はじめの勾配", cost1([ub1])[1][0], " 答え", r.x[0])           # -16.896 と 55.9456 が出れば成功

# ===== 棒（7.5 節） =====
n, dt, m = 31, 10.0, 30                                      # 点の数、1 刻みの秒数、刻みの数（300 秒）
x = np.linspace(0, 0.3, n); dx = x[1] - x[0]; D = 0.01
w = np.full(n, dx); w[[0, -1]] /= 2                          # 1 点が受け持つ長さ。端は半分
area = np.pi * D**2 / 4
C = np.diag(7850 * 480 * area * w / dt)                      # 熱容量 ÷ 時間の刻み
G = np.zeros((n, n))
for i in range(n - 1):                                       # となりの点との熱伝導
    G[i:i + 2, i:i + 2] += 50 * area / dx * np.array([[1, -1], [-1, 1]])
hS = 10 * np.pi * D * w                                      # 熱伝達率 × 表面積
A = C + G + np.diag(hS)
M, f = np.linalg.solve(A, C), np.linalg.solve(A, hS * 20.0)  # u(次) = M u + f

truth = 20 + 80 * np.exp(-((x - 0.2) / 0.03)**2 / 2)         # 本当の、はじめの温度（推定には使わない）
s = np.array([5, 15, 25]); so = 0.5                          # 温度計の点の番号（50、150、250 mm）、ばらつき
rng = np.random.default_rng(0); u, obs = truth, {}
for k in range(1, m + 1):
    u = M @ u + f
    if k >= 6 and k % 3 == 0:                                # 60 秒から、30 秒ごと。番号は秒ではなく刻み
        obs[k] = u[s] + rng.normal(0, so, 3)

ub = np.full(n, 40.0)                                        # 予想は 40 ℃ 一様
B = 20**2 * np.exp(-(x[:, None] - x[None])**2 / (2 * 0.03**2))
L = np.linalg.cholesky(B + 1e-6 * np.eye(n))                 # 小さな値を足して、丸めの誤差で止まるのを防ぐ


def cost(v):
    u = [ub + L @ v]
    for k in range(m):                                       # 前へ：全部の時刻の温度を覚える
        u.append(M @ u[-1] + f)
    J, lam = v @ v / 2, np.zeros(n)
    for k in range(m, -1, -1):                               # 後ろへ
        if k < m:
            lam = M.T @ lam
        if k in obs:
            d = u[k][s] - obs[k]
            J += d @ d / (2 * so**2)
            lam[s] += d / so**2
    return J, v + L.T @ lam


v0, p = rng.normal(size=n), rng.normal(size=n)
J0, g0 = cost(v0)
for e in (1e-2, 1e-4, 1e-6):                                 # 勾配の確かめ
    print("勾配の確かめ", e, abs((cost(v0 + e * p)[0] - J0) / (e * g0 @ p) - 1))
r = minimize(cost, np.zeros(n), jac=True, method="L-BFGS-B", options=dict(maxiter=300))
u0 = ub + L @ r.x                                            # 動かした変数 v を、温度に戻す
Hv = np.eye(n); Mk = np.eye(n)                               # 答えのばらつき：2 階微分の行列の逆
for k in range(1, m + 1):
    Mk = M @ Mk
    if k in obs:
        Gk = Mk[s] @ L; Hv += Gk.T @ Gk / so**2
sd = np.sqrt(np.diag(L @ np.linalg.inv(Hv) @ L.T))
print("棒：J", cost(np.zeros(n))[0], "→", r.fun, " いちばん熱い所", x[u0.argmax()] * 1e3, "mm", u0.max(), "±", sd[u0.argmax()], "℃")
print("誤差（二乗平均の平方根） 予想", np.sqrt(((ub - truth)**2).mean()), " 4DVar", np.sqrt(((u0 - truth)**2).mean()))
