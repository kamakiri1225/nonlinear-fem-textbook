"""ParaView の画像に、文字と色の目盛を書き足す（7章）"""
from figstyle import *
FIG, PV = ROOT / "fig" / "ch07", ROOT / "results" / "ch07" / "_pv"
PL, PD = (0, 12, "viridis", "引っ張る向きの真応力 [MPa]", [0, 3, 6, 9, 12]), (0, 1.5, "viridis", "圧力 [MPa]", [0, .5, 1, 1.5])


def panel(fig, y, h, png, title, sp, bar=True):
    lo, hi, cm, label, ticks = sp
    im = Image.open(PV / png).convert("RGB"); w, q = im.size
    ax = fig.add_axes([.02, y + (.24 if bar else .03) * h, .96, (.66 if bar else .85) * h]); ax.imshow(im); ax.axis("off"); ax.set_title(title, fontsize=20)
    if bar:
        cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(lo, hi), cm), cax=fig.add_axes([.2, y + .18*h, .6, .035*h]), orientation="horizontal", ticks=ticks); cb.set_label(label, fontsize=18)


def one(png, title, sp, h):
    fig = plt.figure(figsize=(8, h)); panel(fig, 0, 1, png, title, sp); return fig


fig = plt.figure(figsize=(8, 10.4)); panel(fig, .56, .44, "plate_000.png", "引っ張る前", PL, False); panel(fig, 0, .56, "plate_100.png", "2 倍の長さまで引っ張ったとき", PL); save(fig, FIG / "P1_穴あきゴム板_FrontISTR.png")
F = [fig_image(one(f"plate_{k:03d}.png", f"伸び {k} %", PL, 5.8)) for k in [*range(0, 101, 10), 100]]; save_gif(FIG / "P2_穴あきゴム板_FrontISTR.gif", F, 350, 80)
fig = plt.figure(figsize=(8, 11.6)); panel(fig, .54, .46, "pad_full_10.png", "ふつうの要素", PD, False); panel(fig, 0, .55, "pad_fbar_10.png", "F-bar 要素", PD); save(fig, FIG / "P3_ゴムブロック_FrontISTR.png")
