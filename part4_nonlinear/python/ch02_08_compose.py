"""ParaView の画像に、文字と色の目盛を書き足す（5章）"""
from figstyle import *
FIG, PV = ROOT / "fig" / "ch02", ROOT / "results" / "ch02" / "_pv"


def panel(fig, y, h, png, title, lo, hi, cm, label, ticks):
    ax = fig.add_axes([.02, y + .3*h, .96, .6*h]); ax.imshow(Image.open(PV / png)); ax.axis("off"); ax.set_title(title, fontsize=20)
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(lo, hi), cm), cax=fig.add_axes([.2, y + .23*h, .6, .035*h]), orientation="horizontal", ticks=ticks); cb.set_label(label, fontsize=18)


BENDT, CYLT = [-250, -125, 0, 125, 250], [30, 40, 50, 60, 70, 80]
fig = plt.figure(figsize=(8, 10.4))
panel(fig, .5, .5, "bend_28.png", "曲げているとき", -250, 250, "coolwarm", "長さ方向の応力 [MPa]", BENDT)
panel(fig, 0, .5, "bend_34.png", "力を抜いたあと", -250, 250, "coolwarm", "長さ方向の応力 [MPa]", BENDT); save(fig, FIG / "P1_曲げと残留応力_FrontISTR.png")


def bend(k):
    fig = plt.figure(figsize=(8, 5.2)); panel(fig, 0, 1, f"bend_{k:02d}.png", "曲げる" if k < 29 else "力を抜く", -250, 250, "coolwarm", "長さ方向の応力 [MPa]", BENDT); return fig


def cyl(k, t):
    fig = plt.figure(figsize=(8, 6.4)); panel(fig, 0, 1, f"cyl_{k:02d}.png", f"{t:.0f} 時間", 30, 85, "viridis", "周方向の応力 [MPa]", CYLT); return fig


save_gif(FIG / "P2_曲げと戻り_FrontISTR.gif", [fig_image(bend(k)) for k in [*range(4, 29, 6), 28, 30, 32, 34, 34]], 400, 72)
import numpy as np
T = np.r_[0, np.cumsum(np.repeat([5., 45, 100], [20, 20, 30]))]
K = (1, 2, 4, 9, 17, 23, 31, 41, 71)
save_gif(FIG / "P3_円筒のクリープ_FrontISTR.gif", [fig_image(cyl(k, T[k - 1])) for k in K + (71,)], 450, 110)
fig = plt.figure(figsize=(8, 12.4))
for y, k in ((.5, 1), (0, 71)): panel(fig, y, .5, f"cyl_{k:02d}.png", f"{T[k-1]:.0f} 時間", 30, 85, "viridis", "周方向の応力 [MPa]", CYLT)
save(fig, FIG / "P4_円筒のクリープ_FrontISTR.png")
