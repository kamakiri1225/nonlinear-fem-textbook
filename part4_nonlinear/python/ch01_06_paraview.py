"""第1章の結果図（ParaView）。使い方: pvbatch ch01_06_paraview.py。文字は ch01_07 で書き足す"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch01/", R + "/results/ch01/_pv/"
os.makedirs(TMP, exist_ok=True)


v = view((1600, 900), (0, 0, 0), (-60, -110, 150), 36, up=(0, 0, 1)); last = None
for name, lo, hi, pre, ks in (("peeq", 0, .5, "Viridis (matplotlib)", range(1, 16)), ("mises", 0, 260, "Viridis (matplotlib)", (15,)), ("sxx", -250, 250, "Cool to Warm", (15, 31))):
    for k in ks:
        if last: Hide(last, v)
        last = XMLUnstructuredGridReader(FileName=[RES + f"plate_{k:02d}.vtu"]); color(Show(last, v), name, lo, hi, preset=pre); shot(v, TMP + f"{name}_{k:02d}.png", (1600, 900))
