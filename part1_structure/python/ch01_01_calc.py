"""1 章：棚板のたわみ。手計算、はりのプログラム、FrontISTR（立体）を比べる。  python3 ch01_01_calc.py"""
import numpy as np
from beam import beam
from mesh import grid, outer_faces, pick
from static3d import static, face_load
from fistr_solid import ROOT, write_vtu
L, b, t, E, W = 900., 200., 15., 9000., 15 * 9.81       # mm, MPa, N（本 15 kg）
I = b * t**3 / 12; q = W / L
hand = 5 * q * L**4 / (384 * E * I); print(f"q = {q:.4f} N/mm  I = {I:.0f} mm4  手計算 {hand:.3f} mm  曲げ応力 {W * L / 8 / (b * t * t / 6):.2f} MPa")
for n in (2, 4, 8):
    x = np.linspace(0, L, n + 1); w, th, R, M = beam(x, E * I, q, fix={(0, 0): 0, (n, 0): 0}); print(f"はり {n} 分割  中央 {w[n // 2]:.4f} mm  反力 {R}")
for e in (7000, 9000, 11000): print(f"E = {e}: {5 * q * L**4 / (384 * e * I):.2f} mm")
X, C = grid(np.linspace(0, L, 61), np.linspace(0, b, 13), np.linspace(0, t, 4)); F = outer_faces(C)
top = pick(X, F, lambda c: np.isclose(c[:, 2], t))[2]
fix = {(i, 2): 0. for i in np.where(np.isclose(X[:, 2], 0) & (np.isclose(X[:, 0], 0) | np.isclose(X[:, 0], L)))[0]}
o = lambda p: int(np.argmin(np.linalg.norm(X - p, axis=1)))
fix |= {(o((0, 0, 0)), 0): 0., (o((0, 0, 0)), 1): 0., (o((L, 0, 0)), 1): 0.}
u, r, s, m = static("011_shelf", X, C, E, .3, fix, face_load(X, top, 2, -W / (L * b)))
mid = [o((L / 2, y, 0)) for y in (0, b / 2, b)]; print("FrontISTR 中央（手前の縁、真ん中、奥の縁）", u[mid, 2].round(3), " 反力の合計", r[:, 2].sum().round(3), " 本の重さ", round(W, 2), " 下面中央の応力", s[mid[1], 0].round(2))
write_vtu(ROOT / "results/ch01/shelf.vtu", X, C, dict(u=u, down=-u[:, 2]))
# ものさし（ステンレス、幅 25 mm、厚さ 1.0 mm）を 250 mm 出して、100 円玉（4.8 g）を載せる
Er = 200000.
for th in (.95, 1., 1.05):
    print(f"ものさし 厚さ {th}: 1 枚で {.0048 * 9.81 * 250**3 / (3 * Er * 25 * th**3 / 12):.3f} mm、10 枚で {.048 * 9.81 * 250**3 / (3 * Er * 25 * th**3 / 12):.2f} mm")
