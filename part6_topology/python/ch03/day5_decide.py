"""5日目：決めた設定と、その両どなりを比べる"""
from topo2 import *

MESH, P, R = (120, 40), 3, 1.5          # 決めた設定
b = Beam(*MESH)
compare([("決めた設定", b, dict(p=P, r=R)), ("p を 2 に", b, dict(p=2, r=R)), ("p を 4 に", b, dict(p=4, r=R)),
         ("r を 1 に", b, dict(p=P, r=1)), ("r を 2 に", b, dict(p=P, r=2)), ("p=1・フィルターなし", b, dict(p=1, r=0))], "results/day5.png")
