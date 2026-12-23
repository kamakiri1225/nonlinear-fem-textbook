"""6章：FrontISTR の入力を作る（045〜）"""
from ch06_models import *
D, C = "20261222_", "CONVERG=1.0e-7, MAXITER=60"
PARAM = "1.0e-2, 5.0e-3, 1.0e-2, 1.0e-4\n1.0e-6, -1.0e-6, 1.0, -1.0e-2, 1.05"          # 1 行目は既定値。2 行目の先頭：はじめに「当たっている」とみなすすき間（要素の長さに対する割合）
tol = lambda f: [(i, k, f[i, k]) for i in range(len(f)) for k in range(3) if abs(f[i, k]) > 1e-9]
N, E, bc, f, sl, ma = two_rings()
ccase(D + "045_contact_rings", N, E, bc, [(f"!STEP, SUBSTEPS=10, {C}", [], [1])], sl, ma, 0.0, [tol(100 * f)], param=PARAM)
N, E, bc, f, sl, ma = two_rings(-GAP)                                  # 焼きばめ：外側の内半径が 0.05 mm 小さい
ccase(D + "046_contact_shrink_fit", N, E, bc, [(f"!STEP, SUBSTEPS=1, {C}", [], [])], sl, ma, 0.0, param=PARAM)
N, E, bc, top, sl, ma, x = hertz()
ccase(D + "047_contact_hertz", N, E, bc, [(f"!STEP, SUBSTEPS=10, {C}", [(i, 1, -.1) for i in top], [])], sl, ma, 0.0, param=PARAM)
N, E, bc, f, top, sl, ma = block()
ccase(D + "048_contact_friction", N, E, bc, [(f"!STEP, SUBSTEPS=1, {C}", [(i, 0, 0.0) for i in top], [1]), (f"!STEP, SUBSTEPS=30, {C}", [(i, 0, .006) for i in top], [1])], sl, ma, MU, [tol(f)], param=PARAM, tpen=1e6)
