"""5章：FrontISTR の入力を作る（035〜）"""
import sys
from ch02_models import *
C, C6 = ("CONVERG=1.0e-%d, MAXITER=50" % k for k in (9, 6)); D = "20261222_"
N, E = CUBE; base = sym(N); top = np.where(N[:, 0] == 1)[0]
pull = lambda v: [(i, 0, v) for i in top]
el = lambda m, f=", INFINITESIMAL": f"!ELASTIC{f}\n{m['E']}, {m['nu']}\n"

# 035〜036 くり返し（等方硬化、移動硬化）、039 移動硬化を1方向だけ
cyc = [(f"!STEP, SUBSTEPS={n}, {C}", pull(v), []) for n, v in ((60, .006), (120, -.012), (120, .012))]
for no, h in (("035_cyclic_iso", "BILINEAR"), ("036_cyclic_kin", "KINEMATIC"), ("044_cyclic_kin_fixed", "KINEMATIC")):
    fcase(D + no, N, E, base, cyc, el(CYC) + f"!PLASTIC, YIELD=MISES, HARDEN={h}, INFINITESIMAL\n{CYC['sy']}, {CYC['H']}")
# 037 折れ線の硬化（大きなひずみ、公称ひずみ 15 % まで）
tb = "\n".join(f"{s:.10g}, {p:.10g}" for p, s in table())
fcase(D + "037_tensile_multilinear", N, E, base, [(f"!STEP, SUBSTEPS=150, {C6}", pull(.15), [])], el(dict(E=E_T, nu=.3), "") + "!PLASTIC, YIELD=MISES, HARDEN=MULTILINEAR\n" + tb)
tb2 = "\n".join(f"{s:.10g}, {max(e/100 - s/E_T, 0) if k else 0:.10g}" for k, (e, s) in enumerate(TEST))
fcase(D + "038_tensile_nominal_input", N, E, base, [(f"!STEP, SUBSTEPS=150, {C6}", pull(.15), [])], el(dict(E=E_T, nu=.3), "") + "!PLASTIC, YIELD=MISES, HARDEN=MULTILINEAR\n" + tb2)
# 039 粘弾性：せん断ひずみ 1 % を一気に与えて、そのまま保つ
allz = [(i, k, 0.0) for i in range(8) for k in (1, 2)] + [(i, 0, 0.0) for i in range(8) if N[i, 1] == 0]
sh = [(i, 0, .01) for i in range(8) if N[i, 1] == 1]
vis = "!VISCOELASTIC, INFINITESIMAL\n" + "\n".join(f"{g}, {t}" for g, t in VIS["terms"])
fcase(D + "039_visco_shear", N, E, allz, [(f"!STEP, TYPE=VISCO, {C}\n0.001, 0.001", sh, []), (f"!STEP, TYPE=VISCO, {C}\n0.5, 60.0", [(i, 0, 0.0) for i, _, _ in sh], [])], el(VIS) + vis)
# 040 クリープ：応力 100 MPa を一定に、041 ひずみを一定に
cr = f"!CREEP, TYPE=NORTON\n{CRP['A']}, {CRP['n']}, 0.0"
one = [(i, 0, .25 * 100) for i in top]
fcase(D + "040_creep_constant_stress", N, E, base, [(f"!STEP, SUBSTEPS=1, {C}", [], [1]), (f"!STEP, TYPE=VISCO, {C6}\n10.0, 1000.0", [], [1])], el(CRP, "") + cr, [one])
fcase(D + "041_creep_relaxation", N, E, base, [(f"!STEP, SUBSTEPS=1, {C}", pull(.001), []), (f"!STEP, TYPE=VISCO, {C}\n2.0, 1000.0", pull(0.0), [])], el(CRP, "") + cr)
# 042 4点曲げ：降伏の始まりの 1.4 倍まで曲げて、力を抜く（はじめに 1/600 だけ抜く）
N, E, bc, f = beam(); M = 1.4 * MY; ld = [(i, 1, f[i, 1] * M) for i in np.where(f[:, 1] != 0)[0]]
sc = lambda c: [(i, k, c * v) for i, k, v in ld]
fcase(D + "042_bending_springback", N, E, bc, [(f"!STEP, SUBSTEPS=28, {C}", [], [1]), (f"!STEP, SUBSTEPS=1, {C}", [], [1, 2]), (f"!STEP, SUBSTEPS=5, {C}", [], [1, 2, 3])],
      el(BND) + f"!PLASTIC, YIELD=MISES, HARDEN=BILINEAR, INFINITESIMAL\n{BND['sy']}, 0.0", [ld, sc(-1/600), sc(-1 + 1/600)])
# 043 円筒のクリープ
N, E, bc, f = cylinder(); ld = [(i, k, PC * f[i, k]) for i in range(len(N)) for k in (0, 1) if abs(f[i, k]) > 1e-9]
fcase(D + "043_creep_cylinder", N, E, bc, [(f"!STEP, SUBSTEPS=1, {C}", [], [1])] + [(f"!STEP, TYPE=VISCO, {C6}\n{dt}, {n*dt}", [], [1]) for n, dt in TS], el(CRP, "") + cr, [ld])
