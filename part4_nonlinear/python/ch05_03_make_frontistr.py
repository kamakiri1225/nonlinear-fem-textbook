"""8章：FrontISTR の入力を作る（055〜）"""
from ch05_models import *
D, C = "20261222_", "CONVERG=1.0e-6, MAXITER=100"
_, N, E, _, tip, w = beam(); fix = [(i, k, 0.0) for i in np.where(N[:, 0] == 0)[0] for k in (0, 1)]
gcase(D + "055_large_deflection", N, E, fix, [(f"!STEP, SUBSTEPS=20, {C}", [], [1])], [[(i, 1, 10 * EI / L**2 * a) for i, a in zip(tip, w)]])
gcase(D + "056_column_buckling", N, E, fix, [(f"!STEP, SUBSTEPS=26, {C}", [], [1])], [[(i, 0, -1.3 * PCR * a) for i, a in zip(tip, w)] + [(i, 1, .002 * 1.3 * PCR * a) for i, a in zip(tip, w)]])
_, X, E, _, end, mid, top = arch(400); bc = [(i, k, 0.0) for i in end for k in (0, 1)] + [(i, 0, 0.0) for i in mid]
gcase(D + "057_arch_disp", X, E, bc, [(f"!STEP, SUBSTEPS=36, {C}", [(top, 1, -18.0)], [])])
gcase(D + "058_arch_load", X, E, bc, [(f"!STEP, SUBSTEPS=25, {C}", [], [1])], [[(top, 1, -250.0)]])                  # 右半分なので、500 N の半分
