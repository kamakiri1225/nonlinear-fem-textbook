"""10 章の演習 2：ボルトを角へ近づけたときの効き目を、リブなしとリブ付きで比べる。  python3 ch10_02_bolt.py"""
import numpy as np
import lbox as lb
from static3d import static
from fistr_solid import ROOT
F = 50.; out = []
for t, rib in ((3., 0.), (5., 0.), (5., 4.)):
    for bx in (30., 20.):
        lb.BX = bx; X, C, G = lb.lbox(t, rib)
        u, r, s, m = static("110_bolt", X, C, 2500., .35, {(i, d): 0. for i in G["washer"] for d in range(3)}, {(i, 0): -F * w for i, w in zip(G["rim"], G["w"])})
        d = -(u[G["rim"], 0] * G["w"]).sum(); out.append((t, rib, bx, d)); print(f"板 {t} リブ {rib} ボルト {bx} mm  軸の動き {d:.4f} mm", flush=True)
np.savez(ROOT / "results/ch10/bolt.npz", out=np.array(out))
