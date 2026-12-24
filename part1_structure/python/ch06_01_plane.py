"""第6章 2.2〜2.5：平面応力、平面ひずみ、軸対称、体積ロッキング"""
import json
from pathlib import Path
import numpy as np
import fem2d as fe, fem_axi as ax, fem_common as fc
from ch06_models import *

OUT = Path(__file__).resolve().parents[1] / "results" / "ch06"
OUT.mkdir(parents=True, exist_ok=True)


def lame(r, p=100.0, ri=50.0, ro=100.0, nu=nu):
    """内圧を受ける厚肉円筒（軸方向の伸びなし）の理論。(変位, σr, σθ)"""
    A = p * ri**2 / (ro**2 - ri**2)
    return (1 + nu) * A / E * ((1 - 2*nu) * r + ro**2 / r), A * (1 - ro**2/r**2), A * (1 + ro**2/r**2)


def hole(n, s0=100.0):
    nodes, el = hole_plate(n)
    D = fe.d_matrix(E, nu)
    K = fc.assemble(el, [fe.element_stiffness(nodes[c], D, 1.0) for c in el], len(nodes), 2)
    f = edge_traction(nodes, el, lambda p: np.isclose(p[0], 100), lambda a, b: (s0, 0))
    bc = {2*i: 0.0 for i in np.where(np.isclose(nodes[:, 0], 0))[0]}
    bc.update({2*i + 1: 0.0 for i in np.where(np.isclose(nodes[:, 1], 0))[0]})
    u, _ = fc.solve(K, f, bc)
    pos, _, sig = fe.strain_stress(nodes, el, u, D)
    return dict(nodes=nodes, elems=el, u=u, f=f, bc=bc, pos=pos, sig=sig)


def cyl_strain(nr, nt, nu=nu, bbar=False, p=100.0):
    nodes, el = cylinder(nr, nt)
    D = ax.d4(E, nu)
    K = fc.assemble(el, [ax.stiffness(nodes[c], D, False, bbar) for c in el], len(nodes), 2)
    inner = lambda q: np.isclose(np.hypot(*q), 50)
    # 圧力は辺に垂直。直線の辺なので、辺の向きを 90°回して作る
    push = lambda a, b: p * np.array([abs(b - a)[1], abs(b - a)[0]]) / np.linalg.norm(b - a)
    f = edge_traction(nodes, el, inner, push)
    bc = {2*i: 0.0 for i in np.where(np.isclose(nodes[:, 0], 0))[0]}
    bc.update({2*i + 1: 0.0 for i in np.where(np.isclose(nodes[:, 1], 0))[0]})
    u, _ = fc.solve(K, f, bc)
    pos, sig = ax.stress(nodes, el, u, D, False, bbar)
    return dict(nodes=nodes, elems=el, u=u, f=f, bc=bc, pos=pos, sig=sig)


def cyl_axi(nr, p=100.0, h=10.0):
    X, Y = np.meshgrid(np.linspace(50, 100, nr + 1), [0, h], indexing="ij")
    nodes, el = grid(X, Y)
    D = ax.d4(E, nu)
    K = fc.assemble(el, [ax.stiffness(nodes[c], D, True) for c in el], len(nodes), 2)
    f = np.zeros(2 * len(nodes))
    f[2 * np.where(nodes[:, 0] == 50)[0]] = p * 2 * np.pi * 50 * h / 2          # 1周ぶんの力
    bc = {2*i + 1: 0.0 for i in range(len(nodes))}
    u, _ = fc.solve(K, f, bc)
    pos, sig = ax.stress(nodes, el, u, D, True)
    return dict(nodes=nodes, elems=el, u=u, f=f, bc=bc, pos=pos, sig=sig)


if __name__ == "__main__":
    res = {}
    print("穴あき板：穴のふちに近い積分点と、ふちへ延ばした σx")
    res["hole"] = []
    for n in (2, 4, 8, 16, 32):
        a = hole(n)
        i = np.argmin(np.hypot(a["nodes"][:, 0], a["nodes"][:, 1] - 5))
        ext = [fe.shape(x*3**.5, y*3**.5)[0] for x, y in zip(fe.XI_NODE, fe.ETA_NODE)]
        e, k = np.argwhere(a["elems"] == i)[0]
        edge = ext[k] @ a["sig"][e][[0, 1, 3, 2]][:, 0]
        res["hole"].append(dict(n=n, elems=len(a["elems"]), gauss=float(a["sig"][..., 0].max()), edge=float(edge)))
        print(res["hole"][-1])
        if n == 16: np.savez(OUT / "hole16.npz", **{k: a[k] for k in ("nodes", "elems", "u", "pos", "sig")})
    d = 0.1
    res["Kt"] = (3 - 3.14*d + 3.667*d**2 - 1.527*d**3) / (1 - d)
    print("理論（有限幅の式）", res["Kt"])

    print("円筒：内側の変位", lame(50.0))
    for name, a in (("平面ひずみ 16×16", cyl_strain(16, 16)), ("軸対称 16", cyl_axi(16))):
        ui = a["u"][2 * np.argmin(abs(a["nodes"][:, 0] - 50) + abs(a["nodes"][:, 1]))]
        r = np.hypot(a["pos"][..., 0], a["pos"][..., 1]) if "ひずみ" in name else a["pos"][..., 0]
        s = a["sig"]
        hoop = s[..., 2] if "軸" in name else None
        if hoop is None:
            c, q = a["pos"][..., 0] / r, a["pos"][..., 1] / r
            hoop = s[..., 0]*q*q + s[..., 1]*c*c - 2*s[..., 3]*c*q
        err = abs(hoop - lame(r)[2]).max()
        res[name] = dict(u=float(ui), ratio=float(ui / lame(50.0)[0]), hoop_err=float(err), elems=len(a["elems"]))
        print(name, res[name])
        np.savez(OUT / ("cyl_axi.npz" if "軸" in name else "cyl_pe.npz"), r=r, hoop=hoop, nodes=a["nodes"], elems=a["elems"], u=a["u"])

    print("体積ロッキング：内側の変位 / 理論")
    res["lock"] = []
    for v in (0.3, 0.4, 0.49, 0.499, 0.4999, 0.49999):
        row = dict(nu=v)
        for key, bb in (("full", False), ("bbar", True)):
            a = cyl_strain(4, 6, v, bb)
            row[key] = float(a["u"][2 * np.argmin(abs(a["nodes"][:, 0] - 50) + abs(a["nodes"][:, 1]))] / lame(50.0, nu=v)[0])
        res["lock"].append(row); print(row)
    (OUT / "plane.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf8")
