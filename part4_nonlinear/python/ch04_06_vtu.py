"""7章：FrontISTR の結果を .vtu に書く（鏡映しで全体の形にする）"""
from ch04_models import *
from figstyle import ROOT
from fistr_io import write_vtu
from ch04_06_mirror import mirror
OUT, D = ROOT / "results" / "ch04", "20261222_"
N, E, *_ = plate()
for k in range(0, 101, 10):
    a = fres(D + "052_rubber_plate_hole", max(k, 1))[0]; g = 1 if k else 0; s = a["NodalSTRESS"][:, 0] * g
    M, U, F, d = mirror(N, a["DISPLACEMENT"] * g, E, dict(sx=s), (0, 1, 2)); write_vtu(OUT / f"plate_{k:03d}.vtu", M + U, F, 361, d); print(k, s.min().round(2), s.max().round(2))
N, E, *_ = pad()
for tag, nm in (("fbar", "053_rubber_pad_fbar"), ("full", "054_rubber_pad_full")):                       # 手前の半分を切り取って、断面を見せる
    for k in range(0, 11):
        a = fres(D + nm, max(k, 1))[0]; g = 1 if k else 0; p = -a["NodalSTRESS"][:, :3].mean(1) * g
        M, U, F, d = mirror(N, a["DISPLACEMENT"] * g, E, dict(p=p), (0, 2)); write_vtu(OUT / f"pad_{tag}_{k:02d}.vtu", M + U, F, 361, d); print(tag, k, p.min().round(2), p.max().round(2))
