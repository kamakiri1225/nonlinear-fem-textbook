"""第5章 5.11節：片持ちはりを解いて、材料力学の式と比べる"""
import json
from pathlib import Path
import numpy as np
import fem2d as fe

OUT = Path(__file__).resolve().parents[1] / "results" / "ch05"
E, nu, t = 205000.0, 0.3, 1.0
L, H, P = 100.0, 10.0, 10.0
I = t * H**3 / 12
G = E / (2 * (1 + nu))
w_bend = P * L**3 / (3 * E * I)                 # 曲げだけ
w_theory = w_bend + 1.2 * P * L / (G * t * H)   # せん断のたわみも足す


def run(nx, ny, n=2):
    nodes, elems = fe.rect_mesh(L, H, nx, ny)
    D = fe.d_matrix(E, nu)
    K = fe.assemble(nodes, elems, D, t, n)
    f = fe.edge_load(nodes, L, H, ny, -P)
    left = np.where(np.isclose(nodes[:, 0], 0))[0]
    fixed = {2 * i + c: 0.0 for i in left for c in range(2)}
    u, r = fe.solve(K, f, fixed)
    pos, eps, sig = fe.strain_stress(nodes, elems, u, D, n)
    res = fe.internal_force(nodes, elems, sig, t, n) - f
    free = np.setdiff1d(np.arange(len(f)), list(fixed))
    tip = u[1::2][np.isclose(nodes[:, 0], L)].mean()
    return dict(nodes=nodes, elems=elems, u=u, r=r, pos=pos, eps=eps, sig=sig,
                tip=tip, residual=np.abs(res[free]).max())


if __name__ == "__main__":
    print(f"理論：曲げ {w_bend:.5f} mm、せん断込み {w_theory:.5f} mm、根元の応力 {P*L*H/2/I:.2f} MPa")
    table = []
    for nx, ny in [(10, 1), (20, 2), (40, 4), (80, 8), (160, 16)]:
        a = run(nx, ny)
        b = run(nx, ny, n=1)
        # 中央付近の断面で σx を理論 M y / I と比べる
        p, s = a["pos"].reshape(-1, 2), a["sig"].reshape(-1, 3)
        th = P * (L - p[:, 0]) * (p[:, 1] - H / 2) / I
        mid = (p[:, 0] > 30) & (p[:, 0] < 70)
        err = np.abs(s[mid, 0] - th[mid]).max() / np.abs(th[mid]).max()
        table.append(dict(nx=nx, ny=ny, full=-a["tip"], reduced=-b["tip"], sig_err=err))
        print(f"{nx:4d}x{ny:<3d} 2x2点 {-a['tip']:.5f} mm ({-a['tip']/w_theory*100:6.2f} %)  "
              f"1点 {-b['tip']:.5f} mm ({-b['tip']/w_theory*100:6.2f} %)  "
              f"応力のずれ {err*100:5.1f} %  残差 {a['residual']:.1e} N  反力y {a['r'][1::2].sum():.4f}")
    (OUT / "cantilever_convergence.json").write_text(
        json.dumps(dict(w_bend=w_bend, w_theory=w_theory, rows=table), indent=1))
    for nx, ny in [(40, 4), (160, 16)]:
        a = run(nx, ny)
        np.savez(OUT / f"cantilever_{nx}x{ny}.npz", **{k: v for k, v in a.items()})
