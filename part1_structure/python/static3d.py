"""FrontISTR の静解析を 1 行で流す。立体（6面体）と、二次元（四角形、平面応力・平面ひずみ）"""
import numpy as np
from fistr_solid import write_mesh, write_case, run, read_res, FR
KW = "!WRITE, RESULT\n!OUTPUT_RES\nDISP, ON\nREACTION, ON\nNSTRESS, ON\nNMISES, ON\n!SOLVER, METHOD=CG, PRECOND=1, ITERLOG=NO, TIMELOG=NO\n50000, 1\n1.0e-8, 1.0, 0.0\n"


def static(name, nodes, elems, E, nu, fix, load, kind="solid", thick=1.0):
    """fix: {(節点, 向き 0/1/2): 決めた変位}、load: {(節点, 向き): 力}。返すのは 変位, 反力, 応力, ミーゼス応力"""
    d = FR / name; d.mkdir(parents=True, exist_ok=True)
    write_mesh(d / "model.msh", nodes, elems, [("M1", [(E, nu)])], kind=kind, thick=thick)
    c = "!SOLUTION, TYPE=STATIC\n!BOUNDARY\n" + "".join(f"{i + 1}, {k + 1}, {k + 1}, {v:.12g}\n" for (i, k), v in fix.items())
    if load:
        c += "!CLOAD\n" + "".join(f"{i + 1}, {k + 1}, {v:.12g}\n" for (i, k), v in load.items())
    write_case(name, c + KW); run(name); a = read_res(name, 1)[0]
    return a["DISPLACEMENT"], a["REACTION_FORCE"], a["NodalSTRESS"], a["NodalMISES"].ravel()


def face_load(nodes, faces, k, p):
    """面に一様な圧力 p を、向き k の節点の力に直す（長方形に近い面で使う）"""
    f = {}
    for q in faces:
        a, b, c, d = nodes[q]; A = np.linalg.norm(np.cross(c - a, d - b)) / 2
        for i in q:
            f[i, k] = f.get((i, k), 0.0) + p * A / 4
    return f
