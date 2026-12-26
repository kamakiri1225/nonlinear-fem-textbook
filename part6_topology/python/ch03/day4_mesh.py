"""4日目：網目だけを変える（2〜5分かかる）"""
from topo2 import *

MESH = [(60, 20), (120, 40), (180, 60)]
print("フィルターなし"); compare([(f"{a} x {b}", Beam(a, b), dict(p=3, r=0)) for a, b in MESH], "results/day4_none.png")
print("半径 1.5 のまま"); compare([(f"{a} x {b}", Beam(a, b), dict(p=3, r=1.5)) for a, b in MESH], "results/day4_r15.png")
