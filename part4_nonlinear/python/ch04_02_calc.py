"""7章：Python の計算と、理論・FrontISTR との比較（8 分くらい）"""
import json
from ch04_models import *
from figstyle import ROOT
OUT = ROOT / "results" / "ch04"; OUT.mkdir(parents=True, exist_ok=True); D = "20261222_"; res, npz = {}, {}
gap = lambda a, b: float(np.abs(np.asarray(a) - np.asarray(b)).max())
its = lambda name: [len(b.split(" iter:")) - 1 for b in (FR / name / "solver.log").read_text(errors="replace").split("sub_step=")[1:]]

# ---- 7.2, 7.3 1 要素：1軸と等2軸 ----
N, E = CUBE; x1, y1 = (np.where(N[:, k] == 1)[0] for k in (0, 1)); lam = 1 + np.arange(1, 41) * .05
for tag, name, mat, mode in (("uni_neo", "049_rubber_uniaxial_neo", NEO, "uni"), ("uni_mr", "050_rubber_uniaxial_mooney", MR, "uni"), ("bi_mr", "051_rubber_biaxial_mooney", MR, "bi")):
    mv = [(i, 0, 2.0) for i in x1] + ([(i, 1, 2.0) for i in y1] if mode == "bi" else [])
    o = march(Hyper(N, E, *mat), N, sym(N), mv, 40); py = np.array([f[x1, 0].sum() for _, f, _, _ in o]); fi = np.array([fres(D + name, k)[0]["REACTION_FORCE"][x1, 0].sum() for k in range(1, 41)])
    th = nominal(lam, mat[0], mat[1], mode); npz.update({tag: py, "f_" + tag: fi}); a, s, _ = fres(D + name, 40); F = np.eye(3) + np.diag(a["DISPLACEMENT"][6])
    res[tag] = dict(py_fistr=gap(py, fi), py_theory=gap(py, th), end=[py[-1], th[-1]], at2=[py[19], th[19]], cauchy=float(o[-1][2][0, 0, 0, 0]), pk2=float(py[-1] / 3), fistr_stress=float(s[0, 0, 0]), nodal=float(a["NodalSTRESS"][0, 0]), mises=float(a["NodalMISES"][0, 0])); print(tag, res[tag])

# ---- 7.5 穴あきゴム板 ----
N, E, bc, end = plate(); name = D + "052_rubber_plate_hole"; o = march(Hyper(N, E, *MR), N, bc, [(i, 0, 50.0) for i in end], 50); ids = np.arange(2, 101, 2)
u = np.array([a for a, *_ in o]); fr = [fres(name, k)[0] for k in ids]
P = np.array([4 * f[end, 0].sum() for _, f, _, _ in o]); Pf = np.array([4 * a["REACTION_FORCE"][end, 0].sum() for a in fr])
top = np.where((N[:, 0] == 0) & np.isclose(N[:, 1], R) & (N[:, 2] == 0))[0][0]; side = np.where((N[:, 1] == 0) & np.isclose(N[:, 0], R) & (N[:, 2] == 0))[0][0]
s = np.array([c[..., 0, 0].max() for *_, c, _ in o]); s0 = P / 200                       # 穴のふちの真応力、端の公称応力（幅 50 × 厚さ 2、半分ずつの 4 倍なので /200 は下で直す）
s0 = P / (2 * WD * 2 * TH); J1 = Hyper(N, E, *MR); small = march(J1, N, bc, [(i, 0, .05) for i in end], 1)[0]; k0 = 4 * small[1][end, 0].sum() / .05
lt = lambda U: np.linalg.norm(np.diff(N[near] + U[near], axis=0)) / np.linalg.norm(np.diff(N[near], axis=0))
c = np.where((N[:, 2] == 0) & np.isclose(np.hypot(N[:, 0], N[:, 1]), R))[0]; near = c[np.argsort(N[c, 0])][:2]; ring = c[np.argsort(N[c, 0])]
i50 = 49; res["plate"] = dict(u=max(gap(x, a["DISPLACEMENT"]) for x, a in zip(u, fr)), P=gap(P, Pf), Pend=[P[-1], Pf[-1]], k0=k0, hole=[float(R + u[-1][side, 0]), float(R + u[-1][top, 1])], edge=[lt(x) for x in u[[4, 24, 49]]], smax=[s[-1], s0[-1]], conc0=float(small[2][..., 0, 0].max() / (4 * small[1][end, 0].sum() / (4 * WD * TH))), conc=(s / s0)[[4, 24, 49]].tolist(), iters=[its(name)[k] for k in (0, 49, 99)], py_iters=[len(h) for *_, h in o][::10], hist=o[-1][3], thick=float(TH + u[-1][:, 2].min())); print("穴あき板", res["plate"])
npz.update(pd=np.arange(1, 51) * 1.0, P=P, Pf=Pf, ps=s, ring=np.array([N[ring] + a[ring] for a in u[[0, 9, 24, 49]]]), rate=np.array([lt(x) for x in u]))

# ---- 7.4, 7.6 接着したゴムブロック ----
N, E, bc, top = pad(); mv = [(i, 2, -1.0) for i in top]
for tag, nm, fb in (("fbar", "053_rubber_pad_fbar", True), ("full", "054_rubber_pad_full", False)):
    o = march(Hyper(N, E, *NEO, fbar=fb), N, bc, mv, 10); u = [a for a, *_ in o]; fr = [fres(D + nm, k)[0] for k in range(1, 11)]
    P = np.array([-4 * f[top, 2].sum() for _, f, _, _ in o]); Pf = np.array([-4 * a["REACTION_FORCE"][top, 2].sum() for a in fr]); npz.update({"q_" + tag: P, "qf_" + tag: Pf})
    res["pad_" + tag] = dict(u=max(gap(x, a["DISPLACEMENT"]) for x, a in zip(u, fr)), P=gap(P, Pf), Pend=[P[-1], Pf[-1]], bulge=float(u[-1][:, 0].max()), iters=its(D + nm)); print("ブロック", tag, res["pad_" + tag])


def stiff(T=20.0, n=10, nz=6, K=KV, fb=True):
    """はじめの硬さ [N/mm]：0.1 % だけ縮める"""
    N, E, bc, top = pad(T, n, nz); e = 5e-4 * T
    f = march(Hyper(N, E, .5, 0.0, K, fbar=fb), N, bc, [(i, 2, -e) for i in top], 1)[0][1]; return -4 * f[top, 2].sum() / (2 * e)


res["mesh"] = [[n, nz, stiff(n=n, nz=nz, fb=True), stiff(n=n, nz=nz, fb=False)] for n, nz in ((5, 3), (10, 6), (15, 9))]; print("格子", res["mesh"])
nu = lambda K: (3*K - 2) / (2 * (3*K + 1)); res["bulk"] = [[K, nu(K), stiff(K=K, fb=True), stiff(K=K, fb=False)] for K in (10., 100., 1000., 10000.)]; print("体積弾性率", res["bulk"])
res["shape"] = [[T, 50 / (4 * T), stiff(T, 10, nz), 3 * (1 + 2 * (50 / (4 * T))**2) * 2500 / T] for T, nz in ((5., 6), (10., 6), (20., 6), (40., 10))]; print("形状率", res["shape"])
(OUT / "calc.json").write_text(json.dumps(res, indent=1, default=float)); np.savez(OUT / "calc.npz", **npz)
