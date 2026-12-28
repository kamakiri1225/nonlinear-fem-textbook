"""2 章：支え方と反力。  python3 ch02_01_calc.py"""
import numpy as np
from beam import beam
from mesh import grid
from static3d import static
from fistr_solid import ROOT, write_vtu
L, EI, q = 900., 9000. * 200 * 15**3 / 12, 15 * 9.81 / 900; n = 180; x = np.linspace(0, L, n + 1); S = {}
at = lambda p: int(round(p / L * n))
def show(k, fix, point={}, q=q):
    w, th, R, M = beam(x, EI, q, point, fix); S[k] = (w, M); print(f"{k:12s} たわみ最大 {abs(w).max():.4f} mm  モーメント最大 {abs(M).max():.0f} N·mm  反力", {round(x[i]): round(v, 2) for i, v in R.items()}); return w, R, M
print("本 15 kg を一様に"); show("両端に載せる", {(0, 0): 0, (n, 0): 0}); show("両端を固定", {(0, 0): 0, (0, 1): 0, (n, 0): 0, (n, 1): 0}); show("片持ち", {(0, 0): 0, (0, 1): 0})
show("3 か所", {(0, 0): 0, (n // 2, 0): 0, (n, 0): 0})
for d in (.5, 1., 2., 3.): show(f"中央 {d} 低い", {(0, 0): 0, (n // 2, 0): d, (n, 0): 0})
print("100 N を左から 300 mm に"); show("寄せて載せる", {(0, 0): 0, (n, 0): 0}, {at(300): 100.}, 0.)
print("支えを内側へ"); A = np.arange(361) / L; D = []
for a in A:
    xx = np.unique(np.r_[np.linspace(0, L, 361), a * L, L - a * L].round(6)); i, j = (int(np.argmin(abs(xx - p))) for p in (a * L, L - a * L)); w, _, _, M = beam(xx, EI, q, {}, {(i, 0): 0, (j, 0): 0}); D.append((abs(w).max(), abs(M).max()))
D = np.array(D); k = D[:, 0].argmin(); print(f"たわみが最小 a/L = {A[k]:.3f} {D[k, 0]:.4f} mm（端の {D[0, 0] / D[k, 0]:.1f} 分の 1） モーメントが最小 a/L = {A[D[:, 1].argmin()]:.3f}")
for a in (50, 100, 150, 200): i = int(np.argmin(abs(A - a / L))); print(a, "mm", D[i].round(3), A[i] * L)
np.savez(ROOT / "results/ch02/calc.npz", x=x, A=A, D=D, **{f"w_{k}": v[0] for k, v in S.items()}, **{f"M_{k}": v[1] for k, v in S.items()})
# 支え方と応力の流れ（鋼、長さ 500、高さ 50、厚さ 10 mm の板。中央または先に 1000 N）
l, h, tk, F = 500., 50., 10., 1000.; X, C = grid(np.linspace(0, l, 101), np.linspace(0, h, 11)); o = lambda p: int(np.argmin(np.linalg.norm(X - p, axis=1)))
lft, rgt = (np.where(np.isclose(X[:, 0], v))[0] for v in (0, l)); Z = tk * h * h / 6
for name, fix, load, Mth in (("021_simple", {(o((0, 0)), 0): 0, (o((0, 0)), 1): 0, (o((l, 0)), 1): 0}, {(o((l / 2, h)), 1): -F}, F * l / 4), ("022_clamped", {(i, k): 0 for i in np.r_[lft, rgt] for k in (0, 1)}, {(o((l / 2, h)), 1): -F}, F * l / 8), ("023_cantilever", {(i, k): 0 for i in lft for k in (0, 1)}, {(o((l, h)), 1): -F}, F * l)):
    u, r, s, m = static(name, X, C, 205000., .3, fix, load, "plane_stress", tk); I = tk * h**3 / 12
    print(name, f"下向き最大 {-u[:, 1].min():.4f} mm  反力の合計 {r[:, 1].sum():.2f} N  左 {r[lft, 1].sum():.1f}  左のモーメント {(r[lft, 0] * -(X[lft, 1] - h / 2)).sum():.0f}  はりの式の応力 {Mth / Z:.1f} MPa  はりのたわみ {dict(s=F * l**3 / 48, c=F * l**3 / 192).get({'021': 's', '022': 'c'}.get(name[:3]), F * l**3 / 3) / 205000 / I:.4f}  1/4 の所の応力 {s[o((l / 4, 0)), 0]:.1f}")
    write_vtu(ROOT / f"results/ch02/{name}.vtu", X, C, dict(u=u, sx=s[:, 0]))
