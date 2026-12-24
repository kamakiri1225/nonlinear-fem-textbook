"""5章：Python の計算と、FrontISTR・理論との比較"""
import json
from ch02_models import *
from figstyle import ROOT
OUT = ROOT / "results" / "ch02"; OUT.mkdir(parents=True, exist_ok=True); res, npz = {}, {}
N, E = CUBE; base = [3 * i + k for i, k, _ in sym(N)]; top = 3 * np.where(N[:, 0] == 1)[0]
D = "20261222_"
gap = lambda a, b: float(np.abs(np.asarray(a) - np.asarray(b)).max())


def strain_path(mat, eps, dts=None):
    """1 要素を x 方向に伸び縮みさせる。返すのは σx と相当塑性ひずみ"""
    mo, u, fr, out = ep.Solid(N, E, mat), np.zeros(24), np.setdiff1d(np.arange(24), np.r_[base, top]), []
    for i, (a, b) in enumerate(zip(np.r_[0, eps], eps)):
        d = np.zeros(24); d[top] = b - a
        if dts is not None: mat.dt = dts[i]
        u, _, h = ep.newton(mo, u, np.zeros(24), fr, du0=d, tol=1e-9, maxit=60); out.append((mo.sig[0, :, 0].mean(), mo.state[1].mean() if len(mo.state) > 1 and np.ndim(mo.state[1]) == 2 else 0, len(h)))
    return np.array(out)


def sx(name):
    m = nres(name); return np.array([fres(name, k)[1][0, :, 0].mean() for k in range(1, m + 1)])


# ---- 5.3 くり返し ----
cyc = np.r_[np.arange(1, 61) * 1e-4, .006 - np.arange(1, 121) * 1e-4, -.006 + np.arange(1, 121) * 1e-4]
c = {k: v for k, v in CYC.items() if k != "H"}
iso, kin = strain_path(ep.J2(**c, H=CYC["H"]), cyc), strain_path(ep.J2(**c, Hk=CYC["H"]), cyc)
f_iso, f_kin = sx(D + "035_cyclic_iso"), sx(D + "036_cyclic_kin")
if (FR / (D + "044_cyclic_kin_fixed") / "solver.log").exists():
    f_fix = sx(D + "044_cyclic_kin_fixed")
else:                                                  # 直した FrontISTR がないとき
    print("044 の結果がない。移動硬化の FrontISTR（直した版）は比べない"); f_fix = np.full_like(f_kin, np.nan)
res["cyclic"] = dict(iso=gap(iso[:, 0], f_iso), kin=gap(kin[:, 0], f_kin), kin_fixed=gap(kin[:, 0], f_fix), top=[iso[59, 0], kin[59, 0], f_kin[59], f_fix[59]], end=[iso[-1, 0], kin[-1, 0], f_kin[-1], f_fix[-1]], bottom=[iso[179, 0], kin[179, 0], f_kin[179], f_fix[179]])
npz.update(cyc=cyc, iso=iso[:, 0], kin=kin[:, 0], f_kin=f_kin, f_iso=f_iso, f_fix=f_fix)
print("くり返し", res["cyclic"])

# ---- 5.2 引張試験 ----
tab = table(); e = np.arange(1, 151) * .001; lam = 1 + e
tr, nm = (np.array([fres(D + n, k)[0]["REACTION_FORCE"][N[:, 0] == 1, 0].sum() for k in range(1, 151)]) for n in ("037_tensile_multilinear", "038_tensile_nominal_input"))
s_true = sx(D + "037_tensile_multilinear")
i = [int(round(v * 10)) - 1 for v in TEST[1:, 0]]
res["tensile"] = dict(test=TEST[1:, 1].tolist(), true_input=tr[i].tolist(), nominal_input=nm[i].tolist(), s_true=s_true[i].tolist(), table=tab.tolist())
print("引張試験", TEST[1:, 1], "\n 真応力で入力", tr[i].round(1), "\n 公称で入力", nm[i].round(1), "\n 真応力", s_true[i].round(1))
small = strain_path(fm.J2Table(E_T, .3, tab), np.arange(1, 101) * 2e-4)     # 微小ひずみで、表の値と合うか
res["table_python"] = gap(small[:, 0], np.minimum(E_T * np.arange(1, 101) * 2e-4, np.interp(small[:, 1], tab[:, 0], tab[:, 1]))); print("折れ線（Python と表）", res["table_python"], "反復の最大", small[:, 2].max())
npz.update(e=e, tr=tr, nm=nm, s_true=s_true)

# ---- 5.5 粘弾性 ----
mv = fm.Prony(**VIS); eps = np.array([[0, 0, 0, .01, 0, 0.]]); st = mv.start((1,)); out = []
for t0, t1 in zip(np.r_[0, .001, np.arange(.501, 60.4, .5)][:-1], np.r_[0, .001, np.arange(.501, 60.4, .5)][1:]):
    mv.dt = t1 - t0; s, _, st = mv(eps, st); out.append((t1, s[0, 3]))
out = np.array(out); m = nres(D + "039_visco_shear"); fv = np.array([fres(D + "039_visco_shear", k)[1][0, 0, 3] for k in range(1, m + 1)])
G0 = VIS["E"] / 2 / (1 + VIS["nu"]); relax = lambda t: G0 * .01 * (1 - .7 + sum(g * np.exp(-t / tau) for g, tau in VIS["terms"]))
n = min(m, len(out)); res["visco"] = dict(py_fistr=gap(out[:n, 1], fv[:n]), theory=gap(out[1:, 1], relax(out[1:, 0])), s0=float(out[0, 1]), s60=float(out[-1, 1]), n=[m, len(out)]); print("粘弾性", res["visco"])
# 引っ張る速さを変える（ひずみ 1 % まで）
rate = {}
for T in (.1, 3.0, 300.0):
    ma = fm.Prony(**VIS); q = strain_path(ma, np.linspace(0, .01, 101)[1:], np.full(100, T / 100)); rate[T] = q[:, 0]; print("  1 % まで", T, "秒：", q[-1, 0])
# 1 段の刻みの影響
for dt in (.001, .5, 2.0):
    ma = fm.Prony(**VIS); ma.dt = dt; s, *_ = ma(eps, ma.start((1,))); print("  最初の段階", dt, "秒：", s[0, 3], "理論", relax(dt))
npz.update(vt=out[:, 0], vs=out[:, 1], vf=fv, **{f"rate{k}": v for k, v in zip("abc", rate.values())})

# ---- 5.6 クリープ：1 要素 ----
A_, n_, Ey = CRP["A"], CRP["n"], CRP["E"]; mats = lambda: fm.Norton(**CRP)
f40 = np.array([fres(D + "040_creep_constant_stress", k)[0]["DISPLACEMENT"][6, 0] for k in range(1, 102)]); th = 100 / Ey + A_ * 100**n_ * np.arange(101) * 10
res["creep_const"] = dict(fistr=[f40[0], f40[-1]], theory=[th[0], th[-1]]); print("クリープ 一定応力", res["creep_const"])
sig_th = lambda t: (150.0**(1 - n_) + (n_ - 1) * Ey * A_ * t)**(1 / (1 - n_))
f41 = sx(D + "041_creep_relaxation"); t41 = np.arange(len(f41)) * 2.0
py = {dt: strain_path(mats(), np.full(int(1000 / dt) + 1, .001), np.r_[0, np.full(int(1000 / dt), dt)])[:, 0] for dt in (2.0, 20.0, 100.0)}
res["creep_relax"] = dict(py_fistr=gap(py[2.0], f41), theory_end=float(sig_th(1000.)), end={k: float(v[-1]) for k, v in py.items()}, max_err={k: gap(v, sig_th(np.arange(len(v)) * k)) for k, v in py.items()})
print("クリープ 応力緩和", res["creep_relax"]); npz.update(f41=f41, t41=t41, **{f"r{int(k)}": v for k, v in py.items()})

# ---- 5.4 4点曲げ ----
Nb, Eb, bc, f = beam(); mo = ep.Solid(Nb, Eb, ep.J2(**BND)); fr = free_dofs(Nb, bc); fac = np.r_[np.arange(1, 29) / 20, 1.4 * (1 - 1/600), 1.4 * (1 - 1/600) * np.arange(4, -1, -1) / 5]
u, us, ss = np.zeros(Nb.size), [], []
for c_ in fac:
    u, _, h = ep.newton(mo, u, c_ * MY * f.ravel(), fr, tol=1e-9); us.append(u.reshape(-1, 3).copy()); ss.append(mo.sig.copy())
us = np.array(us); X = gauss_x(Nb, Eb); col = (X[..., 0] < 1.5)
kap = lambda U: np.polyfit(Nb[np.isclose(Nb[:, 0], 15) & (Nb[:, 2] == 0)][:, 1], U[np.isclose(Nb[:, 0], 15) & (Nb[:, 2] == 0)][:, 0], 1)[0] / 15
K1 = 2 * BND["sy"] / (BND["E"] * HB); kf = np.array([abs(kap(U)) / K1 for U in us]); name = D + "042_bending_springback"
res["bend"] = dict(kappa_max=[kf[27], kappa(1.4)], kappa_res=[kf[-1], kappa(1.4) - 1.4], fac=fac.tolist(), kf=kf.tolist())
for tag, k in (("load", 28), ("unload", 34)):
    a, s, _ = fres(name, k); res["bend"]["u_" + tag] = gap(a["DISPLACEMENT"], us[k - 1]); res["bend"]["s_" + tag] = gap(np.sort(s, 1), np.sort(ss[k - 1], 1))
i0 = int(np.argmin(abs(Nb - [60, 0, 0]).sum(1))); res["bend"]["defl"] = [float(us[27][i0, 1]), float(us[-1][i0, 1])]
print("曲げ", {k: v for k, v in res["bend"].items() if k not in ("fac", "kf")})
npz.update(by=X[col][:, 1], bs1=ss[27][col][:, 0], bs2=ss[-1][col][:, 0], fac=fac, kf=kf)

# ---- 5.7 円筒のクリープ ----
Nc, Ec, bc, f = cylinder(); ma = mats(); mo = ep.Solid(Nc, Ec, ma); fr = free_dofs(Nc, bc); u = np.zeros(Nc.size); T, hist = [0.0], []
u, *_ = ep.newton(mo, u, PC * f.ravel(), fr); X = gauss_x(Nc, Ec); r, *_ = polar(mo.sig, X); inner = np.argmin(r); hist.append(mo.sig.copy()); uo = [u.reshape(-1, 3).copy()]
for n, dt in TS:
    for _ in range(n):
        ma.dt = dt; u, *_ = ep.newton(mo, u, PC * f.ravel(), fr, tol=1e-9); T.append(T[-1] + dt); hist.append(mo.sig.copy()); uo.append(u.reshape(-1, 3).copy())
name = D + "043_creep_cylinder"; su, ssg = 0, 0
for k in range(len(T)):
    a, s, _ = fres(name, k + 1); su = max(su, gap(a["DISPLACEMENT"], uo[k])); ssg = max(ssg, gap(np.sort(s, 1), np.sort(hist[k], 1)))
P = [polar(h, X) for h in hist]; a, b = creep_cyl(r)
res["creep_cyl"] = dict(T=T[-1], u=su, u_max=float(abs(uo[-1]).max()), s=ssg, end_err=[gap(P[-1][1], a), gap(P[-1][2], b)], th_in=[float(P[0][2].ravel()[inner]), float(P[-1][2].ravel()[inner])], th_max=[float(P[0][2].max()), float(P[-1][2].max())]); print("円筒クリープ", res["creep_cyl"])
npz.update(cr=r, cT=T, cst=np.array([p[2] for p in P]), csr=np.array([p[1] for p in P]))
res['bend']['s_err'] = [gap(npz['bs1'], np.sign(np.mean(npz['bs1'] * -npz['by'])) * bend_stress(npz['by'], 1.4))]
(OUT / "calc.json").write_text(json.dumps(res, indent=1, default=float)); np.savez(OUT / "calc.npz", **npz)
