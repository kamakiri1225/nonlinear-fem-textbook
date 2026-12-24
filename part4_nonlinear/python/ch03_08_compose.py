"""ParaView の画像に、文字と色の目盛を書き足す（6章）"""
from figstyle import *
FIG, PV = ROOT / "fig" / "ch03", ROOT / "results" / "ch03" / "_pv"
RING, HZ, SL = (0, 250, "viridis", "周方向の応力 [MPa]", [0, 50, 100, 150, 200, 250]), (0, 1200, "viridis", "ミーゼス応力 [MPa]", [0, 300, 600, 720, 1200]), (-30, 30, "coolwarm", "せん断応力 [MPa]", [-30, -15, 0, 15, 30])


def panel(fig, y, h, png, title, sp, bar=True):
    lo, hi, cm, label, ticks = sp
    ax = fig.add_axes([.02, y + (.24 if bar else .03) * h, .96, (.66 if bar else .85) * h]); ax.imshow(Image.open(PV / png)); ax.axis("off"); ax.set_title(title, fontsize=20)
    if bar:
        cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(lo, hi), cm), cax=fig.add_axes([.2, y + .18*h, .6, .035*h]), orientation="horizontal", ticks=ticks); cb.set_label(label, fontsize=18)


def one(png, title, sp, h):
    fig = plt.figure(figsize=(8, h)); panel(fig, 0, 1, png, title, sp); return fig


fig = plt.figure(figsize=(8, 12)); panel(fig, .53, .47, "ring_01.png", "内圧 10 MPa：すき間がある", RING, False); panel(fig, 0, .54, "ring_10.png", "内圧 100 MPa：押し合う", RING); save(fig, FIG / "P1_二重円筒_FrontISTR.png")
save_gif(FIG / "P2_二重円筒_FrontISTR.gif", [fig_image(one(f"ring_{k:02d}.png", f"内圧 {k*10} MPa", RING, 7)) for k in [*range(1, 11), 10]], 500, 80)
fig = plt.figure(figsize=(8, 12)); panel(fig, .53, .47, "whole.png", "全体", HZ, False); panel(fig, 0, .54, "hertz_10.png", "当たる場所の拡大", HZ); save(fig, FIG / "P3_ヘルツ接触_FrontISTR.png")
fig = plt.figure(figsize=(8, 10.4)); panel(fig, .54, .46, "slide_01.png", "押しつけただけ", SL, False); panel(fig, 0, .55, "slide_31.png", "横に 6 µm 動かした", SL); save(fig, FIG / "P4_摩擦_FrontISTR.png")
F = [fig_image(one(f"slide_{k:02d}.png", f"横に {(k-1)*.2:.1f} µm 動かす", SL, 6), 90) for k in [1, 7, 13, 19, 25, 31, 31]]
w, h = F[0].size; sheet = Image.new("RGB", (w, 2 * h + 256 * 2)); sheet.paste(F[0], (0, 0)); sheet.paste(F[-1], (0, h))                     # 濃い赤が残るように、色の目盛も見本に入れる
for i in range(256): sheet.paste(tuple(int(255 * c) for c in plt.cm.coolwarm(i)[:3]), (0, 2 * h + 2 * i, w, 2 * h + 2 * i + 2))
pal = sheet.quantize(200, method=Image.Quantize.MAXCOVERAGE); q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in F]; f = FIG / "P5_摩擦_FrontISTR.gif"
q[0].save(f, save_all=True, append_images=q[1:], duration=600, loop=0, optimize=True); print(f.name, f.stat().st_size // 1024, "KB")
