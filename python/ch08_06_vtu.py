"""8章：FrontISTR の結果を .vtu に書く（変形は実際の大きさ）"""
from ch08_models import *
from ch07_06_mirror import mirror
from figstyle import ROOT
from fistr_io import write_vtu
OUT, D = ROOT / "results" / "ch08", "20261222_"
_, N, E, *_ = beam(); B = solid(N, E); _, X, F, *_ = arch(400); A = solid(X, F)
for tag, nm, (P, H8), ks, ax in (("big", "055_large_deflection", B, range(0, 21, 2), ()), ("col", "056_column_buckling", B, [0, 10, 18, 19, 20, 21, 22, 23, 24, 26], ()), ("arch", "057_arch_disp", A, range(0, 37, 3), (0,))):
    for k in ks:
        a = read_result(FR / (D + nm) / f"model.res.0.{max(k, 1)}")[0]; g = 1 if k else 0
        M, U, C, d = mirror(P, a["DISPLACEMENT"] * g, H8, dict(m=a["NodalMISES"][:, 0] * g), ax); write_vtu(OUT / f"{tag}_{k:02d}.vtu", M + U, C, 361, d)
    print(tag, d["m"].max(), (M + U).min(0), (M + U).max(0))
