"""第4章：放射と、温度で変わる物性。ニュートン法、鋼の板の冷却、FrontISTR との比較"""
from common import *
from scipy.integrate import solve_ivp
SB, eps, Ta = 5.670374e-8, .8, 20.; Z = 273.15
# ---- 4.2 1 点のつり合い：片側から q = 10 kW/m² を受ける薄い板 ----
q, h = 1e4, 10.; T = 20.; hist = [T]
g = lambda T: eps * SB * ((T + Z)**4 - (Ta + Z)**4) + h * (T - Ta) - q
for i in range(20):
    d = g(T) / (4 * eps * SB * (T + Z)**3 + h); T -= d; hist.append(T)
    if abs(d) < 1e-10: break
print("ニュートン法", np.round(hist, 4)); print("放射の分", eps * SB * ((T + Z)**4 - (Ta + Z)**4), "対流の分", h * (T - Ta), "放射なし", Ta + q / h)
hr = lambda T: eps * SB * ((T + Z)**2 + (Ta + Z)**2) * (T + Ta + 2 * Z)
print("放射を熱伝達率に直すと", {t: round(hr(t), 1) for t in (50, 100, 200, 400, 600, 800)})

# ---- 4.3 温度で変わる熱伝導率：厚さ 0.1 m の壁、両面 800 ℃ と 0 ℃ ----
k0, bt = 50., -5e-4; kk = lambda T: k0 * (1 + bt * T); X, el = grid(np.linspace(0, .1, 21), np.linspace(0, .005, 2)); L, R = np.where(X[:, 0] < 1e-9)[0], np.where(X[:, 0] > .1 - 1e-9)[0]
fx = {**{i: 800. for i in L}, **{i: 0. for i in R}}; T = np.full(len(X), 400.)
for i in range(30):
    T1 = fem.solve(fem.conduction(X, el, kk, T=T), np.zeros(len(X)), fx); e = abs(T1 - T).max(); T = T1
    if e < 1e-8: break
F = lambda t: t + bt * t**2 / 2; S = F(800.) * (1 - X[:, 0] / .1); Tex = (-1 + np.sqrt(1 + 2 * bt * S)) / bt
print("k(T) の壁：反復", i + 1, "中央", T[at(X, .05, 0)], "理論", Tex[at(X, .05, 0)], "k 一定なら 400", "熱流束", k0 * F(800.) / .1)

# ---- 4.4 800 ℃ の鋼の板（200×200×10 mm）を空気中で冷やす ----
m = STEEL; V, A = .2 * .2 * .01, 2 * .04 + 4 * .002; mc = m["rho"] * m["c"] * V
def cool(rad, conv, end=4200.):
    f = lambda t, T: -A * (conv * h * (T - Ta) + rad * eps * SB * ((T + Z)**4 - (Ta + Z)**4)) / mc
    return solve_ivp(f, (0, end), [800.], rtol=1e-10, atol=1e-8, dense_output=True).sol
s = cool(1, 1); tt = np.linspace(0, 4200, 421); print("集中熱容量", {t: round(float(s(t)[0]), 2) for t in (60, 300, 600, 1800, 3600)}, "ビオ数", (h + hr(800)) * .005 / 50)
from scipy.optimize import brentq
print("100 ℃ になる時刻 [分]：両方", brentq(lambda t: s(t)[0] - 100, 1, 3600) / 60, "放射だけ", brentq(lambda t: cool(1, 0, 40000)(t)[0] - 100, 1, 40000) / 60, "対流だけ", brentq(lambda t: cool(0, 1, 40000)(t)[0] - 100, 1, 40000) / 60)
# 立体（1/8 モデル）
X, el = grid(np.linspace(0, .1, 21), np.linspace(0, .1, 21), np.linspace(0, .005, 4)); of = outer_faces(el); sf = pick(X, of, lambda p: (p[:, 0] > .1 - 1e-9) | (p[:, 1] > .1 - 1e-9) | (p[:, 2] > .005 - 1e-9))
C, Kc = fem.capacity(X, el, m["rho"] * m["c"]), fem.conduction(X, el, m["k"]); Ar, M = fem.face_mass(X, sf[2])
import scipy.sparse as sp, scipy.sparse.linalg as spl
GP = np.array([[-1, -1], [1, -1], [-1, 1], [1, 1.]]) / np.sqrt(3)
def radiate(T):
    """放射の熱 ∫ N^T q(T) dA と、その T での微分"""
    r = np.zeros(len(T)); K = 0; Te = T[sf[2]]
    for p in GP:
        N, _ = fem.shape(p); t = Te @ N + Z; r += fem.add(sf[2], (Ar / 4 * eps * SB * (t**4 - (Ta + Z)**4))[:, None] * N, len(T)); K = K + (Ar / 4 * 4 * eps * SB * t**3)[:, None, None] * np.outer(N, N)
    return r, fem.assemble(sf[2], K, len(T))
H, fh = fem.film(X, sf[2], h, Ta); its = []
def march(dt, end):
    """後退オイラー。時間刻みごとにニュートン法で放射をつり合わせる"""
    T = np.full(len(X), 800.); out = [T]
    for n in range(int(round(end / dt))):
        T1 = T.copy()
        for it in range(1, 20):
            r, Kr = radiate(T1); R = C * (T1 - T) / dt + (Kc + H) @ T1 - fh + r
            d = spl.spsolve((sp.diags(C / dt) + Kc + H + Kr).tocsc(), -R); T1 = T1 + d
            if abs(d).max() < 1e-8: break
        its.append(it); T = T1; out.append(T)
    return np.array(out)
for d in (20., 10., 5., 2.):
    print("時間刻み", d, "s：300 s の平均", march(d, 300.)[-1] @ C / C.sum())
dt = 10.; hist3 = march(dt, 3600.); mean = hist3 @ C / C.sum(); cen, cor = at(X, 0, 0, 0), at(X, .1, .1, .005)
print("立体 Python：平均", {t: round(mean[t // 10], 2) for t in (60, 300, 600, 1800, 3600)}, "300 s の中心と角", hist3[30, [cen, cor]], "反復", max(its), "回まで")
nm = "007_radiation_cool"; (FR / nm).mkdir(parents=True, exist_ok=True)
write_mesh(FR / nm / "model.msh", X, el, [heat_mat("STEEL", STEEL)], sgrp=dict(SURF=sf))
p = FR / nm / "model.msh"; p.write_text(p.read_text().replace("!NODE\n", "!ZERO\n-273.15\n!NODE\n", 1), newline="\n")     # 絶対零度
heat_case(nm, "model.msh", f"!SFILM\nSURF, {h}, {Ta}\n!SRADIATE\nSURF, {eps * SB:.6e}, {Ta}", f"{dt}", 3600., 1.0, 800., 6); Tf = np.array([temp(nm, i) for i in range(0, 361, 6)])
print("FrontISTR との差の最大", abs(Tf - hist3[::6]).max(), "300 s の中心と角", Tf[5, [cen, cor]])
for i in (0, 1, 5, 10, 30):
    write_vtu(ROOT / f"results/ch04/cool_{i}.vtu", X, el, dict(T=Tf[i]))
save("ch04", tt=tt, both=s(tt)[0], rad=cool(1, 0)(tt)[0], conv=cool(0, 1)(tt)[0], t3=np.arange(361) * dt, mean=mean, cen=hist3[:, cen], cor=hist3[:, cor], newton=hist, hrT=np.linspace(20, 800, 50), hr=hr(np.linspace(20, 800, 50)))
