"""1日目：標準の設定で解く"""
from topo2 import *

P = 3.0          # べき乗
R = 1.5          # フィルター半径（要素1つの幅が 1）
compare([("標準", Beam(60, 20), dict(p=P, r=R))], "results/day1.png")
