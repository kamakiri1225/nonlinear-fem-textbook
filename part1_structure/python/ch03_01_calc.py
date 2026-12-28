"""3 章：応力とひずみ。太さのちがう角棒と、段のある角棒。  python3 ch03_01_calc.py"""
import numpy as np
from mesh import grid, outer_faces, pick
from static3d import static, face_load
from fistr_solid import ROOT, write_vtu
E, nu, F = 205000., .3, 2500.
for a in (5., 10.): s = F / a**2; print(f"{a:.0f} mm 角  応力 {s:.0f} MPa  ひずみ {s / E:.3e}  200 mm の伸び {s / E * 200 * 1e3:.1f} µm  太さの減り {nu * s / E * a * 1e3:.2f} µm")
def bar(name, sm, L2=50.):
    """x=0〜50 は 10 mm 角、50〜100 は sm mm 角。1/4 だけを解く（y=0, z=0 が対称面）"""
    y = np.unique(np.r_[np.linspace(0, 2.5, 7), np.linspace(2.5, 5, 7)]); g = np.r_[0, np.cumsum(1.25 ** np.arange(14))]; g = g / g[-1] * 50
    x = np.unique(np.r_[50 - g, 50 + g].round(9)); X, C = grid(x, y, y, keep=lambda c: (c[:, 0] < 50) | ((c[:, 1] < sm / 2) & (c[:, 2] < sm / 2)))
    fix = {(i, k): 0. for k in range(3) for i in np.where(np.isclose(X[:, k], 0))[0]}; end = pick(X, outer_faces(C), lambda c: np.isclose(c[:, 0], 100))[2]
    u, r, s, m = static(name, X, C, E, nu, fix, face_load(X, end, 0, F / sm**2)); p = lambda *q: int(np.argmin(np.linalg.norm(X - q, axis=1)))
    print(name, f"伸び {u[p(100, 0, 0), 0] * 1e3:.2f} µm  手計算 {(F / 100 * 50 + F / sm**2 * 50) / E * 1e3:.2f}  反力 {4 * r[np.isclose(X[:, 0], 0), 0].sum():.1f}  太い所 {s[p(10, 0, 0), 0]:.2f}  細い所 {s[p(90, 0, 0), 0]:.2f}  段の角 {s[p(50, 2.5, 0), 0]:.1f}")
    for d in (1, 2.5, 5, 10): i = [p(50 + d, 0, 0), p(50 + d, 2.5, 0)]; print("   段から", d, "mm 中心と表面の応力", s[i, 0].round(1), "x", X[i, 0].round(2))
    V = [(X * sg, u * sg, s[:, 0]) for sg in ([1, 1, 1], [1, -1, 1], [1, 1, -1], [1, -1, -1])]
    write_vtu(ROOT / f"results/ch03/{name}.vtu", np.vstack([v[0] for v in V]), np.vstack([(C if k in (0, 3) else C[:, [0, 3, 2, 1, 4, 7, 6, 5]]) + k * len(X) for k in range(4)]), dict(u=np.vstack([v[1] for v in V]), sx=np.hstack([v[2] for v in V])))
bar("031_step_bar", 5.)
for d in (0, 30, 45, 60): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); print(f"面の傾き {d}°  引張 {100 * c * c:.0f}  せん断 {100 * s * c:.0f} MPa")
