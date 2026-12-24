"""第3章：拡張カルマンフィルタ。放射のある熱い棒と、熱伝達率の同時推定"""
from rod import *
# 1 点の例：T⁴ の傾き
T = 800.; f = lambda T: .8 * SIG * ((T + 273.15)**4 - 293.15**4); s = 4 * .8 * SIG * (T + 273.15)**3; print("800 ℃ の放射 kW/m²", f(800) / 1e3, "傾き W/m²K", s, "850 ℃ 本当", f(850) / 1e3, "傾きで", (f(800) + 50 * s) / 1e3)
tr = Rod(h=20., eps=.8, dt=5.); mo = Rod(h=20., eps=.8, dt=5.); x, n = mo.x, mo.n; m = 120; u0t = hump(x, 750., .2, .05); U = tr.run(u0t, m); so = 2.; Y = U + np.random.default_rng(3).normal(0, so, U.shape)
u = U[5]; J = mo.jac(u); v = np.random.default_rng(0).normal(0, 1, n)
for e in (10, 1, .1, .01): print("微分の確かめ：ずれ", e, "℃ 相対誤差", np.linalg.norm(mo.step(u + e * v) - mo.step(u) - e * J @ v) / np.linalg.norm(e * J @ v))
B = gauss(x, 200., .05); Q = gauss(x, 1., .05)
def ekf(pos, frozen=False, u0=300., every=3):
    s = pick(x, pos); u, P = np.full(n, u0), B.copy(); J0 = mo.jac(u); o, sd = [u], [np.sqrt(np.diag(P))]
    for k in range(1, m + 1):
        M = J0 if frozen else mo.jac(u); u = mo.step(u); P = M @ P @ M.T + Q
        if k % every == 0: S = P[np.ix_(s, s)] + so**2 * np.eye(len(s)); K = np.linalg.solve(S, P[s]).T; u = u + K @ (Y[k, s] - u[s]); P = P - K @ P[s]; P = (P + P.T) / 2
        o.append(u); sd.append(np.sqrt(np.diag(P)))
    return np.array(o), np.array(sd)
pos = (.1, .25); fr = mo.run(np.full(n, 300.), m); e2, sd2 = ekf(pos); ix = [0, 3, 12, 30, 60, 120]; sh = lambda v: [round(float(e), 1) for e in rms(v - U)[ix]]; print("時刻 s", [i * 5 for i in ix], "\n測定なし", sh(fr), "\nEKF 2 本", sh(e2), "\n言っているばらつき", sd2.mean(1)[ix].round(1)); lin = Rod(h=20., eps=0., dt=5.)
# 線形のモデル（放射を h に直した一定値 / 放射なし）で KF
def kflin(h):
    md = Rod(h=h, eps=0., dt=5.); s = pick(x, pos); u, P = np.full(n, 300.), B.copy(); o = [u]
    for k in range(1, m + 1):
        u = md.step(u); P = md.M @ P @ md.M.T + Q
        if k % 3 == 0: S = P[np.ix_(s, s)] + so**2 * np.eye(len(s)); K = np.linalg.solve(S, P[s]).T; u = u + K @ (Y[k, s] - u[s]); P = P - K @ P[s]
        o.append(u)
    return np.array(o)
k0, k1 = kflin(20.), kflin(20. + 4 * .8 * SIG * 573.15**3); print("放射を無視した KF", sh(k0), "\n放射を一定の熱伝達率に直した KF", sh(k1), "h", 20. + 4 * .8 * SIG * 573.15**3)
# 3.5 熱伝達率も当てる：状態に ln h を足す
def joint(h0=10., sdl=.7, m=m):
    s = pick(x, (.1, .2, .25)); u = np.r_[np.full(n, 300.), np.log(h0)]; P = np.zeros((n + 1, n + 1)); P[:n, :n] = B; P[n, n] = sdl**2; Qa = np.zeros_like(P); Qa[:n, :n] = Q; o, sd = [u], [np.sqrt(np.diag(P))]
    for k in range(1, m + 1):
        md = Rod(h=np.exp(u[n]), eps=.8, dt=5.); M = np.eye(n + 1); M[:n, :n] = md.jac(u[:n]); d = 1e-4; M[:n, n] = (Rod(h=np.exp(u[n] + d), eps=.8, dt=5.).step(u[:n]) - md.step(u[:n])) / d; u = np.r_[md.step(u[:n]), u[n]]; P = M @ P @ M.T + Qa
        if k % 3 == 0: S = P[np.ix_(s, s)] + so**2 * np.eye(3); K = np.linalg.solve(S, P[s]).T; u = u + K @ (Y[k, s] - u[s]); P = P - K @ P[s]; P = (P + P.T) / 2
        o.append(u); sd.append(np.sqrt(np.diag(P)))
    return np.array(o), np.array(sd)
m2 = 360; U = tr.run(u0t, m2); Y = U + np.random.default_rng(3).normal(0, so, U.shape); jo, js = joint(m=m2); print("h の推定（本当 20）", [(i * 5, round(float(np.exp(jo[i, n])), 1), "±", round(float(js[i, n] * np.exp(jo[i, n])), 1)) for i in (0, 12, 30, 60, 120, 240, 360)], "温度の誤差", rms(jo[:, :n] - U)[[12, 60, 120, 360]].round(1))
save("ch03", x=x, t=np.arange(m + 1) * 5., U=U, fr=fr, e2=e2, sd2=sd2, k0=k0, k1=k1, jo=jo, js=js, s=pick(x, pos))
