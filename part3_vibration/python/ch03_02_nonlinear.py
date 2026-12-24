"""第3章 3.10：両端を固定した薄いはりの、大変形の時刻歴応答"""
import json
import sys
from pathlib import Path
import numpy as np
from ch03_models import *
import fem_tl as tl
from ch03_03_make_frontistr import hexa, face_load

OUT = Path(__file__).resolve().parents[1] / "results" / "ch03"
L, H, W, T = 100.0, 2.0, 5.0, 5e-4


def run2d(P, dt=5e-6, n=1000, nx=100, ny=4):
    b = Beam(L, H, W, nx, ny, "both")
    amp, f = half_sine(T), b.load(50.0, P)
    m = tl.TL(b.nodes, b.elems, b.D, W, RHO)
    r = tl.newmark_nl(m, lambda t: f * amp(t), dt, n, b.free)
    lin = dy.newmark(b.M, 0 * b.M, b.K, lambda t: f[b.free] * amp(t), dt, n)
    return b, r, lin[:, b.at(50, 1)], r["u"][:, 2 * b.node(50, 1) + 1], lin


def run3d(P, dt=1e-5, n=250):
    N, E3 = hexa(100, 4, 1, L, H, W)
    m = tl.TL(N, E3, tl.d_solid(E, nu), 1.0, RHO)
    f = np.zeros(m.nd)
    for i, k, v in face_load(N, 50.0, P): f[3 * i + k] = v
    on = (N[:, 0] == 0) | (N[:, 0] == L)
    amp = half_sine(T)
    r = tl.newmark_nl(m, lambda t: f * amp(t), dt, n, np.where(~np.repeat(on, 3))[0])
    return r["t"], r["u"][:, 3 * int(np.argmin(abs(N - [50, 1, 0]).sum(1))) + 1], r


def period(t, u):
    """力がなくなったあとの、0 をよぎる時刻から周期を求める"""
    k = np.where((t[:-1] > 6e-4) & (u[:-1] * u[1:] < 0))[0]
    z = t[k] - u[k] * (t[k + 1] - t[k]) / (u[k + 1] - u[k])
    return 2 * np.diff(z).mean()


if __name__ == "__main__":
    res = dict(rows=[])
    b = Beam(L, H, W, 100, 4, "both"); res["f1"] = float(dy.modes(b.K, b.M, 2)[0][0] / 2 / np.pi); print("f1", res["f1"], euler_freq(L, H, "both")[0])
    for P in (2.5, 50., 250., 500.):
        b, r, lin, u, full = run2d(P)
        E0 = r["W"] + r["T"]; err = abs(E0 - r["P"]).max() / E0.max()
        res["rows"].append(dict(P=P, lin=float(abs(lin).max()), nl=float(abs(u).max()), f_nl=float(1 / period(r["t"], u)), f_lin=float(1 / period(r["t"], lin)),
                                energy_err=float(err), iters=float(r["it"][1:].mean())))
        print(res["rows"][-1])
        if P == 250.: np.savez(OUT / "nonlinear.npz", t=r["t"], u=u, lin=lin, W=r["W"], T=r["T"], P=r["P"], nodes=b.nodes, elems=b.elems,
                               U=r["u"][::10], Ulin=b.full(full)[::10])
    t, u3, r3 = run3d(250.0)
    np.savez(OUT / "nonlinear3d_python.npz", t=t, u=u3)
    (OUT / "nonlinear.json").write_text(json.dumps(res, indent=1))
