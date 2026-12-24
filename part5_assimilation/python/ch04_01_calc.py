"""第4章：アンサンブルカルマンフィルタ。本数の影響、観測のゆらぎ、平方根法、熱伝達率の同時推定"""
from rod import *
from ch02_01_calc import kf, mo, x, n, m, U, Y, so, u0, B, Q, one, s1, t
tr = Rod(h=12.)
Lb, Lq = (np.linalg.cholesky(v + 1e-9 * np.eye(n)) for v in (B, Q)); pos = (.1,); s = pick(x, pos)
# 手計算：4 本
E = np.array([[56., 60, 62, 66], [47., 50, 50, 53]]); X = E - E.mean(1, keepdims=True); P = X @ X.T / 3; print("4 本の例 平均", E.mean(1), "共分散", P, "K（R=4）", P[:, 0] / (P[0, 0] + 4))
def enkf(N, seed=0, perturb=True, kind="po", ret=False):
    rng = np.random.default_rng(100 + seed); E = u0[:, None] + Lb @ rng.normal(size=(n, N)); o, sd = [E.mean(1)], [E.std(1, ddof=1)]
    for k in range(1, m + 1):
        E = mo.step(E) + Lq @ rng.normal(size=(n, N))
        if k % 3 == 0:
            X = E - E.mean(1, keepdims=True); HX = X[s]; S = HX @ HX.T / (N - 1) + so**2 * np.eye(len(s))
            if kind == "po": K = X @ HX.T / (N - 1) @ np.linalg.inv(S); Yp = Y[k, s][:, None] + (rng.normal(0, so, (len(s), N)) if perturb else 0); E = E + K @ (Yp - E[s])
            else:                                                       # 平方根法（ETKF）：観測をゆらさない
                w, V = np.linalg.eigh((N - 1) * np.eye(N) + HX.T @ HX / so**2); Pa = V / w @ V.T; W = V * np.sqrt((N - 1) / w) @ V.T; E = E.mean(1, keepdims=True) + X @ ((Pa @ HX.T @ (Y[k, s] - E[s].mean(1)) / so**2)[:, None] + W)
        o.append(E.mean(1)); sd.append(E.std(1, ddof=1))
    return (np.array(o), np.array(sd), E) if ret else (np.array(o), np.array(sd))
if __name__ == "__main__":
    ref = rms(one - U); ix = [30, 60, 120]; print("KF 誤差", ref[ix].round(2), "ばらつき", s1.mean(1)[ix].round(2)); tab = []
    for N in (5, 10, 20, 50, 100, 300, 1000):
        r = [enkf(N, j) for j in range(100 if N <= 100 else 20)]; e = np.array([rms(a - U)[ix] for a, _ in r]).mean(0); g = np.array([rms(a - one)[ix] for a, _ in r]).mean(0); q = np.array([b.mean(1)[ix] for _, b in r]).mean(0); tab.append([N, *e, *g, *q]); print("本数", N, "誤差", e.round(2), "KF との差", g.round(2), "言うばらつき", q.round(2))
    for nm, kw in (("観測をゆらす", {}), ("ゆらさない（まちがい）", dict(perturb=False)), ("平方根法", dict(kind="sq"))): r = [enkf(50, j, **kw) for j in range(100)]; print(nm, "50 本 誤差", np.array([rms(a - U)[ix] for a, _ in r]).mean(0).round(2), "ばらつき", np.array([b.mean(1)[ix] for _, b in r]).mean(0).round(2))
    # 熱伝達率も当てる（本当 12、はじめ 8±3）：プログラムは変えず、状態に 1 つ足すだけ
    def joint(N=100, seed=0, m2=360):
        rng = np.random.default_rng(seed); Ut = tr.run(hump(x), m2); Yt = Ut + np.random.default_rng(5).normal(0, so, Ut.shape); sp = pick(x, (.05, .15, .25)); E = np.r_[u0[:, None] + Lb @ rng.normal(size=(n, N)), np.log(8.) + .35 * rng.normal(size=(1, N))]; o = [E.copy()]
        for k in range(1, m2 + 1):
            E[:n] = np.stack([Rod(h=np.exp(E[n, j])).step(E[:n, j]) for j in range(N)], 1)
            if k % 3 == 0: X = E - E.mean(1, keepdims=True); K = X @ X[sp].T / (N - 1) @ np.linalg.inv(X[sp] @ X[sp].T / (N - 1) + so**2 * np.eye(3)); E = E + K @ (Yt[k, sp][:, None] + rng.normal(0, so, (3, N)) - E[sp])
            o.append(E.copy())
        return np.array(o), Ut
    J, Ut = joint(); print("h の推定（本当 12）", [(i * 10, round(float(np.exp(J[i, n]).mean()), 2), "±", round(float(np.exp(J[i, n]).std()), 2)) for i in (0, 12, 30, 60, 120, 240, 360)])
    a, b, _ = enkf(30, 1, ret=True); rng = np.random.default_rng(3); E0 = u0[:, None] + Lb @ rng.normal(size=(n, 30))
    save("ch04", x=x, t=t, U=U, one=one, s1=s1, tab=np.array(tab), a30=a, b30=b, E0=E0, E1=mo.run(E0, 30)[-1], h=np.exp(J[:, n]))
