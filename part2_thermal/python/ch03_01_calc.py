"""第3章：熱い鋼の板を冷やす。集中熱容量、級数の理論解、時間の進め方、FrontISTR との比較"""
from common import *
from scipy.optimize import brentq
k, rho, c = 50., 7850., 480.; al = k / rho / c; b = .02; T0, Ta = 100., 20.       # 厚さ 40 mm の板の半分 b
def exact(x, t, h, n=60):
    """平板の理論解（級数）。x は中心からの距離"""
    Bi = h * b / k; z = [brentq(lambda s: s * np.sin(s) - Bi * np.cos(s), i * np.pi + 1e-12, (i + .5) * np.pi - 1e-12) for i in range(n)]
    x = np.atleast_1d(x)[:, None, None]; t = np.atleast_1d(t)[None, :, None]; z = np.array(z)
    return Ta + (T0 - Ta) * (4 * np.sin(z) / (2 * z + np.sin(2 * z)) * np.exp(-z**2 * al * t / b**2) * np.cos(z * x / b)).sum(-1)
lump = lambda t, h: Ta + (T0 - Ta) * np.exp(-h * t / (rho * c * b))
print("温度の伝わりやすさ α =", al, "m²/s")
for h in (50., 5000.):
    tau = rho * c * b / h; t = tau * np.log(2); print(f"h={h:.0f} ビオ数 {h * b / k:.2f} 時定数 {tau:.1f} s  半分冷える時刻 {t:.1f} s：集中 {lump(t, h):.2f} 中心 {exact(0, t, h)[0, 0]:.2f} 表面 {exact(b, t, h)[0, 0]:.2f} ℃")
f = lambda h: brentq(lambda t: exact(0, t, h)[0, 0] - 25., .1, 1e5)
print("中心が 25 ℃ になる時刻", {h: (round(f(h), 1), round(brentq(lambda t: lump(t, h) - 25, .01, 1e5), 1)) for h in (50., 5000.)})

# ---- 3.4 時間の進め方：水で冷やす（h = 5000）----
def model(n, h=5000.):
    X, el = grid(np.linspace(0, b, n + 1), np.linspace(0, b / n, 2)); of = outer_faces(el); s = pick(X, of, lambda p: p[:, 0] > b - 1e-9)
    H, f = fem.film(X, s[2], h, Ta); return X, el, s, fem.capacity(X, el, rho * c), fem.conduction(X, el, k), H, f
X, el, s, C, Kc, H, fh = model(20); K = Kc + H; one = np.full(len(X), T0); ctr, srf = at(X, 0, 0), at(X, b, 0)
import scipy.sparse as sp
lam = np.linalg.eigvals((sp.diags(1 / C) @ K).toarray()).real.max(); dtc = 2 / lam
print("陽解法の限界 dt =", dtc, "s  目安 Δx²/(2α) =", (b / 20)**2 / 2 / al)
runs = {}
for tag, th, dt in (("ex_ok", 0, dtc * .95), ("ex_ng", 0, dtc * 1.03), ("cn2", .5, 2.), ("be2", 1., 2.), ("cn05", .5, .5), ("be05", 1., .5)):
    n = int(round(20 / dt)); runs[tag] = np.column_stack([np.arange(n + 1) * dt, fem.transient(C, K, fh, one, dt, n, th)[:, [ctr, srf]]])
    print(tag, f"dt {dt:.4f} 10 s の中心 {np.interp(10, runs[tag][:, 0], runs[tag][:, 1]):.3f}（理論 {exact(0, 10, 5000.)[0, 0]:.3f}） 表面の最低 {runs[tag][:, 2].min():.2f}")
err = []
for dt in (4., 2., 1., .5, .25):
    n = int(20 / dt); r = [abs(fem.transient(C, K, fh, one, dt, n, th)[n // 2 if dt < 4 else 0, ctr] - exact(0, 10, 5000.)[0, 0]) if dt < 4 else np.nan for th in (1., .5)]; err.append((dt, *r))
print("時間刻みと 10 s の中心の誤差（後退オイラー, クランク・ニコルソン）\n", np.round(err, 4))
print("要素の数と 1 s の表面", [(n, round(float(fem.transient(m[3], m[4] + m[5], m[6], np.full(len(m[0]), T0), .02, 50, .5)[-1, at(m[0], b, 0)]), 2)) for n in (2, 5, 10, 20, 40) for m in [model(n)]], "理論", exact(b, 1, 5000.)[0, 0])

# ---- 3.6 FrontISTR ----
res = {}
for nm, beta, dt in (("005_quench_be", 1.0, .5), ("006_quench_default", None, .5)):
    (FR / nm).mkdir(parents=True, exist_ok=True); write_mesh(FR / nm / "model.msh", X, el, [heat_mat("STEEL", STEEL)], kind="plane_strain", sgrp=dict(WATER=s))
    heat_case(nm, "model.msh", f"!SFILM\nWATER, 5000., {Ta}", dt, 20., beta, T0, 1); r = np.array([temp(nm, i)[[ctr, srf]] for i in range(41)]); res[nm[:3]] = r
    p = runs["be05" if beta == 1 else "cn05"][:41, 1:]; print(nm, "10 s の中心", r[20, 0], "Python との差の最大", abs(r - p).max(), "理論との差", abs(r[20, 0] - exact(0, 10, 5000.)[0, 0]))
# 熱容量の書き方を確かめる：FrontISTR の既定は、伝導だけ θ=0.5、熱伝達は後退オイラー
import scipy.sparse.linalg as spl
A, B = sp.diags(C / .5) + .5 * Kc + H, sp.diags(C / .5) - .5 * Kc; T = one.copy(); q = [T[[ctr, srf]]]
for i in range(40):
    T = spl.spsolve(A.tocsc(), B @ T + fh); q.append(T[[ctr, srf]])
print("伝導だけ θ=0.5 にした Python との差", abs(np.array(q) - res["006"]).max())
xs = np.linspace(0, b, 41); ts = np.array([0, 1, 2, 5, 10, 20.])
save("ch03", xs=xs, ts=ts, p50=exact(xs, ts * 100 + 1e-9, 50.), p5000=exact(xs, ts + 1e-3, 5000.), tt=np.linspace(.01, 20, 300), e5000=exact(np.array([0, b]), np.linspace(.01, 20, 300), 5000.), err=err, fi=res["005"], **runs)
