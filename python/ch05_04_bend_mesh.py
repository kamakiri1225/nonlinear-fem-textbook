"""5.4節：曲げの格子を変えて、曲率と残る曲率を理論と比べる（Python だけ。15分ほど）"""
import json
from ch05_models import *
from figstyle import ROOT
out = {}
for nx, ny in ((24, 10), (48, 20), (96, 40)):
    N, E, bc, f = beam(nx, ny, 2); mo = ep.Solid(N, E, ep.J2(**BND)); fr = free_dofs(N, bc); u = np.zeros(N.size); k = []
    on = np.isclose(N[:, 0], 15) & (N[:, 2] == 0)
    for c in np.r_[.5, np.arange(20, 29) / 20, 1.4 * (1 - 1/600), 0]:
        u, _, h = ep.newton(mo, u, c * MY * f.ravel(), fr, tol=1e-8, maxit=60)
        k.append(abs(np.polyfit(N[on, 1], u.reshape(-1, 3)[on, 0], 1)[0]) / 15 / (2 * BND["sy"] / (BND["E"] * HB)))
    out[ny] = dict(elastic=k[0] / .5, k=k[9], res=k[-1]); print(ny, out[ny], "理論", kappa(1.4), kappa(1.4) - 1.4, flush=True)
(ROOT / "results" / "ch05" / "bend_mesh.json").write_text(json.dumps(out, indent=1))
