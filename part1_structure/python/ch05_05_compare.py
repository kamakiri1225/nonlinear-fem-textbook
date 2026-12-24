"""第5章 5.12節：Python と FrontISTR の答え合わせ。ParaView 用の .vtu も作る"""
import json
from pathlib import Path
import numpy as np
import fem2d as fe
import fistr_io as fio
from ch05_03_cantilever import run, w_theory, E, nu

R = Path(__file__).resolve().parents[1]
OUT = R / "results" / "ch05"
D = fe.d_matrix(E, nu)
summary = {}


def nodal_average(elems, sig, n_node):
    """積分点の応力を節点へ外挿し、隣の要素どうしで平均する"""
    # 積分点を小さな四角形の角とみなし、√3 倍の位置（節点）まで延ばす
    s3 = np.sqrt(3)
    ext = np.array([fe.shape(x * s3, y * s3)[0] for x, y in zip(fe.XI_NODE, fe.ETA_NODE)])
    order = [0, 1, 3, 2]                       # 積分点の並び → 反時計回り
    acc, cnt = np.zeros((n_node, 3)), np.zeros(n_node)
    for conn, s in zip(elems, sig):
        acc[conn] += ext @ s[order]
        cnt[conn] += 1
    return acc / cnt[:, None]


for case in sorted((R / "frontistr").glob("20261222_00[1-5]*")):
    nodes, elems, etype = fio.read_mesh(case / "model.msh")
    nd, el = fio.read_result(case / "model.res.0.1")
    disp = nd["DISPLACEMENT"]
    d3 = np.column_stack([disp, np.zeros(len(disp))]) if disp.shape[1] == 2 else disp
    fio.write_vtu(OUT / f"{case.name}.vtu", nodes, elems, etype,
                  {"u": d3, "sx": nd["NodalSTRESS"][:, 0], "mises": nd["NodalMISES"][:, 0]})
    tip = -disp[np.isclose(nodes[:, 0], nodes[:, 0].max()), 1].mean()
    line = {"tip": tip, "sx_node_max": float(nd["NodalSTRESS"][:, 0].max())}
    if "cantilever" in case.name:
        line["ratio"] = tip / w_theory
    if etype == 241:
        if "one_element" in case.name:
            f = np.zeros(8); f[2] = f[4] = 1025.0
            u, _ = fe.solve(fe.assemble(nodes[:, :2], elems, D, 1.0), f, {0: 0, 1: 0, 6: 0, 3: 0})
            sig = fe.strain_stress(nodes[:, :2], elems, u, D)[2]
        else:
            nx, ny = map(int, case.name.rsplit("_", 1)[1].split("x"))
            a = run(nx, ny)
            u, sig = a["u"], a["sig"]
            nod = nodal_average(elems, sig, len(nodes))
            line["node_stress_diff"] = float(np.abs(nod - nd["NodalSTRESS"]).max())
            fio.write_vtu(OUT / f"python_cantilever_{nx}x{ny}.vtu", nodes, elems, etype,
                          {"u": np.column_stack([u.reshape(-1, 2), np.zeros(len(nodes))]),
                           "sx": nod[:, 0]})
        gs = np.stack([el[f"GaussSTRESS{i}"] for i in range(1, 5)], axis=1)
        line["disp_diff"] = float(np.abs(u.reshape(-1, 2) - disp).max())
        line["gauss_stress_diff"] = float(np.abs(sig - gs).max())
        line["gauss_stress_max"] = float(np.abs(gs).max())
    summary[case.name] = line
    print(case.name, {k: f"{v:.6g}" for k, v in line.items()})
(OUT / "compare.json").write_text(json.dumps(summary, indent=1))
