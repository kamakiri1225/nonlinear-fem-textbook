"""4章：Python と FrontISTR を比べ、ParaView 用の .vtu を書く"""
import json
import numpy as np
from ch04_models import *
from fistr_io import ROOT, read_mesh, read_result, write_vtu
OUT = ROOT.parent / "results" / "ch04"; res = {}


def fistr(name, k):
    log = (ROOT / name / "solver.log").read_text(errors="replace"); assert "Completed" in log and "Fail" not in log, name
    n, e = read_result(ROOT / name / f"model.res.0.{k}")
    return n["DISPLACEMENT"], np.stack([e[f"GaussSTRESS{q}"] for q in range(1, 9)], 1), np.stack([e[f"PLASTIC_GaussSTRAIN{q}"][:, 0] for q in range(1, 9)], 1), n


def newton_counts(name):
    return [int(l.split("|")[1].split()[2]) for l in (ROOT / name / "FSTR.sta").read_text().split("\n") if l.count("|") >= 2 and " S " in l.split("|")[1]]


def diff(tag, s, F):
    u, sg, p, _ = F
    r = min(((abs(np.sort(s["sig"], 1) - np.sort(sg, 1)).max()), abs(s["sig"] - sg).max()))
    res[tag] = dict(u=float(abs(s["u"] - u).max()), u_max=float(abs(u).max()), sig=float(r), p=float(abs(np.sort(s["p"], 1) - np.sort(p, 1)).max()), p_max=float(p.max()))
    print(tag, res[tag])


N, E, bc, f = cylinder()
for name, bb in (("20261222_031_ep_cylinder_bbar", True), ("20261222_032_ep_cylinder_full", False)):
    r = march(ep.Solid(N, E, ep.J2(**CYL), bb), N, bc, f, np.arange(1, 38) * 5.0); diff(name[9:], r[-1], fistr(name, 37))
    res[name[9:]]["it"] = [len(s["hist"]) for s in r]; res[name[9:]]["it_fistr"] = newton_counts(name)
N, E, bc, f = plate(); L = np.r_[np.arange(1, 16) * 10.0, 149.75, 149.75 - np.arange(1, 16) * 149.75 / 15]
r = march(ep.Solid(N, E, ep.J2(**PLT)), N, bc, f, L); nm = "20261222_033_ep_plate_unload"
for k, t in ((15, "load"), (31, "unload")): diff("plate_" + t, r[k - 1], fistr(nm, k))
res["plate_it"] = dict(py=[len(s["hist"]) for s in r], fistr=newton_counts(nm)); print(res["plate_it"])
for k, t in ((15, "load"), (31, "unload")):
    a, b = fistr(nm, k), fistr("20261222_034_ep_plate_large_strain", k)
    i, j = int(np.argmin(abs(N - [LN, 0, 0]).sum(1))), int(np.argmin(abs(N - [0, R, 0]).sum(1)))
    res["large_" + t] = dict(u=[float(a[0][i, 0]), float(b[0][i, 0])], sx=[float(a[3]["NodalSTRESS"][j, 0]), float(b[3]["NodalSTRESS"][j, 0])], p=[float(a[2].max()), float(b[2].max())]); print(t, res["large_" + t])
mod = ep.Solid(N, E, ep.J2(**PLT))


def mirror(N, E, data):
    """1/8 モデルを鏡映しにして、板の全体を作る（図のため。計算したのは 1/8）"""
    for k in range(3):
        S = N.copy(); S[:, k] *= -1
        E = np.vstack([E, E[:, [1, 0, 3, 2, 5, 4, 7, 6]] + len(N)]); N = np.vstack([N, S]); data = {n: np.tile(v, 2) for n, v in data.items()}
    return N, E, data


for k in range(1, 32):
    u, sg, p, n = fistr(nm, k); st = n["NodalSTRESS"]
    Nf, Ef, dat = mirror(N, E, dict(mises=ep.mises(st), sxx=st[:, 0], peeq=100 * np.maximum(ep.nodal(mod, E, p, len(N)), 0)))
    write_vtu(OUT / f"plate_{k:02d}.vtu", Nf, Ef, 361, dat)
np.savez(OUT / "plate_fistr.npz", load=L, ux=[fistr(nm, k)[0][i, 0] for k in range(1, 32)], sx=[fistr(nm, k)[3]["NodalSTRESS"][j, 0] for k in range(1, 32)])
(OUT / "compare.json").write_text(json.dumps(res, indent=1))
