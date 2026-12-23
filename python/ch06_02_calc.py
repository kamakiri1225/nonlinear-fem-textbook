"""6章：Python の計算と、理論・FrontISTR との比較"""
import json, time
import scipy.sparse as sp
from ch06_models import *
from ch04_models import free_dofs
from figstyle import ROOT
OUT = ROOT / "results" / "ch06"; OUT.mkdir(parents=True, exist_ok=True); res, npz = {}, {}
D = "20261222_"; gap = lambda a, b: float(np.abs(np.asarray(a) - np.asarray(b)).max())

# ---- 6.2〜6.3 壁の手前のばね：k = 1000 N/mm、すき間 0.1 mm、300 N ----
k, g, F = 1000.0, .1, 300.0
res["spring"] = dict(exact=[g, F - k * g], penalty={e: [(F + e * g) / (k + e), e * ((F + e * g) / (k + e) - g)] for e in (1e3, 1e4, 1e5, 1e6)})
lam, aug = 0.0, []
for _ in range(6):                                                      # 拡大ラグランジュ法、ε = 1e4
    u = (F - lam + 1e4 * g) / (k + 1e4); lam += 1e4 * (u - g); aug.append([u, lam])
res["spring"]["aug"] = aug; print("ばね", res["spring"])

# ---- 6.5 二重円筒 ----
N, E, bc, f, sl, ma = two_rings(); K = fc.stiffness(N, E, EM, NU); fr = free_dofs(N, bc)
slave = np.unique(faces(E, *sl)); ct = fc.Contact(N, slave, E[ma[0]][:, OUTW[6]])
print("すき間", ct.g0.min(), ct.g0.max(), "法線", ct.n[0]); assert ct.g0.min() > 0
area = np.array([sum(np.linalg.norm(np.cross(N[q[1]] - N[q[0]], N[q[3]] - N[q[0]])) / 4 for q in faces(E, *sl) if s in q) for s in slave])
rad = lambda u, r: np.hypot(*(N + u.reshape(-1, 3))[np.isclose(np.hypot(N[:, 0], N[:, 1]), r)][:, :2].T).mean() - r
rows, act = [], None
for p in range(10, 101, 10):
    u, q, it = fc.solve(K, p * f.ravel(), fr, ct, act=act); act = q > 0
    rows.append([p, rad(u, RA), rad(u, RB + GAP), (q / area).mean(), (q / area).max() - (q / area).min(), it])
rows = np.array(rows); th = np.array([[ring_pc(p), lame(p, ring_pc(p), RA, RM, RA)[0], lame(ring_pc(p), 0, RM + GAP, RB + GAP, RB + GAP)[0]] for p in rows[:, 0]])
print("二重円筒 p, 内, 外, 接触圧, ばらつき, 反復\n", rows.round(5), "\n理論 接触圧, 内, 外\n", th.round(5))
F45 = [cres(D + "045_contact_rings", k)[0] for k in range(1, 11)]; 
fo = np.array([rad(a["DISPLACEMENT"].ravel(), RB + GAP) for a in F45])
nf = lambda a: np.linalg.norm(a["CONTACT_NFORCE"], axis=1)[slave] / area
print("FrontISTR 外", fo.round(5), "\n 接触圧", [round(float(nf(a).mean()), 3) for a in F45])
res["rings"] = dict(py=rows.tolist(), th=th.tolist(), fistr_out=fo.tolist(), u=gap(F45[-1]["DISPLACEMENT"].ravel(), u), fistr_pc=[float(nf(a).mean()) for a in F45], close=GAP / lame(1, 0, RA, RM, RM)[0])
up, qp = {}, {}
for e in (1e4, 1e5, 1e6, 1e7, 1e9):
    v, w, _ = fc.solve(K, 100 * f.ravel(), fr, ct, act=act, method="penalty", eps=e); g_ = ct.g0 + ct.C @ v; up[e] = [float(-g_.min()), float((w / area).mean())]
res["rings"]["penalty"] = up; print("ペナルティ：突き抜け, 接触圧", up)

# 焼きばめ：重なり 0.05 mm
Ns, Es, bs, _, sl, ma = two_rings(-GAP); Ks = fc.stiffness(Ns, Es, EM, NU); cs = fc.Contact(Ns, slave, Es[ma[0]][:, OUTW[6]])
u, q, it = fc.solve(Ks, np.zeros(Ns.size), free_dofs(Ns, bs), cs, act=np.ones(len(slave), bool))
pc = GAP / (lame(1, 0, RM - GAP, RB - GAP, RM - GAP)[0] - lame(0, 1, RA, RM, RM)[0]); st = lame(0, pc, RA, RM, RA)[1], lame(pc, 0, RM - GAP, RB - GAP, RM - GAP)[1]
res["shrink"] = dict(py=float((q / area).mean()), th=pc, hoop=st, r_in=float(np.hypot(*(Ns + u.reshape(-1, 3))[np.isclose(np.hypot(Ns[:, 0], Ns[:, 1]), RA)][:, :2].T).mean() - RA), r_in_th=lame(0, pc, RA, RM, RA)[0])
try:
    a = cres(D + "046_contact_shrink_fit", 1)[0]; res["shrink"].update(fistr=float(nf(a).mean()), u=gap(a["DISPLACEMENT"].ravel(), u))
except Exception as x: print("046", x)
print("焼きばめ", res["shrink"])

# ---- 6.6 ヘルツ ----
def run_hertz(h, n, m, delta=.1):
    N, E, bc, top, sl, ma, x = hertz(h, n, m); K = fc.stiffness(N, E, EM, NU); fr = np.setdiff1d(free_dofs(N, bc), 3 * top + 1); u0 = np.zeros(N.size); u0[3 * top + 1] = -delta
    slave = np.unique(faces(E, *sl)); ct = fc.Contact(N, slave, E[ma[0]][:, OUTW[5]]); ct.g0[abs(ct.g0) < 1e-9] = 0
    act = ct.g0 < .02; u, q, it = fc.solve(K, np.zeros(N.size), fr, ct, u0=u0, act=act)
    xs = N[slave, 0]; ux = np.unique(xs.round(9)); fx = np.array([q[abs(xs - a) < 1e-6].sum() for a in ux]); w = np.gradient(ux); w[0] = (ux[1] - ux[0]) / 2; w[1:-1] = (ux[2:] - ux[:-2]) / 2
    P = 2 * q.sum(); a, p0 = hertz_theory(P); return N, E, u, ux, fx / w, P, a, p0, it, slave, ct


print("法線の向き", end=" "); H = {}
for h, n, m in ((.8, 5, 6), (.4, 10, 10), (.2, 20, 14), (.1, 40, 18)):
    t = time.time(); N, E, u, x, p, P, a, p0, it, slave, ct = run_hertz(h, n, m); H[h] = (x, p, P, a, p0); print(h, "すき間最小", ct.g0.min(), "P", P, "a", a, "p0 理論", p0, "計算", p.max(), "当たる節点", (p > 0).sum(), "反復", it, round(time.time() - t, 1), "秒")
    npz[f"hx{h}"], npz[f"hp{h}"] = x, p; res.setdefault("hertz", {})[h] = dict(P=P, a=a, p0=p0, pmax=float(p.max()), edge=float(x[p > 0].max()), it=it)
    if h == .2:
        A = cres(D + "047_contact_hertz", 10)[0]; res["hertz"]["fistr_u"] = gap(A["DISPLACEMENT"].ravel(), u); Q = np.linalg.norm(A["CONTACT_NFORCE"], axis=1)[slave]
        xs = N[slave, 0]; fx = np.array([Q[abs(xs - b) < 1e-6].sum() for b in x]); w = np.r_[(x[1] - x[0]) / 2, (x[2:] - x[:-2]) / 2, (x[-1] - x[-2]) / 2]; npz["hfp"] = fx / w
        print("   FrontISTR 変位の差", res["hertz"]["fistr_u"], "力", 2 * Q.sum(), "最大圧力", (fx / w).max()); res["hertz"]["fistr"] = [float(2 * Q.sum()), float((fx / w).max())]
        px = []
        for d in np.arange(1, 11) * .01:
            r = run_hertz(h, n, m, d); px.append([d, r[5], r[4].max()])
        npz["hload"] = np.array(px); res["hertz"]["fload"] = [float(2 * np.linalg.norm(cres(D + "047_contact_hertz", k)[0]["CONTACT_NFORCE"], axis=1)[slave].sum()) for k in range(1, 11)]

# ---- 6.7 摩擦 ----
N, E, bc, f, top, sl, ma = block(); K = fc.stiffness(N, E, EM, NU); slave = np.unique(faces(E, *sl)); ct = fc.Contact(N, slave, E[ma[0]][:, OUTW[5]], tdir=np.array([1., 0, 0])); ct.g0[abs(ct.g0) < 1e-9] = 0
fr = np.setdiff1d(free_dofs(N, bc), 3 * top); u = np.zeros(N.size); st = np.ones(len(slave), int); out, S, Q, PN = [], [], [], []
for k, (c, d) in enumerate([(1.0, 0.0)] + [(1.0, .0002)] * 30):
    up_ = u.copy(); up_[3 * top] += d; u, p, q, st, it = fc.friction(K, c * f.ravel(), fr, ct, u, up_, st, MU); out.append([k * .0002, q.sum(), p.sum(), (abs(st) == 2).sum(), it]); S.append(st.copy()); Q.append(q); PN.append(p)
out = np.array(out); print("摩擦 動かした量, 横の力, 押す力, すべる節点, 反復\n", out[::3].round(4))
ff = []
for k in range(1, 32):
    a = cres(D + "048_contact_friction", k)[0]; ff.append([a["CONTACT_FRICTION"][slave, 0].sum(), a["CONTACT_NFORCE"][slave, 1].sum(), (a["CONTACT_STATE"][slave, 0] == 2).sum()])
ff = np.array(ff); print("FrontISTR\n", ff[::3].round(4)); res["friction"] = dict(py=out.tolist(), fistr=ff.tolist(), u=gap(a["DISPLACEMENT"].ravel(), u), umax=float(abs(u).max()))
print("変位の差", res["friction"]["u"])
sw = {}
for t in ("none", "1e3", "1e4", "1e5", "1e6"):                          # 接線方向のペナルティ（FrontISTR）
    assert "Completed" in (OUT / "tpen" / t / "solver.log").read_text(errors="replace")
    sw[t] = [float(read_result(OUT / "tpen" / t / f"model.res.0.{k}")[0]["CONTACT_FRICTION"][slave, 0].sum()) for k in range(1, 32)]; npz["tp_" + t] = np.array(sw[t])
res["friction"]["tpen"] = {t: v[-1] for t, v in sw.items()}; print("接線ペナルティ", res["friction"]["tpen"])
npz.update(fx=N[slave, 0], fS=np.array(S), fQ=np.array(Q), fP=np.array(PN), fout=out, ff=ff)
(OUT / "calc.json").write_text(json.dumps(res, indent=1, default=float)); np.savez(OUT / "calc.npz", **npz)
