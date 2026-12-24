"""第2章の結果図（ParaView）。使い方: pvbatch ch02_07_paraview.py。文字は ch02_08 で書き足す"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch02/", R + "/results/ch02/_pv/"
os.makedirs(TMP, exist_ok=True); last = None
for pat, name, lo, hi, pre, args in (("bend", "sxx", -250, 250, "Cool to Warm", ((1600, 700), (0, 3, 0), (60, 55, 130), 30, (0, 1, 0))),
                                     ("cyl", "hoop", 30, 85, "Viridis (matplotlib)", ((1600, 1000), (0, 0, 0), (-120, -260, 330), 180, (0, 0, 1)))):
    v = view(*args[:4], up=args[4]); last = None
    for f in sorted(glob.glob(RES + pat + "_*.vtu")):
        if last: Hide(last, v)
        last = XMLUnstructuredGridReader(FileName=[f]); color(Show(last, v), name, lo, hi, preset=pre); shot(v, TMP + os.path.basename(f)[:-4] + ".png", args[0])
