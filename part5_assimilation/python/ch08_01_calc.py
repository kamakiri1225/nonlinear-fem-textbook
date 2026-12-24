"""第8章：同じ問題（温度計 1 本、100 通り）で、方法を並べて比べる"""
from rod import *
from ch02_01_calc import mo, x, n, so, u0, B, Q, B0
from ch05_01_calc import gc
m = 60; s = pick(x, (.1,)); Lb, Lq = (np.linalg.cholesky(v + 1e-9 * np.eye(n)) for v in (B, Q)); I = np.eye(n)
rho = gc(2 * abs(x[:, None] - x[None]) / .3)
def case(j):
    r = np.random.default_rng(1000 + j); o = [u0 + Lb @ r.normal(size=n)]
    for _ in range(m): o.append(mo.step(o[-1]) + Lq @ r.normal(size=n))
    U = np.array(o); return U, U + r.normal(0, so, U.shape)
def kf(Y, fixed=False):
    u, P, o = u0.copy(), B.copy(), [u0]
    for k in range(1, m + 1):
        u = mo.step(u); P = mo.M @ P @ mo.M.T + Q
        if k % 3 == 0:
            Pb = B0 if fixed else P; K = np.linalg.solve(Pb[np.ix_(s, s)] + so**2 * np.eye(len(s)), Pb[s]).T; u = u + K @ (Y[k, s] - u[s])
            if not fixed: P = P - K @ P[s]; P = (P + P.T) / 2
        o.append(u)
    return np.array(o)
def enkf(Y, N, seed, loc=False):
    r = np.random.default_rng(seed); E = u0[:, None] + Lb @ r.normal(size=(n, N)); o = [E.mean(1)]
    for k in range(1, m + 1):
        E = mo.step(E) + Lq @ r.normal(size=(n, N))
        if k % 3 == 0: X = E - E.mean(1, keepdims=True); C = X @ X[s].T / (N - 1) * (rho[:, s] if loc else 1); E = E + C @ np.linalg.inv(C[s] + so**2 * np.eye(len(s))) @ (Y[k, s][:, None] + r.normal(0, so, (len(s), N)) - E[s])
        o.append(E.mean(1))
    return np.array(o)
def var4(Y):
    """窓 0〜600 s を 1 回で解く。モデルが 1 次式なので、最小の点は連立方程式で正確に出る（7 章のくり返しと同じ答え）。本当の棒に入る小さな揺らぎは無視する（強い拘束）"""
    A, b, Mk, f = I.copy(), np.zeros(n), Lb.copy(), u0.copy()
    for k in range(1, m + 1):
        Mk = mo.M @ Mk; f = mo.step(f)
        if k % 3 == 0: A = A + Mk[s].T @ Mk[s] / so**2; b = b + Mk[s].T @ (Y[k, s] - f[s]) / so**2
    return mo.run(u0 + Lb @ np.linalg.solve(A, b), m)
F = {"測定なし": lambda Y, j: mo.run(u0, m), "OI・3DVar": lambda Y, j: kf(Y, True), "KF": lambda Y, j: kf(Y), "EnKF 20 本": lambda Y, j: enkf(Y, 20, j), "EnKF 20 本＋局所化 0.3 m": lambda Y, j: enkf(Y, 20, j, True), "EnKF 100 本": lambda Y, j: enkf(Y, 100, j), "4DVar": lambda Y, j: var4(Y)}
if __name__ == "__main__":
    ix = [0, 12, 30, 60]; R = {k: 0 for k in F}
    for j in range(100):
        U, Y = case(j)
        for k, f in F.items(): R[k] = R[k] + ((f(Y, j) - U)**2).mean(1) / 100
    print("時刻 s", [i * 10 for i in ix])
    for k in R: R[k] = np.sqrt(R[k]); print(k, R[k][ix].round(2))
    save("ch08", names=np.array(list(R)), e=np.array(list(R.values())), t=np.arange(m + 1) * 10.)
