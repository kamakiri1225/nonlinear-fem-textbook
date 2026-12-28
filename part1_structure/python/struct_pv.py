"""1〜4・7〜10 章の結果を ParaView で描く（文字なし）。文字は struct_compose.py で足す。  pvbatch struct_pv.py [c1 ...]"""
from pv_common import *
import os, sys
OUTD = R + "/results/pv"; os.makedirs(OUTD, exist_ok=True)
def draw(name, vtu, arr, lo, hi, size, focal, dirc, scale, amps, preset="Turbo", up=(0, 0, 1), edges=True, ghost=True, dist=600):
    n = sum(d * d for d in dirc) ** .5; v = view(size, focal, [f + dist * d / n for f, d in zip(focal, dirc)], scale, up); s = XMLUnstructuredGridReader(FileName=[f"{R}/results/{vtu}.vtu"]); w = warp(s, 0.)
    if ghost: g = Show(FeatureEdges(Input=ExtractSurface(Input=s)), v); g.ColorArrayName = [None, ""]; g.AmbientColor = g.DiffuseColor = [.45, .45, .45]; g.LineWidth = 2
    d = Show(w, v); color(d, arr, lo, hi, edges, preset); d.Ambient = .7; d.Diffuse = .35
    for i, a in enumerate(amps): w.ScaleFactor = a; shot(v, f"{OUTD}/{name}_{i}.png", size)
    Delete(v)
LV = dict(size=(900, 860), focal=(22, 0, 25), dirc=(1, -1.15, .85), scale=40)
FLAT = dict(dirc=(0, 0, 1), up=(0, 1, 0), dist=300)
def c1(): draw("shelf", "ch01/shelf", "down", 0, 2.8, (1500, 620), (450, 100, 0), (-.35, -1, .55), 205, (0, 8, 16, 24, 32), dist=3000)
def c2():
    for k in ("021_simple", "022_clamped", "023_cantilever"): draw(k[4:], f"ch02/{k}", "sx", -40, 40, (1500, 330), (250, 5 if k[2] != "3" else -10, 0), scale=62, amps=(150 if k[2] != "3" else 25,), preset="Cool to Warm", edges=False, **FLAT)
def c3(): draw("step", "ch03/031_step_bar", "sx", 0, 120, (1400, 560), (50, 0, 0), (-.45, -1, .6), 23, (0,), ghost=False, edges=False)
def c4():
    for n, k in (("closed", 1000 / 345580.3), ("slit", 1000 / 286.3)): draw(n, "ch04/041_tube_closed" if n == "closed" else "ch04/042_tube_slit", "tau", 0, 25, (700, 1000), (0, 0, 98), (1, -.45, .5), 118, [k * a for a in (0, 2.5, 5, 7.5, 10)])
def c7():
    for n, a in (("a", 100), ("c", 100), ("dp", 100), ("dm", 100)): draw(f"sup_{n}", f"ch07/{n}", "ux", -75, 75, amps=(a,), preset="Cool to Warm", **LV)
def c8():
    for k in ("sharp", "round"):
        for m in (2, 4, 8, 16): draw(f"{k}{m}", f"ch08/{k}_{m}", "s1", 0, 45, (700, 700), (5.6, 5.6, 0), scale=5.8, amps=(0,), ghost=False, **FLAT)
def c9():
    draw("mises", "ch09/091_steel_washer", "mises", 0, 35, amps=(60,), **LV); draw("worst", "ch09/091_steel_washer", "worst", -35, 35, amps=(60,), preset="Cool to Warm", **LV)
    draw("wide", "ch09/091_steel_washer", "mises", 0, 350, amps=(60,), **LV)
    draw("back", "ch09/091_steel_washer", "worst", -35, 35, amps=(60,), preset="Cool to Warm", **(LV | dict(dirc=(-1, -1.15, .6))))
def c10():
    for k in ("101_steel_3", "104_pla_3", "105_pla_8", "106_pla_5_rib"): draw(k[:3], f"ch10/{k}", "ux", 0, .25, amps=(2 if k[2] == "4" else 40,), **LV)
for k in sys.argv[1:] or ("c1", "c2", "c3", "c4", "c7", "c8", "c9", "c10"): globals()[k](); print(k, flush=True)
