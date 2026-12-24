"""ParaView の画像に題と色の見本を足す。  python3 vib_compose.py"""
from figstyle import *
import numpy as np
PV = ROOT / "results/pv"
def sheet(rows, bar, size, k=None, note=None):
    """rows = [[(画像, 題), ...], ...]。k を渡すと、その番号のコマ"""
    fig = plt.figure(figsize=size, layout="constrained"); g = fig.add_gridspec(len(rows) + 1, len(rows[0]), height_ratios=[14] * len(rows) + [.8])
    for r, row in enumerate(rows):
        for c, (f, t) in enumerate(row):
            ax = fig.add_subplot(g[r, c]); ax.imshow(plt.imread(PV / f"{f}_{0 if k is None else k}.png")); ax.axis("off"); ax.set_title(t, fontsize=22)
    cax = fig.add_subplot(g[-1, :]); b = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(bar[1], bar[2]), bar[0]), cax=cax, orientation="horizontal"); b.set_label(bar[3], fontsize=20); b.ax.tick_params(labelsize=18); cax.set_box_aspect(.045); return fig
def anim(ch, name, row, bar, size, colors=48): F = [fig_image(sheet([row], bar, size, k), 72) for k in range(5)]; save_gif(ROOT / f"fig/ch{ch:02d}/{name}.gif", [F[i] for i in (2, 3, 4, 3, 2, 1, 0, 1)], 110, colors)
T = ("turbo", 0, 1, "動きの大きさ（いちばん大きい所を 1）")
anim(1, "P1_板ばねのモード", [("leaf1", "1 次 16.0 Hz"), ("leaf2", "2 次 108 Hz"), ("leaf3", "3 次 127 Hz")], T, (12, 4.4))
anim(2, "P1_3階の模型のモード", [("floor1", "1 次 11.6 Hz"), ("floor2", "2 次 32.6 Hz"), ("floor3", "3 次 47.3 Hz")], T, (11, 6.6))
n = (540, 580, 1236, 1337, 1539, 1788, 2267, 2588); save(sheet([[(f"plate{i + 1 + 4 * r}", f"{i + 1 + 4 * r} 番 {n[i + 4 * r]} Hz") for i in range(4)] for r in range(2)], ("coolwarm", -1, 1, "上下の動き（赤は上、青は下）"), (15, 7.4)), ROOT / "fig/ch04/P1_板のモード.png")
anim(5, "P1_工作機械のモード", [("mach1", "1 次 90 Hz"), ("mach2", "2 次 119 Hz"), ("mach3", "3 次 246 Hz"), ("mach4", "4 次 357 Hz")], T, (13.5, 5.6), 40)
