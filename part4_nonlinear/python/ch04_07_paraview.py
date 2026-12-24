"""第4章の結果図（ParaView）。使い方: pvbatch ch04_07_paraview.py。文字は ch04_08 で書き足す"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch04/", R + "/results/ch04/_pv/"
os.makedirs(TMP, exist_ok=True)
for pat, name, lo, hi, size, foc, pos, sc, up in (("plate", "sx", 0, 12, (1600, 760), (0, 0, 0), (-45, -110, 190), 48, (0, 1, 0)), ("pad", "p", 0, 1.5, (1600, 900), (0, 8, 0), (-25, -90, 45), 22, (0, 0, 1))):
    v = view(size, foc, pos, sc, up=up); last = None
    for f in sorted(glob.glob(RES + pat + "_*.vtu")):
        if last: Hide(last, v)
        last = XMLUnstructuredGridReader(FileName=[f]); color(Show(last, v), name, lo, hi, preset="Viridis (matplotlib)"); shot(v, TMP + os.path.basename(f)[:-4] + ".png", size)
