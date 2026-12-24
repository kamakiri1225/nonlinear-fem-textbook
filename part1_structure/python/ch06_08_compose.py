"""ParaView の画像に、文字と色の目盛を書き足す（2章）"""
import numpy as np
from figstyle import *
FIG, PV = ROOT / "fig" / "ch06", ROOT / "results" / "ch06" / "_pv"


def bar(fig, rc, lo, hi, cmap, label, ticks):
    cax = fig.add_axes(rc)
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(lo, hi), cmap), cax=cax, orientation="horizontal", ticks=ticks)
    cb.set_label(label, fontsize=18)


def put(fig, rc, png, title=""):
    ax = fig.add_axes(rc); ax.imshow(Image.open(PV / png)); ax.axis("off"); ax.set_title(title, fontsize=20)


def roof(k):
    fig = plt.figure(figsize=(8, 6.1)); put(fig, [0, .2, 1, .72], f"roof_{k:02d}.png", f"屋根のたわみ（{20*k/12:.0f} 倍に拡大）")
    bar(fig, [.2, .15, .6, .035], -.3, .05, "viridis", "上下の変位", [-.3, -.2, -.1, 0])
    return fig


if __name__ == "__main__":
    fig = plt.figure(figsize=(8, 5.4))
    put(fig, [0, .25, .6, .62], "hole_all.png", "板の全体"); put(fig, [.6, .25, .4, .62], "hole_zoom.png", "穴のまわり")
    bar(fig, [.2, .17, .6, .038], 0, 300, "coolwarm", r"引張りの向きの応力 $\sigma_x$ [MPa]", [0, 100, 200, 300])
    save(fig, FIG / "P1_穴あき板の応力_FrontISTR.png")
    fig = plt.figure(figsize=(8, 4.9))
    put(fig, [0, .25, .5, .6], "plate_shell.png", "シェル 256 要素"); put(fig, [.5, .25, .5, .6], "plate_solid.png", "立体 3200 要素")
    bar(fig, [.2, .19, .6, .042], -.0675, 0, "viridis", "上下の変位 [mm]（変形は 250 倍）", [-.06, -.04, -.02, 0])
    save(fig, FIG / "P2_板のたわみ_シェルと立体.png")
    save(roof(12), FIG / "P3_屋根のたわみ_FrontISTR.png")
    save_gif(FIG / "P4_屋根のたわみ_FrontISTR.gif", [fig_image(roof(k)) for k in list(range(0, 13, 2)) + [12] * 3], 300, 80)
