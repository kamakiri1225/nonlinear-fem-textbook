"""8章：Python の計算と、理論・FrontISTR との比較（5 分くらい）"""
import json
import scipy.sparse.linalg as spl
from ch08_models import *
from fem_arc import *
from figstyle import ROOT
OUT = ROOT / "results" / "ch08"; OUT.mkdir(parents=True, exist_ok=True); D = "20261222_"; res, npz = {}, {}
gap = lambda a, b: float(np.abs(np.asarray(a) - np.asarray(b)).max())

# ---- 8.2 大たわみ ----
mo, N, E, fr, tip, w = beam(); c = tip[2]; f = np.zeros(N.size); f[2*tip + 1] = w; F1 = EI / L**2; u = np.zeros(N.size); T, us = [], []
K0 = mo(u)[1]; lin = np.zeros(N.size); lin[fr] = spl.spsolve(K0[fr][:, fr], f[fr]); res["lin"] = [float(lin[2*c + 1] * F1 / L), 1 / 3]
for q in np.arange(1, 21) / 2:
    u, it = load_step(mo, u, f * q * F1, fr); us.append(u.reshape(-1, 2).copy()); T.append([q, -u[2*c] / L, u[2*c + 1] / L, 1 - elastica(q, np.pi/2)[0], elastica(q, np.pi/2)[1], it])
T = np.array(T); Fu = [gres(D + "055_large_deflection", k, len(N)) for k in range(1, 21)]; npz.update(big=T, bigf=np.array([[-a[c, 0], a[c, 1]] for a in Fu]) / L)
res["big"] = dict(u=max(gap(a, b) for a, b in zip(us, Fu)), rows=T[[0, 1, 3, 9, 19]].tolist(), theory_err=[gap(T[:, 1], T[:, 3]), gap(T[:, 2], T[:, 4])]); print("大たわみ", res["lin"], res["big"])

# ---- 8.3 軸の力と横の硬さ ----
s0 = 1 / lin[2*c + 1]; ax = np.zeros(N.size); ax[2*tip] = -w * PCR; rows = []
for r in np.r_[-3:0:.5, 0:.96:.1, .95, .99]:                             # 圧縮が正
    u, _ = load_step(mo, np.zeros(N.size), ax * r, fr) if r else (np.zeros(N.size), 0); K = mo(u)[1]; v = spl.spsolve(K[fr][:, fr], f[fr]); z = np.zeros(N.size); z[fr] = v; rows.append([r, 1 / z[2*c + 1] / s0, lateral(r)])
npz["stiff"] = np.array(rows); res["stiff"] = rows; print("横の硬さ", np.round(rows, 4).tolist())
e = 1e-3; u, _ = load_step(mo, np.zeros(N.size), ax * e, fr); KG = (mo(u)[1] - K0) / e; A, B = K0[fr][:, fr], KG[fr][:, fr]          # 線形座屈：(K0 + λ KG) φ = 0
mu, phi = spl.eigsh(-B, 3, A, which="LA"); lam = np.sort(1 / mu); res["buck"] = [lam.tolist(), [1.0, 9.0, 25.0], PCR]; print("座屈荷重／理論", lam)
o = np.argsort(1 / mu); M = np.zeros((3, N.size)); M[:, fr] = phi[:, o].T; npz["modes"] = M.reshape(3, -1, 2)[:, np.isclose(N[:, 1], 0)]; npz["mx"] = N[np.isclose(N[:, 1], 0), 0]

# ---- 8.4 柱の座屈（横に 0.2 % の力）----
g = np.zeros(N.size); g[2*tip], g[2*tip + 1] = -w * PCR, .002 * w * PCR
for ecc in (.002, .02):
    g[2*tip + 1] = ecc * w * PCR; u, col, uc = np.zeros(N.size), [], []
    for k in range(1, 27): u, it = load_step(mo, u, g * k * .05, fr); col.append([k * .05, u[2*c + 1] / L, -u[2*c] / L, it]); uc.append(u.reshape(-1, 2).copy())
    npz[f"col{ecc}"] = np.array(col)
    if ecc == .002: Fu = [gres(D + "056_column_buckling", k, len(N)) for k in range(1, 27)]; res["col"] = dict(u=max(gap(a, b) for a, b in zip(uc, Fu)), rows=np.array(col)[[9, 17, 19, 20, 21, 25]].tolist(), its=[int(a[3]) for a in col]); npz["colf"] = np.array([a[c, 1] for a in Fu]) / L
th = np.array([[r, elastica(r * np.pi**2 / 4, np.pi)[1]] for r in np.r_[1.002, 1.005, 1.01, 1.02:1.31:.02]]); npz["colth"] = th; res["col"]["theory"] = th[[-6, -1]].tolist(); print("柱", res["col"])

# ---- 8.5 アーチ ----
mo, X, E, fr, end, mid, top = arch(400); f = np.zeros(X.size); f[2*top + 1] = -.5; t = 2*top + 1; u, d, ua = np.zeros(X.size), [], []
for k in range(1, 37): u, l, it = disp_step(mo, u, -k * .5, f, fr, t); d.append([k * .5, l, it]); ua.append(u.reshape(-1, 2).copy())
d = np.array(d); name = D + "057_arch_disp"; Fu, rf = [], []
for k in range(1, 37):
    a = read_result(FR / name / f"model.res.0.{k}")[0]; Fu.append(a["DISPLACEMENT"][:len(X), :2]); rf.append(-2 * (a["REACTION_FORCE"][top, 1] + a["REACTION_FORCE"][top + len(X), 1]))
i = int(d[:25, 1].argmax()); j = 10 + int(d[10:, 1].argmin()); res["arch"] = dict(u=max(gap(a, b) for a, b in zip(ua, Fu)), P=gap(d[:, 1], rf), top=d[i].tolist(), low=d[j].tolist()); npz.update(arch=d, archf=np.array(rf))
o = arc_length(mo, 100 * f, fr, 8.0, 60); npz["arc"] = np.array([[-a[t], 100 * b, it] for a, b, it in o]); res["arch"]["arc_max"] = float(npz["arc"][:30, 1].max()); res["arch"]["arc_it"] = [int(x) for *_, x in o]
u, lo = np.zeros(X.size), []
for P in range(20, 501, 20): u, it = load_step(mo, u, P * f, fr); lo.append([P, -u[t], it])
npz["load"] = np.array(lo); log = (FR / (D + "058_arch_load") / "solver.log").read_text(errors="replace"); its = [len(b.split(" iter:")) - 1 for b in log.split("sub_step=")[1:]]; m = nres(D + "058_arch_load")
Fl = [gres(D + "058_arch_load", k, len(X))[top, 1] for k in range(1, min(m, 25) + 1)]; npz["loadf"] = -np.array(Fl); res["arch"].update(load=[[P, x, it] for P, x, it in lo][14:], fistr_load=[-x for x in Fl][14:], fistr_its=its, fail="Fail" in log); print("アーチ", res["arch"])
(OUT / "calc.json").write_text(json.dumps(res, indent=1, default=float)); np.savez(OUT / "calc.npz", **npz)
