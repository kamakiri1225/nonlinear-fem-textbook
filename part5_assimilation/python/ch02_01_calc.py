"""第2章：カルマンフィルタ。温度計 1 本で、棒全体の温度を当てる"""
from rod import *
# 手計算：1 点の予報と解析
a, q, R = .9, 1., 4.; p, u = 16., 60. - 20
for y in (30., 26., 25.): uf = a * u; pf = a * a * p + q; k = pf / (pf + R); u = uf + k * (y - uf); p = (1 - k) * pf; print("予報", round(uf, 2), "分散", round(pf, 2), "K", round(k, 3), "解析", round(u, 2), "分散", round(p, 2))
mo = Rod(h=10.); x, n = mo.x, mo.n; m = 120; so = .5; u0 = np.full(n, 40.); B = gauss(x, 20., .04); Q = gauss(x, .1, .04); t = np.arange(m + 1) * mo.dt; B0 = gauss(x, 5., .04)
def truth(h=10., noise=True, seed=2, m=m):
    """本当の棒。1 刻みごとに、Q と同じ大きさの小さな揺らぎが入る"""
    rng = np.random.default_rng(seed); tr = Rod(h=h); L = np.linalg.cholesky(Q + 1e-9 * np.eye(n)); o = [hump(x)]
    for _ in range(m): o.append(tr.step(o[-1]) + noise * L @ rng.normal(size=n))
    U = np.array(o); return U, U + rng.normal(0, so, U.shape)
U, Y = truth()
def kf(pos, every=3, Q=Q, mode="kf", R=so**2, U=U, Y=Y):
    s = pick(x, pos); H = np.eye(n)[s]; u, P = u0.copy(), B.copy(); out, sd, inn = [u], [np.sqrt(np.diag(P))], []; G = []
    for k in range(1, len(Y)):
        u = mo.step(u); P = mo.M @ P @ mo.M.T + Q                                  # 予報
        if k % every == 0:                                                       # 解析
            Pb = P if mode == "kf" else B0; S = Pb[np.ix_(s, s)] + R * np.eye(len(s)); K = np.linalg.solve(S, Pb[s]).T; d = Y[k, s] - u[s]; inn.append(d @ np.linalg.solve(S, d) / len(s)); u = u + K @ d; G.append(K[:, 0])
            if mode == "kf": P = (np.eye(n) - K @ H) @ P; P = (P + P.T) / 2
        out.append(u); sd.append(np.sqrt(np.diag(P)))
    return np.array(out), np.array(sd), np.array(inn), np.array(G)
one, s1, i1, G1 = kf((.1,))
if __name__ == "__main__":
    ix = [0, 3, 12, 30, 60, 120]; sh = lambda v, U=U: rms(v - U)[ix].round(2); free = mo.run(u0, m); print("時刻 s", t[ix])
    three, s3, i3, _ = kf((.05, .15, .25)); oi1 = kf((.1,), mode="oi")[0]
    for nm, v in (("測定なし", free), ("KF 1 本", one), ("KF 3 本", three), ("OI 1 本", oi1)): print(nm, sh(v))
    print("KF が言うばらつき 1 本", s1.mean(1)[ix].round(2), "3 本", s3.mean(1)[ix].round(2), "ずれの検査", i1.mean().round(2), i3.mean().round(2)); print("300 s のいちばん熱い場所 mm：本当", x[U[30].argmax()] * 1e3, "測定なし", x[free[30].argmax()] * 1e3, "1 本", x[one[30].argmax()] * 1e3)
    print("K（1 回目、12 回目）", G1[0][::5].round(2), G1[11][::5].round(2))
    # たくさんの初期温度で平均：1 回の偶然をならす
    def many(pos, mode="kf", N=100):
        L = np.linalg.cholesky(B + 1e-9 * np.eye(n)); e = []; Lq = np.linalg.cholesky(Q + 1e-9 * np.eye(n))
        for j in range(N):
            r = np.random.default_rng(1000 + j); o = [u0 + L @ r.normal(size=n)]
            for _ in range(m): o.append(mo.step(o[-1]) + Lq @ r.normal(size=n))
            V = np.array(o); v = kf(pos, U=V, Y=V + r.normal(0, so, V.shape), mode=mode)[0] if pos else mo.run(u0, m); e.append(((v - V)**2).mean(1))
        return np.sqrt(np.mean(e, 0))
    av = {nm: many(p, md) for nm, p, md in (("測定なし", (), ""), ("OI 1 本", (.1,), "oi"), ("KF 1 本", (.1,), "kf"), ("KF 3 本", (.05, .15, .25), "kf"))}
    for k, v in av.items(): print("100 通りの平均", k, v[ix].round(2))
    for p in (0., .05, .1, .15, .2, .3): v, sd, _, _ = kf((p,)); print("温度計の場所 mm", p * 1e3, "言うばらつき 300 s", sd[30].mean().round(2), "600 s", sd[60].mean().round(2), "1200 s", sd[120].mean().round(2))
    # モデルが間違っているとき：本当は h = 12
    Uw, Yw = truth(12., False); sp = (.1,); r = {}
    for nm, q in (("Q そのまま", 1.), ("Q の標準偏差 5 倍", 25.), ("Q=0", 0.)): v, sd, i, _ = kf(sp, Q=Q * q, U=Uw, Y=Yw); r[nm] = v; print("h が 2 割ちがう", nm, sh(v, Uw), "言うばらつき", sd.mean(1)[ix].round(2), "検査", i.mean().round(2), "後半", i[20:].mean().round(2))
    print("h が 2 割ちがう 測定なし", sh(free, Uw))
    save("ch02", x=x, t=t, U=U, free=free, one=one, s1=s1, three=three, s3=s3, oi1=oi1, Y=Y, G1=G1, av=np.array(list(av.values())), avn=np.array(list(av)))
