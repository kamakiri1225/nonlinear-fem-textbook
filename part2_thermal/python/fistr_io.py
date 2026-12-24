"""FrontISTR の入力を書き、流し、結果を読む。ParaView 用の .vtu も書く"""
import os
import subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FR = ROOT / "frontistr"
ETYPE = {(2, 4): 241, (3, 8): 361}


def write_mesh(path, nodes, elems, mats, mid=None, kind="solid", thick=1.0, ngrp={}, sgrp={}, amp={}):
    """mats は [(材料名, [(ITEM の値の列), ...])]。温度で変わる物性は [(値, 温度), ...] の形で渡す"""
    et = ETYPE[nodes.shape[1], elems.shape[1]]; mid = np.zeros(len(elems), int) if mid is None else mid
    L = ["!HEADER", " textbook", "!NODE"]
    L += [f"{i}, " + ", ".join(f"{v:.12g}" for v in list(p) + [0.0] * (3 - len(p))) for i, p in enumerate(nodes, 1)]
    for m, (name, _) in enumerate(mats):
        L.append(f"!ELEMENT, TYPE={et}, EGRP=E_{name}")
        L += [f"{e + 1}, " + ", ".join(str(n + 1) for n in elems[e]) for e in np.where(mid == m)[0]]
    for name, items in mats:
        L.append(f"!MATERIAL, NAME={name}, ITEM={len(items)}")
        for i, it in enumerate(items, 1):
            rows = it if isinstance(it, list) else [it]
            sub = len(rows[0]) - (1 if isinstance(it, list) else 0)
            L.append(f"!ITEM={i}, SUBITEM={sub}")
            L += [", ".join(f"{v:.10g}" for v in r) for r in rows]
        L += [f"!SECTION, TYPE=SOLID, EGRP=E_{name}, MATERIAL={name}" + ("" if kind == "solid" else f", SECOPT={dict(plane_stress=0, plane_strain=1)[kind]}")]
        L += [f"{thick}"] if nodes.shape[1] == 2 else []
    for g, ids in ngrp.items():
        L += [f"!NGROUP, NGRP={g}"] + [str(i + 1) for i in ids]
    for g, (e, f, *_) in sgrp.items():
        L += [f"!SGROUP, SGRP={g}"] + [f"{a + 1}, {b}" for a, b in zip(e, f)]
    for g, rows in amp.items():
        L += [f"!AMPLITUDE, NAME={g}"] + [f"{v:.10g}, {t:.10g}" for v, t in rows]
    path.write_text("\n".join(L + ["!END"]) + "\n", newline="\n")


def write_case(name, cnt, mesh="model.msh", extra=()):
    """model.cnt と hecmw_ctrl.dat を書く。extra は [(名前, IN/OUT, ファイル)]"""
    d = FR / name; d.mkdir(parents=True, exist_ok=True)
    (d / "model.cnt").write_text("!VERSION\n3\n" + cnt.strip() + "\n!END\n", newline="\n")
    s = f"!MESH, NAME=fstrMSH, TYPE=HECMW-ENTIRE\n{mesh}\n!CONTROL, NAME=fstrCNT\nmodel.cnt\n!RESULT, NAME=fstrRES, IO=OUT\nmodel.res\n"
    (d / "hecmw_ctrl.dat").write_text(s + "".join(f"!RESULT, NAME={n}, IO={io}\n{f}\n" for n, io, f in extra), newline="\n")
    return d


def run(name):
    """FrontISTR を 1 コアで流す。「Completed」と、解けたかどうかを確かめる"""
    exe = os.environ.get("FISTR", str(Path.home() / "local/frontistr/bin/fistr1")); d = FR / name
    for p in d.glob("model.res*"):
        p.unlink()
    with open(d / "solver.log", "w") as f:
        subprocess.run([exe], cwd=d, stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="1"))
    log = (d / "solver.log").read_text(errors="replace")
    if "Completed" not in log or "HEC-MW-SOLVER-W" in log:
        raise RuntimeError(f"{name} が解けていない。solver.log を見る\n" + log[-800:])


def read_res(name, step):
    """model.res.0.step を {名前: 配列} で返す。(節点の量, 要素の量)"""
    tok = (FR / name / f"model.res.0.{step}").read_text().split("*data")[1].split(); p = 0

    def take(n):
        nonlocal p
        p += n
        return tok[p - n:p]
    nn, ne = map(int, take(2)); cn, ce = map(int, take(2)); out = []
    for cnt, nc in ((nn, cn), (ne, ce)):
        dof = [int(v) for v in take(nc)]; names = take(nc)
        if not nc:
            out.append({}); continue
        blk = np.array(take(cnt * (1 + sum(dof))), float).reshape(cnt, -1); blk = blk[np.argsort(blk[:, 0]), 1:]
        k, dic = 0, {}
        for a, b in zip(names, dof):
            dic[a] = blk[:, k:k + b]; k += b
        out.append(dic)
    return out


def write_vtu(path, nodes, elems, data):
    """ParaView 用。data は {名前: 節点の量}"""
    def arr(name, a, typ="Float64"):
        a = np.asarray(a); nc = 1 if a.ndim == 1 else a.shape[1]; fmt = "%d" if typ != "Float64" else "%.7g"
        return (f'<DataArray type="{typ}" Name="{name}" NumberOfComponents="{nc}" format="ascii">\n'
                + "\n".join(" ".join(fmt % v for v in np.atleast_1d(r)) for r in a) + "\n</DataArray>\n")
    def three(a):
        return np.column_stack([a, np.zeros(len(a))]) if np.ndim(a) == 2 and a.shape[1] == 2 else a
    n, m = len(nodes), len(elems); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0"?>\n<VTKFile type="UnstructuredGrid" version="0.1" byte_order="LittleEndian">\n<UnstructuredGrid>\n'
        f'<Piece NumberOfPoints="{n}" NumberOfCells="{m}">\n<Points>\n' + arr("Points", three(nodes)) + "</Points>\n<Cells>\n"
        + arr("connectivity", elems.ravel(), "Int64") + arr("offsets", np.arange(1, m + 1) * elems.shape[1], "Int64")
        + arr("types", np.full(m, {4: 9, 8: 12}[elems.shape[1]]), "UInt8") + "</Cells>\n<PointData>\n"
        + "".join(arr(k, three(v)) for k, v in data.items()) + "</PointData>\n</Piece>\n</UnstructuredGrid>\n</VTKFile>\n", newline="\n")
