"""第1章 4.8〜4.10：厚肉円筒（理論解と比べる）と、穴あき板"""
import json
import numpy as np
from ch01_models import *
from figstyle import ROOT
OUT = ROOT / "results" / "ch01"; OUT.mkdir(exist_ok=True); res = {}

# ---- 厚肉円筒 ----
N, E, bc, f = cylinder(); mat = ep.J2(**CYL); P = np.array([50, 80, 100, 120, 140, 160, 175, 185, 190.])
print("塑性の始まり", p_of_c(A), "限界圧力", P_LIM, "節点", len(N)); outer = np.where(np.isclose(np.hypot(N[:, 0], N[:, 1]), Bo))[0]
rad = lambda u: np.hypot(*(N + u)[outer, :2].T).mean() - Bo
for name, bb in (("bbar", True), ("full", False)):
    for cons in (True, False) if bb else (True,):
        r = march(ep.Solid(N, E, mat, bb), N, bc, f, P, consistent=cons, tol=1e-9, maxit=400)
        k = name + ("" if cons else "_continuum")
        res[k] = dict(p=P.tolist(), u=[rad(s["u"]) for s in r], it=[len(s["hist"]) for s in r], hist=[s["hist"] for s in r])
        print(k, "反復", res[k]["it"]); 
        if k == "bbar": keep = r
res["u_theory"] = [float(u_out(p)) for p in P]
print("外側の変位  理論", np.round(res["u_theory"], 5), "\n  B-bar", np.round(res["bbar"]["u"], 5), "\n  ふつう", np.round(res["full"]["u"], 5))
gp = np.array([Nq for Nq, _ in shape_dn(3)]); X = np.einsum("qa,eai->eqi", gp, N[E]); rr = np.hypot(X[..., 0], X[..., 1])
c, s = X[..., 0] / rr, X[..., 1] / rr
st = {}
for p in (100, 160, 185):
    g = keep[list(P).index(p)]["sig"]
    st[f"r{p}"], st[f"t{p}"] = g[..., 0]*c*c + g[..., 1]*s*s + 2*g[..., 3]*c*s, g[..., 0]*s*s + g[..., 1]*c*c - 2*g[..., 3]*c*s
    a, b = cyl_stress(rr, p); print(p, "MPa 塑性の境目", c_of_p(p), "応力の差の最大", abs(st[f"r{p}"] - a).max(), abs(st[f"t{p}"] - b).max())
    res[f"stress_err_{p}"] = [float(abs(st[f"r{p}"] - a).max()), float(abs(st[f"t{p}"] - b).max())]
# 限界圧力の上：B-bar は解けず、ふつうの積分は解けてしまう
for name, bb in (("bbar", True), ("full", False)):
    last = 0
    try:
        mo, u, fr = ep.Solid(N, E, mat, bb), np.zeros(N.size), free_dofs(N, bc)
        for p in list(P[:-1]) + list(np.arange(186, 231, 1.0)):
            u, _, _ = ep.newton(mo, u, p * f.ravel(), fr, tol=1e-8, maxit=40); last = p
    except RuntimeError as e: print(name, "止まる", e)
    res["last_" + name] = float(last); print(name, "解けた最大の内圧", last, "理論の限界", P_LIM)
res["P_LIM"] = P_LIM
np.savez(OUT / "cylinder.npz", r=rr, **st)

# ---- 穴あき板：150 MPa まで引いて、力を抜く ----
N, E, bc, f = plate(); mo = ep.Solid(N, E, ep.J2(**PLT)); LOAD = np.r_[np.arange(1, 16) * 10.0, np.arange(14, -1, -1) * 10.0]
r = march(mo, N, bc, f, LOAD); print("板", len(N), "節点", len(E), "要素 反復", [len(s["hist"]) for s in r])
edge, top = int(np.argmin(abs(N - [LN, 0, 0]).sum(1))), int(np.argmin(abs(N - [0, R, 0]).sum(1)))
sn = np.array([ep.nodal(mo, E, s["sig"], len(N)) for s in r]); pn = np.array([ep.nodal(mo, E, s["p"], len(N)) for s in r]); un = np.array([s["u"] for s in r])
np.savez(OUT / "plate.npz", load=LOAD, u=un, sig=sn, p=pn, N=N, E=E, sg=np.array([s["sig"] for s in r]), pg=np.array([s["p"] for s in r]))
el = march(ep.Solid(N, E, ep.J2(PLT["E"], .3, 1e9)), N, bc, f, [1.0])[0]; kt = float(ep.nodal(mo, E, el["sig"], len(N))[top, 0])
yld = next(float(s["c"]) for s in r if s["p"].max() > 0)
res["plate"] = dict(kt=kt, first_yield=yld, u_end=un[[14, -1], edge, 0].tolist(), sx_top=sn[[14, -1], top, 0].tolist(), p_top=pn[[14, -1], top].tolist(), pl_vol=[float((s["p"] > 0).mean()) for s in r], it=[len(s["hist"]) for s in r])
print(res["plate"])
(OUT / "solid.json").write_text(json.dumps(res, indent=1))
