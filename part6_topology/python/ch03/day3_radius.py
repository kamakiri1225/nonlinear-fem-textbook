"""3日目：フィルター半径 r だけを変える（1 は「なし」と同じ）"""
from topo2 import *

R_LIST = [1, 1.5, 2, 2.5, 3, 4]
compare([(f"r = {r}", Beam(60, 20), dict(p=3, r=r)) for r in R_LIST], "results/day3.png")
