"""4 章：曲げとねじり。  python3 ch04_01_calc.py"""
import numpy as np
from beam import beam
from static3d import static, face_load
from mesh import grid, outer_faces, pick
from fistr_solid import ROOT, write_vtu
print("ものさし 25 × 1:", 25 / 12, 25**3 / 12, "比", 625)
def sec(R):
    """長方形 (幅, 高さ, 下端の高さ) を足し合わせた断面。返すのは 面積, 図心の高さ, I, 上下の Z の小さい方"""
    R = np.array(R, float); A = R[:, 0] * R[:, 1]; c = R[:, 2] + R[:, 1] / 2; g = (A * c).sum() / A.sum(); I = (R[:, 0] * R[:, 1]**3 / 12 + A * (c - g)**2).sum(); top = (R[:, 2] + R[:, 1]).max()
    return A.sum(), g, I, I / max(g - R[:, 2].min(), top - g)
print("同じ面積 400 mm2"); base = None
for n, R in (("平たい板 40×10", [(40, 10, 0)]), ("正方形 20×20", [(20, 20, 0)]), ("縦の板 10×40", [(10, 40, 0)]), ("H 形 40×40", [(40, 4, 0), (2.5, 32, 4), (40, 4, 36)])): A, g, I, Z = sec(R); base = base or I; print(f"  {n}  A {A:.0f}  I {I:.0f}  比 {I / base:.1f}  Z {Z:.0f}")
print("棚板のたわみを減らす案"); q, L, E = 15 * 9.81 / 900, 900., 9000.; d = lambda I: 5 * q * L**4 / (384 * E * I)
for n, R in (("もとの板 200×15", [(200, 15, 0)]), ("厚さ 18", [(200, 18, 0)]), ("厚さ 21", [(200, 21, 0)]), ("前と奥に 15×20 の桟", [(200, 15, 20), (30, 20, 0)]), ("前と奥に 15×40 の桟", [(200, 15, 40), (30, 40, 0)])): A, g, I, Z = sec(R); print(f"  {n}  重さ {A / 3000:.2f} 倍  中立軸 {g:.2f}  I {I:.0f}  たわみ {d(I):.2f} mm  応力 {15 * 9.81 * L / 8 / Z:.2f} MPa")
# 桟を付けた棚板を立体で解く（板の下の面を両端で支え、本の重さを上の面にかける）
def shelf(name, h, both):
    y = np.r_[np.linspace(0, 15, 3), np.linspace(15, 185, 11)[1:], np.linspace(185, 200, 3)[1:]]; z = np.r_[np.linspace(0, h, 5), np.linspace(h, h + 15, 4)[1:]]
    X, C = grid(np.linspace(0, L, 61), y, z, keep=lambda c: (c[:, 2] > h) | (c[:, 1] < 15) | (both & (c[:, 1] > 185))); o = lambda p: int(np.argmin(np.linalg.norm(X - p, axis=1)))
    top = pick(X, outer_faces(C), lambda c: np.isclose(c[:, 2], h + 15))[2]; e = np.isclose(X[:, 2], h) & (np.isclose(X[:, 0], 0) | np.isclose(X[:, 0], L)); fix = {(i, 2): 0. for i in np.where(e)[0]} | {(o((0, 0, h)), 0): 0., (o((0, 0, h)), 1): 0., (o((L, 0, h)), 1): 0.}
    u, r, s, m = static(name, X, C, E, .3, fix, face_load(X, top, 2, -15 * 9.81 / (L * 200))); print(f"  {name}  中央の下がり 前 {-u[o((L / 2, 0, h + 15)), 2]:.3f}  真ん中 {-u[o((L / 2, 100, h + 15)), 2]:.3f}  奥 {-u[o((L / 2, 200, h + 15)), 2]:.3f} mm  反力 {r[:, 2].sum():.1f} N")
shelf("043_shelf_two_ribs", 20., True); shelf("044_shelf_one_rib", 40., False)
# ねじり：閉じた管と、すき間のある管（鋼、平均半径 20、厚さ 1、長さ 200 mm、両端の断面は回るだけで軸方向は自由）
r, t, l, G, ang = 20., 1., 200., 205000 / 2.6, np.radians(1.)
Jc, Jo = 2 * np.pi * r * t * (r * r + t * t / 4), 2 * np.pi * r * t**3 / 3; print(f"J 閉 {Jc:.0f}  開 {Jo:.2f}  比 {Jc / Jo:.0f}  1° のトルク 閉 {G * Jc * ang / l:.0f}  開 {G * Jo * ang / l:.1f} N·mm")
def tube(name, slit, nl=3, nt=96, nz=50):
    gap = .3 / r if slit else 0.; th = np.linspace(gap / 2, 2 * np.pi - gap / 2, nt + 1) if slit else np.linspace(0, 2 * np.pi, nt + 1)[:-1]; m = len(th); R = np.linspace(r - t / 2, r + t / 2, nl + 1); z = np.linspace(0, l, nz + 1)
    X = np.array([(a * np.cos(b), a * np.sin(b), c) for c in z for b in th for a in R]); k = lambda i, j, h: h * m * (nl + 1) + (j % m) * (nl + 1) + i
    C = np.array([[k(i, j, h), k(i + 1, j, h), k(i + 1, j + 1, h), k(i, j + 1, h), k(i, j, h + 1), k(i + 1, j, h + 1), k(i + 1, j + 1, h + 1), k(i, j + 1, h + 1)] for h in range(nz) for j in range(nt) for i in range(nl)])
    A, B = (np.where(np.isclose(X[:, 2], v))[0] for v in (0, l)); fix = {(i, d): 0. for i in A for d in (0, 1)} | {(i, 0): -ang * X[i, 1] for i in B} | {(i, 1): ang * X[i, 0] for i in B}; o = int(np.argmin(np.linalg.norm(X - (-r + t / 2, 0, l / 2), axis=1))); fix[o, 2] = 0.
    u, f, s, mi = static(name, X, C, 205000., .3, fix, {}); T = (X[B, 0] * f[B, 1] - X[B, 1] * f[B, 0]).sum(); mid = abs(X[:, 2] - l / 2) < 1; tau = np.hypot(s[mid, 4], s[mid, 5]).max()
    print(name, f"1° ねじるトルク {T:.1f} N·mm  中央のせん断応力の最大 {tau:.2f} MPa  端の軸方向のずれ {u[B, 2].min():.4f}〜{u[B, 2].max():.4f} mm"); return X, C, u, s, T, tau
for name, sl, amp in (("041_tube_closed", False, 1.), ("042_tube_slit", True, 1.)):
    X, C, u, s, T, tau = tube(name, sl); k = 1000. / T; print("   1 N·m をかけたとき  ねじれ", round(k, 4), "°  せん断応力", round(tau * k, 2), "MPa"); write_vtu(ROOT / f"results/ch04/{name}.vtu", X, C, dict(u=u, uz=u[:, 2], ur=u * [1, 1, 0], tau=np.hypot(s[:, 4], s[:, 5]) * k))
