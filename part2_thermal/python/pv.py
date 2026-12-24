"""ParaView で結果を描く（文字なし）。文字と色の見本は compose.py で足す。
  pvbatch pv.py    先に chNN_01_calc.py を流しておく"""
from pv_common import *
import os, sys
OUTD = R + "/results/pv"; os.makedirs(OUTD, exist_ok=True)
INF, COOL = "Turbo", "Cool to Warm"          # 温度はレインボー（Turbo）、プラスマイナスは青と赤


def draw(name, vtu, arr, lo, hi, size, focal, dirc, scale, preset=INF, warp_=0, ghost=False, up=(0, 0, 1), edges=True, mirror=()):
    v = view(size, focal, [f + d for f, d in zip(focal, dirc)], scale, up); s = XMLUnstructuredGridReader(FileName=[f"{R}/results/{vtu}.vtu"])
    for p in mirror:
        q = Transform(Input=s); q.Transform = 'Transform'; q.Transform.Scale = [-1 if p[0] == a else 1 for a in "XYZ"]; s = AppendDatasets(Input=[s, q])      # 対称な形の残りを写す
    if ghost:
        g = Show(FeatureEdges(Input=ExtractSurface(Input=s)), v); g.ColorArrayName = [None, ""]; g.AmbientColor = g.DiffuseColor = [.45, .45, .45]; g.LineWidth = 2      # 元の形の線
    d = Show(warp(s, warp_) if warp_ else s, v); color(d, arr, lo, hi, edges, preset); d.Ambient = .75; d.Diffuse = .3
    shot(v, f"{OUTD}/{name}.png", size); Delete(v)


J = dict(
    c1=lambda: draw("fin", "ch01/fin", "T", 20, 100, (1500, 620), (.15, .005, .005), (-.35, -1, .7), .075),
    c2=lambda: [draw(n, "ch02/" + f, "T", 55, 87, (1100, 900), (0, .012, 0), (.55, .5, 1), .038, up=(0, 1, 0), mirror=("X Min", "Z Min"), edges=False) for n, f in (("sink_al", "003"), ("sink_st", "004"))],
    c4=lambda: [draw(f"cool_{i}", f"ch04/cool_{i}", "T", 20, 800, (1100, 700), (0, 0, 0), (-.6, -1, .8), .1, mirror=("X Min", "Y Min", "Z Min"), edges=False) for i in (0, 1, 5, 10, 30)],
    c5=lambda: draw("bimetal", "ch05/bimetal", "uz", 0, 3.2, (1500, 760), (.05, .005, .008), (-.45, -1, .45), .032, warp_=5, ghost=True),
    c6=lambda: [draw(f"pipe_{n}_{a}", f"ch06/{n}", a, *r, (900, 900), (.04, .04, .004), (.5, .3, 1.2), .052, p, up=(0, 1, 0)) for n in ("peak", "end") for a, r, p in (("T", (20, 300), INF), ("hoop", (-400, 400), COOL))],
    c7=lambda: [draw("machine", "ch07/steady", "T", 20, 35, (1200, 1200), (.5, .4, .72), (-1, -1.25, .75), 1.02, warp_=4000, ghost=True),
                draw("sens", "ch07/sens", "Sz", -1.5, 1.5, (1200, 1200), (.5, .4, .72), (-1, -1.25, .75), .98, COOL)] + [draw(f"map_{a}", "ch07/contrib", a, *r, (900, 1000), (.5, .4, .72), (-1, -1.25, .75), .98, p) for a, r, p in (("dT", (0, 15), INF), ("Sz", (-1.5, 1.5), COOL), ("W", (-6, 6), COOL))] +
               [draw(f"warm_{i}", f"ch07/warm_{i}", "T", 20, 35, (900, 900), (.5, .4, .72), (-1, -1.25, .75), 1.02, warp_=4000, ghost=True) for i in range(9)])
for k in sys.argv[1:] or J:
    J[k](); print(k, flush=True)
