"""6章：FrontISTR の結果を .vtu に書く（鏡映しと、見やすくするための拡大）"""
from ch06_models import *
from figstyle import ROOT
from fistr_io import write_vtu
OUT, D = ROOT / "results" / "ch06", "20261222_"


def mirror(N, U, E, data, axes):
    for k in axes:
        s = np.ones(3); s[k] = -1
        E = np.vstack([E, E[:, [1, 0, 3, 2, 5, 4, 7, 6]] + len(N)]); N, U = np.vstack([N, N * s]), np.vstack([U, U * s]); data = {n: np.tile(v, 2) for n, v in data.items()}
    return N, U, E, data


N, E, *_ = two_rings(); r = np.hypot(N[:, 0], N[:, 1]); c, n = N[:, 0] / r, N[:, 1] / r; S = 200                # すき間と変形を 200 倍
out = np.zeros(len(N), bool); out[np.unique(E[len(E) // 2:])] = True; X = N.copy(); X[out, :2] *= (1 + (S - 1) * GAP / r[out])[:, None]
for k in range(1, 11):
    a = cres(D + "045_contact_rings", k)[0]; s = a["NodalSTRESS"]
    M, U, F, d = mirror(X, a["DISPLACEMENT"], E, dict(hoop=s[:, 0]*n*n + s[:, 1]*c*c - 2*s[:, 3]*c*n), (0, 1)); write_vtu(OUT / f"ring_{k:02d}.vtu", M + S * U, F, 361, d); print(k, d["hoop"].min().round(1), d["hoop"].max().round(1))
N, E, *_ = hertz()
for k in range(1, 11):
    a = cres(D + "047_contact_hertz", k)[0]; s = a["NodalSTRESS"]; m = np.sqrt(((s[:, 0]-s[:, 1])**2 + (s[:, 1]-s[:, 2])**2 + (s[:, 2]-s[:, 0])**2) / 2 + 3 * (s[:, 3:]**2).sum(1))
    M, U, F, d = mirror(N, a["DISPLACEMENT"], E, dict(mises=m), (0,)); M = M + U; M[:, 2] *= 5; write_vtu(OUT / f"hertz_{k:02d}.vtu", M, F, 361, d)       # 奥行きは 5 倍に伸ばして描く
    i = m.argmax(); print(k, m.max().round(1), N[i], M.min(0), M.max(0))
N, E, *_ = block()
for k in range(1, 32, 2):
    a = cres(D + "048_contact_friction", k)[0]; s = a["NodalSTRESS"]; M = N + 300 * a["DISPLACEMENT"]; M[:, 2] *= 8
    write_vtu(OUT / f"slide_{k:02d}.vtu", M, E, 361, dict(txy=s[:, 3])); print(k, s[:, 3].min().round(1), s[:, 3].max().round(1))
