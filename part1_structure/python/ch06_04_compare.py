"""2章：Python と FrontISTR の答え合わせ。ParaView 用の .vtu も作る"""
import json
import numpy as np
import fistr_io as fio, fem_shell as sh
from ch06_models import *
from ch06_01_plane import OUT, hole, cyl_strain, cyl_axi, lame
from ch06_02_shell import run

res = {}


def load(name):
    d = fio.ROOT / name
    nodes, el, et = fio.read_mesh(d / "model.msh")
    nd, ed = fio.read_result(d / "model.res.0.1")
    return nodes, el, et, nd, ed


def vtu(name, nodes, el, et, u, **q):
    u = np.column_stack([u, np.zeros((len(u), 3 - u.shape[1]))])
    fio.write_vtu(OUT / f"{name}.vtu", nodes, el, et, {"u": u, **q})


for name, a in (("20261222_006_hole_plate", hole(16)), ("20261222_007_cylinder_plane_strain", cyl_strain(16, 16)),
                ("20261222_008_cylinder_axisymmetric", cyl_axi(16))):
    nodes, el, et, nd, ed = load(name)
    gs = np.stack([ed[f"GaussSTRESS{i}"] for i in range(1, 5)], 1)
    k = [0, 1, 2] if a["sig"].shape[-1] == 3 else [0, 1, 3]      # Python の並びを (x, y, せん断) にそろえる
    r = dict(u=abs(a["u"].reshape(-1, 2) - nd["DISPLACEMENT"]).max(), s=abs(a["sig"][..., k] - gs[..., :3]).max(),
             smax=abs(gs).max(), node_max=nd["NodalSTRESS"][:, 0].max(), ncomp=gs.shape)
    res[name] = {q: (float(v) if q != "ncomp" else list(v)) for q, v in r.items()}
    vtu(name, nodes, el, et, nd["DISPLACEMENT"], sx=nd["NodalSTRESS"][:, 0], mises=nd["NodalMISES"][:, 0])

c = ROOF
for name, (nodes, el, bc), (e, v, t, q) in (
        ("20261222_009_plate_shell", (*square_plate(16), clamped_bc(square_plate(16)[0])), (E, nu, 1.0, (0, 0, -.01))),
        ("20261222_011_roof_shell", roof(16)[:3], (c["E"], c["nu"], c["t"], (0, 0, -c["q"])))):
    u, *_ = run(nodes, el, bc, e, v, t, q)
    n2, _, et, nd, _ = load(name)
    U = np.column_stack([nd["DISPLACEMENT"], nd["ROTATION"]])
    r = dict(u=abs(u.reshape(-1, 6)[:, :3] - U[:, :3]).max(), umax=abs(U[:, :3]).max(), rot=abs(u.reshape(-1, 6)[:, 3:] - U[:, 3:]).max())
    for z, key in ((1, "NodalSTRESS_L1+"), (-1, "NodalSTRESS_L1-")):
        r["s" + key[-1]] = abs(sh.nodal_stress(nodes, el, u, e, v, t, z) - nd[key]).max()
        r["smax" + key[-1]] = abs(nd[key]).max()
    r["mises_top"], r["mises_plain"] = nd["NodalMISES_L1+"].max(), nd["NodalMISES"].max()
    res[name] = {k: float(x) for k, x in r.items()}
    vtu(name, nodes, el, et, nd["DISPLACEMENT"], sx=nd["NodalSTRESS_L1+"][:, 0], mises=nd["NodalMISES_L1+"][:, 0],
        mises_plain=nd["NodalMISES"][:, 0], uz=nd["DISPLACEMENT"][:, 2])

name = "20261222_010_plate_solid"
nodes, el, et, nd, _ = load(name)
i = np.argmin(abs(nodes - [50, 50, 0]).sum(1)); u = nd["DISPLACEMENT"]
s = load("20261222_009_plate_shell"); j = np.argmin(abs(s[0] - [50, 50, 0]).sum(1))
sm = lambda x, n, p: float(x[np.argmin(abs(n - p).sum(1))])
res[name] = dict(w_solid=float(-u[i, 2]), w_shell=float(-s[3]["DISPLACEMENT"][j, 2]), theory=0.0674004,
                 dof_solid=3 * len(nodes), dof_shell=6 * len(s[0]),
                 sx_top_solid=sm(nd["NodalSTRESS"][:, 0], nodes, [50, 50, .5]),
                 sx_top_shell=sm(s[3]["NodalSTRESS_L1+"][:, 0], s[0], [50, 50, 0]),
                 sx_plain_shell=sm(s[3]["NodalSTRESS"][:, 0], s[0], [50, 50, 0]))
vtu(name, nodes, el, et, u, sx=nd["NodalSTRESS"][:, 0], uz=u[:, 2])
for k, r in res.items():
    print(k, {a: (f"{b:.6g}" if isinstance(b, float) else b) for a, b in r.items()})
(OUT / "compare.json").write_text(json.dumps(res, indent=1))
