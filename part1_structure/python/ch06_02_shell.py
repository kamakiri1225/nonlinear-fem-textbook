"""第6章 2.8〜2.11：シェル要素で、正方形の板と曲がった屋根を解く"""
import json
from pathlib import Path
import numpy as np
import fem_shell as sh, fem_common as fc
from ch06_models import *

OUT = Path(__file__).resolve().parents[1] / "results" / "ch06"


def run(nodes, el, bc, E, nu, t, q, mitc=True):
    K = fc.assemble(el, [sh.stiffness(nodes[c], E, nu, t, mitc) for c in el], len(nodes), 6)
    f = np.zeros(6 * len(nodes))
    for c in el:
        f[fc.dofs(c, 6)] += sh.surface_load(nodes[c], q)
    u, r = fc.solve(K, f, bc)
    return u, f, r


def plate(n, t, mitc=True, p=0.01, L=100.0):
    """周囲を固定した正方形の板。中央のたわみと理論 0.0012653 pL^4/D"""
    nodes, el = square_plate(n, L)
    u, *_ = run(nodes, el, clamped_bc(nodes, L), E, nu, t, (0, 0, -p), mitc)
    c = np.argmin(np.hypot(nodes[:, 0] - L/2, nodes[:, 1] - L/2))
    return nodes, el, u, -u[6*c + 2], 0.0012653 * p * L**4 / (E * t**3 / 12 / (1 - nu**2))


if __name__ == "__main__":
    res = {"plate": [], "thin": [], "roof": []}
    for n in (4, 8, 16, 32):
        *_, w, th = plate(n, 1.0)
        res["plate"].append(dict(n=n, w=w, ratio=w / th)); print(res["plate"][-1], th)
    print("厚さを変える（16×16）")
    for t in (10., 5., 2., 1., .1, .01):
        r = dict(L_t=100 / t)
        for k, m in (("mitc", True), ("full", False)):
            *_, w, th = plate(16, t, m); r[k] = w / th
        res["thin"].append(r); print(r)
    print("屋根：へり中央の下向き変位（基準 0.3024）")
    c = ROOF
    for n in (4, 8, 16, 32):
        nodes, el, bc, e = roof(n)
        r = dict(n=n)
        for k, m in (("mitc", True), ("full", False)):
            u, *_ = run(nodes, el, bc, c["E"], c["nu"], c["t"], (0, 0, -c["q"]), m); r[k] = -u[6*e + 2]
        res["roof"].append(r); print(r)
    (OUT / "shell.json").write_text(json.dumps(res, indent=1), encoding="utf8")
