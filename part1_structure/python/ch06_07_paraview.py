"""第6章の結果図（ParaView）。使い方: pvbatch ch06_07_paraview.py。文字は ch06_08 で書き足す"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pv_common import *
RES, TMP = R + "/results/ch06/", R + "/results/ch06/_pv/"
os.makedirs(TMP, exist_ok=True)
rd = lambda n: XMLUnstructuredGridReader(FileName=[RES + n + ".vtu"])

# 穴あき板（1/4 を折り返して全体を見せる）と、穴のまわり
r = rd("20261222_006_hole_plate")
for name, focal, scale in (("hole_all", (0, 0, 0), 52), ("hole_zoom", (0, 0, 0), 16)):
    sz = (1600, 800) if name == "hole_all" else (1000, 800)
    v = view(sz, focal, (0, 0, 300), scale, up=(0, 1, 0))
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        t = Transform(Input=r); t.Transform = "Transform"; t.Transform.Scale = [sx, sy, 1]
        color(Show(t, v), "sx", 0, 300, edges=name == "hole_zoom")
    shot(v, TMP + name + ".png", sz); Delete(v)

# 板：シェルと立体
for name, f in (("plate_shell", "20261222_009_plate_shell"), ("plate_solid", "20261222_010_plate_solid")):
    v = view((1000, 700), (50, 50, -6), (-120, -200, 190), 52)
    color(Show(warp(rd(f), 250), v), "uz", -.0675, 0, preset="Viridis (matplotlib)")
    shot(v, TMP + name + ".png", (1000, 700)); Delete(v)

# 屋根：1/4 を折り返す。たわみを増やすコマ
r = rd("20261222_011_roof_shell")
v = view((1600, 900), (25, 0, 20), (-40, -75, 75), 23)
parts = []
for mx in (0, 1):
    for my in (0, 1):
        c = Calculator(Input=r); c.ResultArrayName = "x2"; c.CoordinateResults = 1
        parts.append((c, mx, my))
        color(Show(c, v), "uz", -.3, .05, preset="Viridis (matplotlib)")
for k in range(13):
    s = 20 * k / 12
    for c, mx, my in parts:
        X = f"(coordsX+{s}*u_X)"; Y = f"(coordsY+{s}*u_Y)"
        X = f"(50-{X})" if mx else X; Y = f"(-{Y})" if my else Y
        c.Function = f"{X}*iHat+{Y}*jHat+(coordsZ+{s}*u_Z)*kHat"
    shot(v, TMP + f"roof_{k:02d}.png", (1600, 900))
