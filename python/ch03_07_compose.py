"""ParaView の画像に、文字と色の目盛を書き足す（3章）"""
import json
import numpy as np
from figstyle import *
FIG, RES = ROOT / "fig" / "ch03", ROOT / "results" / "ch03"
PV, F = RES / "_pv", json.loads((RES / "compare.json").read_text())["eigen3d"]


def put(fig, rc, png, title=""):
    ax = fig.add_axes(rc); ax.imshow(Image.open(PV / png)); ax.axis("off"); ax.set_title(title, fontsize=17)


def modes(k):
    fig = plt.figure(figsize=(8, 6.4))
    for i, (n, t) in enumerate(zip((1, 2, 3, 4), ("上下の曲げ", "横の曲げ", "上下の曲げ（2 次）", "ねじり"))):
        put(fig, [.5*(i % 2), .5 - .5*(i // 2), .5, .43], f"mode{n}_{k}.png", f"{n} 次  {F[n-1]:.0f} Hz  {t}")
    return fig


def nl(k):
    fig = plt.figure(figsize=(8, 4.6)); put(fig, [0, .27, 1, .62], f"nl_{k:03d}.png", f"{k*.01:.2f} ms（変形は 3 倍に拡大）")
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(-2, 2), "coolwarm"), cax=fig.add_axes([.2, .2, .6, .045]), orientation="horizontal", ticks=[-2, -1, 0, 1, 2])
    cb.set_label("上下の変位 [mm]", fontsize=18)
    return fig


if __name__ == "__main__":
    save(modes("max"), FIG / "P1_固有モード_FrontISTR.png")
    save_gif(FIG / "P2_固有モード_FrontISTR.gif", [fig_image(modes(f"{k:02d}")) for k in (0, 1, 3, 5, 6, 7, 9, 11)], 130, 32)
    save_gif(FIG / "P3_大変形の時刻歴_FrontISTR.gif", [fig_image(nl(k)) for k in range(0, 151, 5)], 110, 40)
