"""第5章：局所化と膨らまし。長さ 1 m の棒、温度計 6 本、少ない本数のアンサンブル"""
from rod import *
mo = Rod(L=1., n=101); x, n = mo.x, mo.n; m, so = 60, .5; u0 = np.full(n, 50.); B = gauss(x, 15., .04); Q = gauss(x, .1, .04); Lb, Lq = (np.linalg.cholesky(v + 1e-8 * np.eye(n)) for v in (B, Q)); s = pick(x, (.1, .26, .42, .58, .74, .9)); ix = [3, 12, 30, 60]
def gc(r):
    """Gaspari–Cohn の関数：r=0 で 1、r=2 で 0 になる、なめらかな山"""
    r = abs(np.asarray(r, float)); o = np.zeros_like(r); a = r <= 1; b = (r > 1) & (r < 2); q = r[a]; o[a] = -q**5 / 4 + q**4 / 2 + 5 * q**3 / 8 - 5 * q**2 / 3 + 1; q = r[b]; o[b] = q**5 / 12 - q**4 / 2 + 5 * q**3 / 8 + 5 * q**2 / 3 - 5 * q + 4 - 2 / (3 * q); return o
dist = abs(x[:, None] - x[None])
def case(j):
    r = np.random.default_rng(500 + j); o = [u0 + Lb @ r.normal(size=n)]
    for _ in range(m): o.append(mo.step(o[-1]) + Lq @ r.normal(size=n))
    U = np.array(o); return U, U + r.normal(0, so, U.shape)
def enkf(U, Y, N, cut=None, infl=1., seed=0):
    r = np.random.default_rng(seed); E = u0[:, None] + Lb @ r.normal(size=(n, N)); rho = np.ones((n, n)) if cut is None else gc(2 * dist / cut); o, sd = [E.mean(1)], [E.std(1, ddof=1)]
    for k in range(1, m + 1):
        E = mo.step(E) + Lq @ r.normal(size=(n, N))
        if k % 3 == 0:
            a = E.mean(1, keepdims=True); X = (E - a) * infl; E = a + X; C = X @ X[s].T / (N - 1) * rho[:, s]; K = C @ np.linalg.inv(C[s] + so**2 * np.eye(len(s))); E = E + K @ (Y[k, s][:, None] + r.normal(0, so, (len(s), N)) - E[s])
        o.append(E.mean(1)); sd.append(E.std(1, ddof=1))
    return np.array(o), np.array(sd)
def kf(U, Y):
    u, P = u0.copy(), B.copy(); o, sd = [u], [np.sqrt(np.diag(P))]
    for k in range(1, m + 1):
        u = mo.step(u); P = mo.M @ P @ mo.M.T + Q
        if k % 3 == 0: K = np.linalg.solve(P[np.ix_(s, s)] + so**2 * np.eye(len(s)), P[s]).T; u = u + K @ (Y[k, s] - u[s]); P = P - K @ P[s]; P = (P + P.T) / 2
        o.append(u); sd.append(np.sqrt(np.diag(P)))
    return np.array(o), np.array(sd)
if __name__ == "__main__":
    # うその相関：遠い 2 点
    c = B / 15**2; r = np.random.default_rng(0); sm = {}
    for N in (10, 30, 100, 1000): v = np.array([np.corrcoef(Lb @ r.normal(size=(n, N)))[20, 80] for _ in range(200)]); sm[N] = v; print("本数", N, "0.6 m 離れた 2 点の相関（本当は 0）ばらつき", v.std().round(3), "1/√(N-1)", round(1 / np.sqrt(N - 1), 3))
    E = Lb @ np.random.default_rng(1).normal(size=(n, 10)); cs = np.corrcoef(E)[42]; print("局所化の重み r = 0, .5, 1, 1.5, 2", gc([0, .5, 1, 1.5, 2]).round(3))
    cs_ = [case(j) for j in range(20)]
    def score(f):
        e, q = [], []
        for j, (U, Y) in enumerate(cs_): a, b = f(U, Y, j); e.append(((a - U)**2).mean(1)); q.append((b**2).mean(1))
        return np.sqrt(np.mean(e, 0)), np.sqrt(np.mean(q, 0))
    show = lambda nm, r: print(nm, "誤差", r[0][ix].round(2), "言うばらつき", r[1][ix].round(2)); res = {}
    print("時刻 s", [i * 10 for i in ix]); fr = np.sqrt(np.mean([((mo.run(u0, m) - U)**2).mean(1) for U, _ in cs_], 0)); print("測定なし", fr[ix].round(2)); res["KF"] = score(lambda U, Y, j: kf(U, Y)); show("KF", res["KF"])
    for N in (10, 20, 50, 200): res[f"{N}"] = score(lambda U, Y, j: enkf(U, Y, N, seed=j)); show(f"{N} 本 局所化なし", res[f"{N}"])
    for cut in (.05, .1, .2, .3, .5, .8): res[f"c{cut}"] = score(lambda U, Y, j: enkf(U, Y, 10, cut, seed=j)); show(f"10 本 局所化 {cut} m", res[f"c{cut}"])
    for N in (20, 50): show(f"{N} 本 局所化 0.2 m", score(lambda U, Y, j: enkf(U, Y, N, .2, seed=j)))
    for inf in (1.02, 1.05, 1.1, 1.2): show(f"10 本 局所化 0.2 m 膨らまし {inf}", score(lambda U, Y, j: enkf(U, Y, 10, .2, inf, j))); 
    show("10 本 局所化なし 膨らまし 1.1", score(lambda U, Y, j: enkf(U, Y, 10, None, 1.1, j)))
    U, Y = cs_[0]; save("ch05", x=x, s=s, U=U, Y=Y, no=enkf(U, Y, 10)[0], lo=enkf(U, Y, 10, .2)[0], ct=c[42], cs=cs, w=gc(2 * dist[42] / .2), sp=np.array([sm[k] for k in sm]), t=np.arange(m + 1) * 10., **{f"e_{k}": v[0] for k, v in res.items()}, fr=fr)
