"""ParaView の画像に、文字と色の目盛を書き足す（4章）"""
from figstyle import *
FIG, PV = ROOT / "fig" / "ch04", ROOT / "results" / "ch04" / "_pv"


def panel(fig, y, h, png, title, lo, hi, cm, label, ticks):
    ax = fig.add_axes([.02, y + .28*h, .96, .62*h]); ax.imshow(Image.open(PV / png)); ax.axis("off"); ax.set_title(title, fontsize=20)
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(lo, hi), cm), cax=fig.add_axes([.2, y + .21*h, .6, .035*h]), orientation="horizontal", ticks=ticks); cb.set_label(label, fontsize=18)


def pz(k):
    fig = plt.figure(figsize=(8, 5.9)); panel(fig, 0, 1, f"peeq_{k:02d}.png", f"引張り応力 {k*10} MPa", 0, .5, "viridis", "相当塑性ひずみ [%]", [0, .1, .2, .3, .4, .5]); return fig


save(pz(15), FIG / "P1_塑性域_FrontISTR.png")
fig = plt.figure(figsize=(8, 11.8))
panel(fig, .5, .5, "sxx_15.png", "150 MPa で引っ張ったとき", -250, 250, "coolwarm", "引張り方向の応力 [MPa]", [-250, -125, 0, 125, 250])
panel(fig, 0, .5, "sxx_31.png", "力を抜いたあと（残留応力）", -250, 250, "coolwarm", "引張り方向の応力 [MPa]", [-250, -125, 0, 125, 250])
save(fig, FIG / "P2_残留応力_FrontISTR.png")
save_gif(FIG / "P3_塑性域の広がり_FrontISTR.gif", [fig_image(pz(k)) for k in list(range(6, 16)) + [15, 15]], 350, 240)
