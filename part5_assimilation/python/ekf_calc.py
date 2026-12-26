"""拡張カルマンフィルタの章に出てくる数字を計算する。  python ekf_calc.py"""
import numpy as np
from rod import Rod, hump, gauss, pick, rms, ROOT, SIG
np.set_printoptions(precision=3, suppress=True, linewidth=170)
EPS, TA, C, DT = .8, 20., 7850 * 480 * .01 / 6, 10.          # 直径 10 mm の鋼の球。C は表面 1 m² あたりの熱容量 [J/(m²K)]
K0 = 273.15
flux = lambda T: EPS * SIG * ((T + K0)**4 - (TA + K0)**4)      # 放射で出ていく熱 [W/m²]
slope = lambda T: 4 * EPS * SIG * (T + K0)**3                  # その傾き [W/(m²K)]
m = lambda T: T - DT / C * flux(T)                             # 10 秒後の温度
dm = lambda T: 1 - DT / C * slope(T)                           # 10 秒後の温度の傾き


def fine(T, n=100):
    """10 秒を n 回に分けて進めた温度と、その傾き。広がりが大きい場合の確かめに使う"""
    d = 1.
    for _ in range(n): d = d * (1 - DT / n / C * slope(T)); T = T - DT / n / C * flux(T)
    return T, d


def ball(T=800., p=50.**2, ys=(745., 675., 600.), r=10.**2, q=5.**2, fixed=None):
    out = []
    for y in ys:
        a = dm(T) if fixed is None else fixed; Tf, pf = m(T), a * a * p + q; k = pf / (pf + r); Ta = Tf + k * (y - Tf); out.append((T, a, Tf, pf, k, y, Ta, (1 - k) * pf)); T, p = Ta, (1 - k) * pf
    return np.array(out)


# ---- 熱い棒：31 点、5 秒刻み、温度計は 15 秒ごと
N, POS, SO, LC = 120, (.1, .25), 2., .05
FREE = ("none", "blind")                                      # 温度計を使わない計算（放射あり、放射なし）
HR = flux(300.) / 280                                          # 300 ℃ で放射が逃がす熱を、空気との温度差で割った係数
def bars(n=300, sd0=80., q=.5, seed=1, bias=0., steps=N, modes=("none", "blind", "norad", "const", "ekf")):
    """本当の棒を n 本作って、直し方ごとに誤差を調べる。bias は、初めの推定を全体に低く間違える大きさ [℃]"""
    rng = np.random.default_rng(seed); rod = Rod(h=20., eps=.8, dt=5.); x = rod.x; I = np.eye(rod.n); s = pick(x, POS); B, Q = gauss(x, sd0, LC), gauss(x, q, LC); g0 = hump(x, 600., .2, .06)
    Lb, Lq = (np.linalg.cholesky(A + 1e-6 * A[0, 0] * I) for A in (B, Q)); U = np.maximum(g0 + bias + rng.normal(size=(n, rod.n)) @ Lb.T, TA); R = SO**2 * np.eye(2)
    models = {"none": rod, "blind": Rod(h=20., eps=0., dt=5.), "norad": Rod(h=20., eps=0., dt=5.), "const": Rod(h=20. + HR, eps=0., dt=5.), "ekf": rod}
    X = {k: np.tile(g0, (n, 1)) for k in modes}; P = {k: np.tile(B, (n, 1, 1)) for k in modes if k not in FREE}; E = {k: [rms(X[k] - U, None)] for k in modes}; SD = {k: [np.sqrt(np.trace(P[k][0]) / rod.n)] for k in P}; one = {k: [X[k][0]] for k in modes}; tr = [U[0]]
    for t in range(1, steps + 1):
        U = rod.step(U.T).T + rng.normal(size=U.shape) @ Lq.T; Y = U[:, s] + rng.normal(0, SO, (n, 2)); tr.append(U[0])
        for k in modes:
            md = models[k]
            if k not in FREE:
                J = md.Ai[None] * (md.c - 4 * md.eps * SIG * md.p * (X[k] + K0)**3)[:, None, :]; P[k] = J @ P[k] @ J.transpose(0, 2, 1) + Q
            X[k] = md.step(X[k].T).T
            if k not in FREE and t % 3 == 0:
                PH = P[k][:, :, s]; G = PH @ np.linalg.inv(P[k][:, s][:, :, s] + R); X[k] = X[k] + np.einsum("nij,nj->ni", G, Y - X[k][:, s]); P[k] = P[k] - G @ PH.transpose(0, 2, 1); P[k] = (P[k] + P[k].transpose(0, 2, 1)) / 2
            E[k].append(rms(X[k] - U, None)); one[k].append(X[k][0])
            if k not in FREE: SD[k].append(np.sqrt(np.trace(P[k], axis1=1, axis2=2).mean() / rod.n))
    return x, {k: np.array(v) for k, v in E.items()}, {k: np.array(v) for k, v in SD.items()}, {k: np.array(v) for k, v in one.items()}, np.array(tr)


def coef(n=200, h0=10., sdl=.7, est=True, steps=N, seed=5, ht=20., pos=(.1, .2, .25), q=.1):
    """熱伝達率 h の対数を状態に付け足す。est=False なら h を h0 のままにする。温度計の誤差だけを n 通りに変える"""
    rng = np.random.default_rng(seed); tr = Rod(h=ht, eps=.8, dt=5.); x, N1 = tr.x, tr.n; s = pick(x, pos); u0 = hump(x, 600., .2, .06); U = tr.run(u0, steps); R = SO**2 * np.eye(len(s)); hs, sd, er = [], [], []
    for i in range(n):
        Y = U[:, s] + rng.normal(0, SO, (steps + 1, len(s))); z = np.r_[u0, np.log(h0)]; P = np.zeros((N1 + 1,) * 2); P[:N1, :N1] = gauss(x, 5., LC); P[N1, N1] = sdl**2 * est; Q = np.zeros_like(P); Q[:N1, :N1] = gauss(x, q, LC); a, b, c = [h0], [sdl * h0], [0.]
        for t in range(1, steps + 1):
            md = Rod(h=np.exp(z[N1]), eps=.8, dt=5.); un = md.step(z[:N1]); J = np.eye(N1 + 1); J[:N1, :N1] = md.jac(z[:N1]); J[:N1, N1] = md.Ai @ (np.exp(z[N1]) * md.p * (TA - un)); z = np.r_[un, z[N1]]; P = J @ P @ J.T + Q
            if t % 3 == 0: G = P[:, s] @ np.linalg.inv(P[np.ix_(s, s)] + R); z = z + G @ (Y[t] - z[s]); P = P - G @ P[s]; P = (P + P.T) / 2
            a.append(np.exp(z[N1])); b.append(np.exp(z[N1]) * np.sqrt(P[N1, N1])); c.append(rms(z[:N1] - U[t]))
        hs.append(a); sd.append(b); er.append(c)
    return np.array(hs), np.array(sd), np.array(er)


if __name__ == "__main__":
    print("C", C, "10 秒 ÷ C", DT / C); print("温度, 放射 kW/m², 傾き, 10 秒後, m の傾き"); [print(T, flux(T) / 1e3, slope(T), m(T), dm(T)) for T in (20., 300., 500., 800., 850., 900.)]
    print("850 ℃：接線", m(800.) + 50 * dm(800.), "本当", m(850.)); print("球：[前の推定, 傾き, 予測, 分散, K, 読み, 修正, 分散]\n", ball()); print("傾きを 800 ℃ で固定\n", ball(fixed=dm(800.)))
    rng = np.random.default_rng(0); z = rng.normal(size=400000)
    f0, fd = fine(800.)
    for sd in (10, 50, 100, 200): v = fine(800 + sd * z)[0]; print("初めの標準偏差", sd, "接線の予測", f0, fd * sd, "40 万個の平均と標準偏差", v.mean(), v.std())
    rod = Rod(h=20., eps=.8, dt=5.); u = rod.run(hump(rod.x, 600., .2, .06), 5)[-1]; J = rod.jac(u); p = np.random.default_rng(0).normal(size=rod.n)
    for e in (10, 1, .1, .01): d = (rod.step(u + e * p) - rod.step(u)) / e; print("微分の確かめ", e, np.linalg.norm(d - J @ p) / np.linalg.norm(J @ p))
    ix = [0, 3, 6, 12, 24, 60, 120]
    print("一定の係数", HR, [(T, flux(T) / (T - TA)) for T in (100., 300., 620.)], "傾き", slope(620.))
    for kw in ({}, dict(bias=250.)):
        x, E, SD, one, tr = bars(**kw); print("熱い棒", kw, "秒", [5 * i for i in ix]); d = np.diff(E["norad"])[2::3]; print("放射を無視：修正の刻みでの誤差の変化（15 秒ごと）", d.round(1)); [print(" ", k, v[ix].round(3), "予想", SD[k][ix].round(3) if k in SD else "") for k, v in E.items()]
        np.savez_compressed(ROOT / f"results/ekf_bars{'_bias' if kw else ''}.npz", x=x, tr=tr, **{"E_" + k: v for k, v in E.items()}, **{"SD_" + k: v for k, v in SD.items()}, **{"X_" + k: v for k, v in one.items()})
    for n, k in ((200, dict()), (200, dict(est=False)), (200, dict(est=False, q=.5))):
        h, s, e = coef(n=n, **k); jx = [i for i in ix + [240, 360] if i < h.shape[1]]; print("h の推定", k, "秒", [5 * i for i in jx], "\n  平均", h.mean(0)[jx], "\n  外れ RMS", rms(h - 20., 0)[jx], "\n  予想", s.mean(0)[jx], "\n  温度の誤差", rms(e, 0)[jx]); np.savez_compressed(ROOT / f"results/ekf_h{'' if k.get('est', True) else '_fix'}{'_q' if 'q' in k else ''}.npz", h=h, s=s, e=e)
