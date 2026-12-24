"""第3章の結果図（ParaView）。使い方: pvbatch ch03_07_paraview.py。文字は ch03_08 で書き足す"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch03/", R + "/results/ch03/_pv/"
os.makedirs(TMP, exist_ok=True)
for pat, name, lo, hi, pre, args in (("ring", "hoop", 0, 250, "Viridis (matplotlib)", ((1600, 1000), (0, 0, 0), (-120, -260, 330), 200, (0, 0, 1))),
                                     ("hertz", "mises", 0, 1200, "Viridis (matplotlib)", ((1600, 1000), (0, 0, 2.5), (22, 20, 60), 7, (0, 1, 0))),
                                     ("slide", "txy", -30, 30, "Cool to Warm", ((1600, 800), (20, 0, 4), (45, 30, 70), 14, (0, 1, 0)))):
    if pat == "hertz":                                                  # 全体図
        v = view((1600, 1000), (0, 0, 2.5), (40, 45, 80), 27, (0, 1, 0)); g = XMLUnstructuredGridReader(FileName=[RES + "hertz_10.vtu"]); color(Show(g, v), name, lo, hi, preset=pre); shot(v, TMP + "whole.png", (1600, 1000))
    v = view(*args[:4], up=args[4]); last = None
    for f in sorted(glob.glob(RES + pat + "_*.vtu")):
        if last: Hide(last, v)
        last = XMLUnstructuredGridReader(FileName=[f]); color(Show(last, v), name, lo, hi, preset=pre); shot(v, TMP + os.path.basename(f)[:-4] + ".png", args[0])
