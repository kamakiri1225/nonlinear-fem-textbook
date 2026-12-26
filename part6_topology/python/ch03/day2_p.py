"""2日目：べき乗 p だけを変える"""
from topo2 import *

P_LIST = [1, 1.5, 2, 3, 5, 8]
compare([(f"p = {p}", Beam(60, 20), dict(p=p, r=1.5)) for p in P_LIST], "results/day2.png")
