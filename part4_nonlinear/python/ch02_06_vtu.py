"""5章：FrontISTR の結果を、鏡映しで全体の形にして .vtu に書く（計算したのは一部だけ）"""
from ch02_models import *
from figstyle import ROOT
from fistr_io import write_vtu
OUT = ROOT / "results" / "ch02"


def mirror(N, U, E, data, axes):
    for k in axes:
        s = np.ones(3); s[k] = -1
        E = np.vstack([E, E[:, [1, 0, 3, 2, 5, 4, 7, 6]] + len(N)]); N, U = np.vstack([N, N * s]), np.vstack([U, U * s]); data = {n: np.tile(v, 2) for n, v in data.items()}
    return N, U, E, data


N, E, *_ = beam()
for k in list(range(2, 29, 2)) + list(range(29, 35)):
    a, s, _ = fres("20261222_042_bending_springback", k)
    M, U, F, d = mirror(N, a["DISPLACEMENT"], E, dict(sxx=a["NodalSTRESS"][:, 0]), (0, 2)); write_vtu(OUT / f"bend_{k:02d}.vtu", M + 10 * U, F, 361, d)
N, E, *_ = cylinder(); r = np.hypot(N[:, 0], N[:, 1]); c, n = N[:, 0] / r, N[:, 1] / r
for k in (1, 2, 3, 4, 6, 9, 13, 17, 21, 23, 26, 31, 36, 41, 51, 71):
    a, *_ = fres("20261222_043_creep_cylinder", k); s = a["NodalSTRESS"]
    M, U, F, d = mirror(N, a["DISPLACEMENT"], E, dict(hoop=s[:, 0]*n*n + s[:, 1]*c*c - 2*s[:, 3]*c*n), (0, 1)); write_vtu(OUT / f"cyl_{k:02d}.vtu", M, F, 361, d)
