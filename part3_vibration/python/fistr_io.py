"""FrontISTR の入出力（.msh / .res）を読んで、ParaView 用の .vtu に書き出す"""
import numpy as np


def read_mesh(path):
    nodes, elems, etype, mode = [], [], None, None
    for line in open(path):
        s = line.strip()
        if s.startswith("!"):
            mode = s.split(",")[0].upper()
            if mode == "!ELEMENT":
                etype = int(s.upper().split("TYPE=")[1].split(",")[0])
            continue
        if mode == "!NODE":
            nodes.append([float(v) for v in s.split(",")[1:4]])
        elif mode == "!ELEMENT":
            elems.append([int(v) - 1 for v in s.split(",")[1:]])
    return np.array(nodes), np.array(elems), etype


def read_result(path):
    """結果ファイルを {名前: 配列} にして返す。(節点の量, 要素の量)"""
    tok = open(path).read().split("*data")[1].split()
    p = 0

    def take(n):
        nonlocal p
        p += n
        return tok[p - n:p]

    n_node, n_elem = map(int, take(2))
    nc_node, nc_elem = map(int, take(2))
    out = []
    for count, nc in ((n_node, nc_node), (n_elem, nc_elem)):
        dofs = [int(v) for v in take(nc)]
        names = take(nc)
        block = np.array(take(count * (1 + sum(dofs))), float).reshape(count, -1)[:, 1:]
        data, k = {}, 0
        for name, d in zip(names, dofs):
            data[name] = block[:, k:k + d]
            k += d
        out.append(data)
    return out


VTK_TYPE = {241: 9, 242: 23, 361: 12, 741: 9}


def write_vtu(path, nodes, elems, etype, point_data):
    def arr(name, a, typ="Float64"):
        a = np.asarray(a)
        nc = 1 if a.ndim == 1 else a.shape[1]
        fmt = "%d" if typ != "Float64" else "%.9g"
        body = "\n".join(" ".join(fmt % v for v in np.atleast_1d(r)) for r in a)
        return (f'<DataArray type="{typ}" Name="{name}" NumberOfComponents="{nc}" '
                f'format="ascii">\n{body}\n</DataArray>\n')
    n, m, k = len(nodes), len(elems), elems.shape[1]
    with open(path, "w", newline="\n") as f:
        f.write('<?xml version="1.0"?>\n<VTKFile type="UnstructuredGrid" version="0.1" '
                'byte_order="LittleEndian">\n<UnstructuredGrid>\n'
                f'<Piece NumberOfPoints="{n}" NumberOfCells="{m}">\n<Points>\n')
        f.write(arr("Points", nodes) + "</Points>\n<Cells>\n")
        f.write(arr("connectivity", elems.ravel(), "Int64"))
        f.write(arr("offsets", np.arange(1, m + 1) * k, "Int64"))
        f.write(arr("types", np.full(m, VTK_TYPE[etype]), "UInt8"))
        f.write("</Cells>\n<PointData>\n")
        for name, a in point_data.items():
            f.write(arr(name, a))
        f.write("</PointData>\n</Piece>\n</UnstructuredGrid>\n</VTKFile>\n")


# ---- 入力を書く（第1部 第6章から使う）----
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "frontistr"
OUT_DEFAULT = ["DISP, ON", "REACTION, ON", "NSTRESS, ON", "NMISES, ON", "ISTRESS, ON"]


def write_case(name, title, nodes, elems, etype, section, thick, mat, bc, load, dload=(), out=OUT_DEFAULT,
               solver="CG", solution="STATIC", steps=(), groups=None):
    """frontistr/name/ に model.msh, model.cnt, hecmw_ctrl.dat を作る。番号はここで 1 から始まる形に直す"""
    d = ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    m = ["!HEADER", " " + title, "!NODE"]
    for i, p in enumerate(nodes, 1):
        p = list(p) + [0.0] * (3 - len(p))
        m.append(f"{i}, " + ", ".join(f"{v:.15g}" for v in p))
    m.append(f"!ELEMENT, TYPE={etype}, EGRP=EALL")
    m += [f"{i}, " + ", ".join(str(n + 1) for n in c) for i, c in enumerate(elems, 1)]
    m += [f"!SECTION, TYPE={section.split(',')[0]}, EGRP=EALL, MATERIAL=MAT1"
          + "".join("," + s for s in section.split(",")[1:]), thick]
    nitem = 2 if "rho" in mat else 1
    m += [f"!MATERIAL, NAME=MAT1, ITEM={nitem}", "!ITEM=1, SUBITEM=2", f"{mat['E']}, {mat['nu']}"]
    if nitem == 2:
        m += ["!ITEM=2, SUBITEM=1", f"{mat['rho']}"]
    for g, ids in (groups or {}).items():
        m += [f"!NGROUP, NGRP={g}"] + [str(i + 1) for i in ids]
    m.append("!END")
    c = ["!VERSION", "3", f"!SOLUTION, TYPE={solution}", *steps, "!WRITE, RESULT", "!BOUNDARY"]
    c += [f"{n + 1}, {k + 1}, {k + 1}, {v}" for n, k, v in bc]
    if load:
        c += ["!CLOAD"] + [f"{n + 1}, {k + 1}, {v:.15g}" for n, k, v in load]
    if dload:
        c += ["!DLOAD", *dload]
    c += ["!OUTPUT_RES", *out]
    c += [f"!SOLVER, METHOD={solver}, PRECOND=1, ITERLOG=NO, TIMELOG=NO", "50000, 1", "1.0e-8, 1.0, 0.0", "!END"]
    (d / "model.msh").write_text("\n".join(m) + "\n", newline="\n")
    (d / "model.cnt").write_text("\n".join(c) + "\n", newline="\n")
    (d / "hecmw_ctrl.dat").write_text("!MESH, NAME=fstrMSH, TYPE=HECMW-ENTIRE\nmodel.msh\n!CONTROL, NAME=fstrCNT\n"
        "model.cnt\n!RESULT, NAME=fstrRES, IO=OUT\nmodel.res\n!RESULT, NAME=vis_out, IO=OUT\nmodel_vis\n", newline="\n")
    print(name, len(nodes), "節点", len(elems), "要素")
