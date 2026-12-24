"""第5章の結果図（ParaView）。使い方: pvbatch ch05_07_paraview.py。文字は ch05_08 で書き足す"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch05/", R + "/results/ch05/_pv/"
os.makedirs(TMP, exist_ok=True)
for pat, hi, size, foc, pos, sc, up in (("big", 10000, (1200, 1100), (48, 40, 5), (-60, 100, 300), 54, (0, 1, 0)), ("col", 5000, (1200, 1100), (52, 36, 5), (112, -55, 300), 60, (1, 0, 0)), ("arch", 1500, (1600, 560), (0, 1, 5), (0, 90, 200), 37, (0, 1, 0))):
    v = view(size, foc, pos, sc, up=up); last = None
    for f in sorted(glob.glob(RES + pat + "_*.vtu")):
        if last: Hide(last, v)
        last = XMLUnstructuredGridReader(FileName=[f]); color(Show(last, v), "m", 0, hi, edges=False, preset="Viridis (matplotlib)"); shot(v, TMP + os.path.basename(f)[:-4] + ".png", size)
