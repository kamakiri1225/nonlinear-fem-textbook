"""Run from project root with numpy, scipy and matplotlib. See tools/cover_results.md."""

import numpy as np
from pathlib import Path
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
from scipy.special import ellipk, ellipe

out = Path("web/assets/results")
out.mkdir(exist_ok=True)


def wake():
    # D2Q9 BGK. Periodic in y. Zou/He inlet, copy outlet, on-site bounce back.
    y, x = np.indices((110, 300))
    D, U, Re = 20, 0.055, 80
    solid = (x - 62) ** 2 + (y - 54) ** 2 <= (D / 2) ** 2
    tau = 0.5 + 3 * U * D / Re
    c = [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)]
    w = [4 / 9] + [1 / 9] * 4 + [1 / 36] * 4
    opp = [0, 3, 4, 1, 2, 7, 8, 5, 6]
    f = np.array([np.full(x.shape, wi) for wi, (a, b) in zip(w, c)])
    for it in range(16500):
        rho = f.sum(0)
        u = (f[1] + f[5] + f[8] - f[3] - f[6] - f[7]) / rho
        v = (f[2] + f[5] + f[6] - f[4] - f[7] - f[8]) / rho
        if it % 1000 == 0:
            print(it, rho.min(), rho.max(), u[:, -1].mean(), np.std(u[:, -1]))
        old = f[:, solid][opp]
        base = 1 - 1.5 * (u * u + v * v)
        for i, (a, b) in enumerate(c):
            cu = a * u + b * v
            f[i] += (w[i] * rho * (base + 3 * cu + 4.5 * cu * cu) - f[i]) / tau
        f[:, solid] = old
        for i, (a, b) in enumerate(c):
            f[i] = np.roll(f[i], (b, a), (0, 1))
        f[[3, 6, 7], :, -1] = f[[3, 6, 7], :, -2]
        U = 0.055 * (1 - np.cos(np.pi * min(1.0, it / 2000))) / 2
        g = f[:, :, 0]
        r = (g[0] + g[2] + g[4] + 2 * (g[3] + g[6] + g[7])) / (1 - U)
        vy = 0.002 * np.sin(it / 28) if it < 2000 else 0.0
        g[1] = g[3] + 2 * r * U / 3
        g[5] = g[7] + 0.5 * (g[4] - g[2]) + r * (U / 6 + vy / 2)
        g[8] = g[6] + 0.5 * (g[2] - g[4]) + r * (U / 6 - vy / 2)
    print("rho", rho[~solid].min(), rho[~solid].max(), rho.min(), rho.max())
    assert np.isfinite(u).all() and rho.min() > 0.9 and rho.max() < 1.1
    print("density range", rho.min(), rho.max())
    print("outlet", u[:, -1].mean() / U)
    assert abs(u[:, -1].mean() / U - 1) < 0.05
    np.savez_compressed(out / "wake.npz", u=u / U, v=v / U, solid=solid)


def impact():
    # Plane stress linear triangular elements; mass lumping, symplectic Euler
    # and a unilateral penalty at the left wall. SI units, unit depth.
    E, nu, rho, R = 2e9, 0.32, 1150.0, 0.05
    xy = [(R, 0)]
    for i in range(1, 36):
        theta = np.arange(6 * i) * 2 * np.pi / (6 * i)
        xy.extend(np.c_[R + R * i / 35 * np.cos(theta), R * i / 35 * np.sin(theta)])
    X = np.array(xy)
    tri = Delaunay(X).simplices
    ids = (2 * tri[:, :, None] + np.arange(2)).reshape(-1, 6)
    J = np.concatenate((np.ones((*tri.shape, 1)), X[tri]), axis=2)
    A = np.linalg.det(J) / 2
    assert np.all(A > 0)
    grad = np.linalg.inv(J)[:, 1:, :]
    B = np.zeros((len(A), 3, 6))
    B[:, 0, ::2] = B[:, 2, 1::2] = grad[:, 0]
    B[:, 1, 1::2] = B[:, 2, ::2] = grad[:, 1]
    C = E / (1 - nu**2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    CB = C @ B
    K = A[:, None, None] * (B.transpose(0, 2, 1) @ CB)
    I, L = np.broadcast_arrays(ids[:, :, None], ids[:, None, :])
    K = coo_matrix((K.ravel(), (I.ravel(), L.ravel()))).tocsr()
    M = np.repeat(np.bincount(tri.ravel(), weights=np.repeat(A * rho / 3, 3)), 2)
    u = np.zeros(X.size)
    v = u.copy()
    v[::2] = -10
    dt = 5e-8
    init = (M * v * v).sum() / 2
    for _ in range(1600):
        force = -K @ u
        force[::2] -= E * 5 * np.minimum(X[:, 0] + u[::2], 0)
        v += dt * force / M
        u += dt * v
    s = (CB @ u[ids][:, :, None])[:, :, 0]
    sx, sy, t = s.T
    mises = np.sqrt(sx * sx + sy * sy - sx * sy + 3 * t * t) / 1e6
    pen = np.minimum(X[:, 0] + u[::2], 0)
    ratio = ((M * v * v).sum() + u @ (K @ u) + 5 * E * (pen @ pen)) / (2 * init)
    print(
        "impact energy ratio",
        ratio,
        "penetration (mm)",
        -pen.min() * 1e3,
        "MPa",
        mises.max(),
    )
    assert abs(ratio - 1) < 0.01 and pen.min() > -5e-5
    np.savez_compressed(
        out / "impact.npz", xy=(X + u.reshape(-1, 2)) * 1000, tri=tri, mises=mises
    )


def coil():
    # Biot-Savart law for circular filament loops via complete elliptic integrals.
    z, y = np.meshgrid(np.linspace(-0.07, 0.07, 401), np.linspace(-0.042, 0.042, 241))
    r = abs(y)
    a = 0.02
    I = 2
    mu = 4 * np.pi * 1e-7
    br, bz = np.zeros_like(r), np.zeros_like(r)
    centers = np.linspace(-0.03, 0.03, 21)
    with np.errstate(invalid="ignore", divide="ignore"):
        for c in centers:
            h = z - c
            d = (a - r) ** 2 + h * h
            g = (a + r) ** 2 + h * h
            m = 4 * a * r / g
            k, e = ellipk(m), ellipe(m)
            p = mu * I / (2 * np.pi * np.sqrt(g))
            bz += p * (k + (a * a - r * r - h * h) * e / d)
            br += np.where(
                r == 0, 0, p * h / r * (-k + (a * a + r * r + h * h) * e / d)
            ) * np.sign(y)
    ref = sum(mu * I * a * a / (2 * (a * a + centers**2) ** 1.5))
    assert np.isclose(bz[120, 200], ref)
    print("center mT", ref * 1e3)
    np.savez_compressed(
        out / "coil.npz",
        z=z * 1e3,
        y=y * 1e3,
        bz=bz * 1e3,
        br=br * 1e3,
        centers=centers * 1e3,
    )


def extract():
    from xml.etree import ElementTree as ET

    for name, file, field in [
        ("bracket", "part1_structure/results/ch07/c.vtu", "mises"),
        ("sink", "part2_thermal/results/ch02/003.vtu", "T"),
        ("pipe", "part2_thermal/results/ch06/peak.vtu", "hoop"),
    ]:
        root = ET.parse(file)

        def get(key, typ=float):
            return np.fromstring(
                root.find(f'.//DataArray[@Name="{key}"]').text, sep=" ", dtype=typ
            )

        X = get("Points").reshape(-1, 3)
        cells = get("connectivity", int).reshape(-1, 8)
        f = get(field)
        assert len(f) == len(X) and cells.max() < len(X)
        print(name, field, f.min(), f.max())
        np.savez_compressed(out / (name + ".npz"), X=X, cells=cells, value=f)


if __name__ == "__main__":
    extract()
    impact()
    coil()
    wake()
