"""1・2・4・5 章のモードの形を ParaView で描く（文字なし）。文字は vib_compose.py で足す。  pvbatch vib_pv.py"""
from pv_common import *
import os, sys
OUTD = R + "/results/pv"; os.makedirs(OUTD, exist_ok=True)
def draw(name, vtu, m, arr, lo, hi, size, focal, dirc, scale, amp, preset="Turbo", ks=(-1, -.71, 0, .71, 1), edges=True):
    v = view(size, focal, [f + 3 * d for f, d in zip(focal, dirc)], scale); s = XMLUnstructuredGridReader(FileName=[f"{R}/results/{vtu}.vtu"]); w = warp(s, 0., f"m{m}")
    g = Show(FeatureEdges(Input=ExtractSurface(Input=s)), v); g.ColorArrayName = [None, ""]; g.AmbientColor = g.DiffuseColor = [.5, .5, .5]; g.LineWidth = 2
    d = Show(w, v); color(d, arr, lo, hi, edges, preset); d.Ambient = .7; d.Diffuse = .35
    for i, k in enumerate(ks): w.ScaleFactor = amp * k; shot(v, f"{OUTD}/{name}_{i}.png", size)
    Delete(v)
def shaft():
    size = (1200, 480); v = view(size, (0, -.02, .43), (-.9, .73, -.35), .2, (0, 1, 0)); s = XMLUnstructuredGridReader(FileName=[f"{R}/results/ch08/shaft.vtu"]); w = warp(s, 1., "m0")
    d = Show(w, v)
    for i in range(9): w.Vectors = ["POINTS", f"m{i}"]; color(d, f"a{i}", -1, 1, True, "Cool to Warm"); d.Ambient = .7; d.Diffuse = .35; shot(v, f"{OUTD}/shaft_{i}.png", size)
J = dict(c1=lambda: [draw(f"leaf{m}", "ch01/leaf", m, f"a{m}", 0, 1, (900, 620), (.13, 0, 0), (-.5, -1, .6), .1, .03) for m in (1, 2, 3)],
    c2=lambda: [draw(f"floor{m}", "ch02/floors", m, f"a{m}", 0, 1, (700, 1000), (.15, .1, .33), (-.45, -1, .35), .42, .06) for m in (1, 2, 3)],
    c4=lambda: [draw(f"plate{m}", "ch04/plate", m, f"z{m}", -1, 1, (900, 600), (.15, .1, 0), (-.6, -1, 1.1), .13, .03, "Cool to Warm", (1,)) for m in range(1, 9)],
    c5=lambda: [draw(f"mach{m}", "ch05/machine", m, f"a{m}", 0, 1, (800, 950), (.5, .4, .75), (-1, -1.25, .75), 1.05, .14) for m in (1, 2, 3, 4)],
    c8=shaft)
for k in sys.argv[1:] or J: J[k](); print(k, flush=True)
