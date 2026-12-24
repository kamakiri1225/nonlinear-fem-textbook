"""第3章の結果図（ParaView）。使い方: pvbatch ch03_06_paraview.py。文字は ch03_07 で書き足す"""
import math
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch03/", R + "/results/ch03/_pv/"
os.makedirs(TMP, exist_ok=True)
rd = lambda n: XMLUnstructuredGridReader(FileName=[RES + n + ".vtu"])

# 固有モード（1〜4 次）
for m in (1, 2, 3, 4):
    v = view((800, 560), (50, 5, 10), (-55, 110, 160), 38, up=(0, 1, 0))
    w = warp(rd(f"mode{m}"), 0); color(Show(w, v), "mag", 0, 1, preset="Viridis (matplotlib)")
    for k in range(12):
        w.ScaleFactor = 14 * math.sin(2 * math.pi * k / 12)
        shot(v, TMP + f"mode{m}_{k:02d}.png", (800, 560))
    w.ScaleFactor = 14; shot(v, TMP + f"mode{m}_max.png", (800, 560)); Delete(v)

# 大変形の時刻歴
v = view((1600, 640), (50, 0, 2.5), (10, 60, 150), 21, up=(0, 1, 0))
last = None
for k in range(0, 251, 5):
    if last: Hide(last, v)
    last = warp(rd(f"nl_{k:03d}"), 3); color(Show(last, v), "uy", -2, 2)
    shot(v, TMP + f"nl_{k:03d}.png", (1600, 640))
