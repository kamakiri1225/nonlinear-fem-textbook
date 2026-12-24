"""ParaView の画像に、文字と色の目盛を書き足す（8章）"""
import numpy as np
from figstyle import *
FIG, PV = ROOT / "fig" / "ch05", ROOT / "results" / "ch05" / "_pv"
BG, CO, AR = (10000, [0, 2500, 5000, 7500, 10000]), (5000, [0, 1000, 2000, 3000, 4000, 5000]), (1500, [0, 500, 1000, 1500])


def bar(fig, rect, sp):
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(0, sp[0]), "viridis"), cax=fig.add_axes(rect), orientation="horizontal", ticks=sp[1]); cb.set_label("ミーゼス応力 [MPa]", fontsize=18)


def pic(fig, rect, png, title):
    ax = fig.add_axes(rect); ax.imshow(Image.open(PV / png).convert("RGB")); ax.axis("off"); ax.set_title(title, fontsize=19)


fig = plt.figure(figsize=(8, 8.6))
for i, (k, t) in enumerate(((0, "力なし"), (2, "PL²/EI = 1"), (6, "PL²/EI = 3"), (20, "PL²/EI = 10"))): pic(fig, [.02 + .49 * (i % 2), .57 - .41 * (i // 2), .47, .38], f"big_{k:02d}.png", t)
bar(fig, [.15, .105, .7, .025], BG); save(fig, FIG / "P1_大たわみ_FrontISTR.png")
fr = []
for k in (0, 10, 18, 19, 20, 21, 22, 23, 24, 26, 26):
    fig = plt.figure(figsize=(8, 7.4)); pic(fig, [.02, .22, .96, .68], f"col_{k:02d}.png", f"押す力 {k*5} %（座屈荷重を 100 %）"); bar(fig, [.15, .14, .7, .03], CO); fr.append(fig_image(fig))
save_gif(FIG / "P2_柱の座屈_FrontISTR.gif", fr, 500, 80)
fig = plt.figure(figsize=(8, 11.4))
for i, (k, t) in enumerate(((0, "押す前"), (6, "3 mm 下げた"), (18, "9 mm 下げた"), (36, "18 mm 下げた"))): pic(fig, [.02, .765 - .21 * i, .96, .185], f"arch_{k:02d}.png", t)
bar(fig, [.15, .075, .7, .02], AR); save(fig, FIG / "P3_アーチ_FrontISTR.png")
fr, d = [], np.load(ROOT / "results" / "ch05" / "calc.npz")["arch"]
for k in [*range(0, 37, 3), 36]:
    fig = plt.figure(figsize=(8, 4.9)); pic(fig, [.02, .33, .96, .53], f"arch_{k:02d}.png", f"頂点を {k*.5:.1f} mm 下げる：力 {d[k-1, 1] if k else 0:.0f} N"); bar(fig, [.15, .21, .7, .04], AR); fr.append(fig_image(fig))
save_gif(FIG / "P4_アーチの飛び移り_FrontISTR.gif", fr, 450, 100)
