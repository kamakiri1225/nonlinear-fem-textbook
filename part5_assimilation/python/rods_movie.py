"""ParaView の画像（results/{src}/rNNNN.png）に文字とグラフを足す。先に pv_rods.py を流しておく。
  python rods_movie.py <sample の oi/results フォルダ>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from figstyle import *
SRC = Path(sys.argv[1]); OUT = ROOT / "fig/story"
for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc"):
    if Path(p).exists(): B = p; font_manager.fontManager.addfont(p)
D = {k: np.loadtxt(SRC / k / "axial_temperature_history.csv", delimiter=",", skiprows=1) for k in ("truth", "model_only", "with_da")}
D = {k: np.vstack([[0] + [20] * 40, v]) for k, v in D.items()}; t = D["truth"][:, 0]; x = (np.arange(40) + .5) * 7.5
STY = {"truth": ("正解", "#222222", "-", 7), "model_only": ("計算だけ", BL, "-", 3), "with_da": ("データ同化あり", OR, "--", 3.5)}
font = lambda s: ImageFont.truetype(B, s)


def put(d, xy, s, size=25, c=(30, 30, 30), a="lm"): d.text(xy, s, font=font(size), fill=c, anchor=a)


def rods(im, d, y0, sec, marks, src="pv"):
    """800 px 幅にした 3 本の棒と、棒の名前、温度計の位置"""
    im.paste(Image.open(ROOT / f"results/{src}/r{sec:04d}.png").convert("RGB").resize((800, 300), Image.LANCZOS), (0, y0))
    for k, y, c in (("truth", 36, (30, 30, 30)), ("model_only", 129, (31, 95, 168)), ("with_da", 222, (217, 102, 31))): put(d, (78, y0 + y), STY[k][0], 25, c)
    if marks:
        for i in (4, 16):
            q = x[i] / 300; px, py = 76 + 650 * q, y0 + 260 - 36 * q; d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(44, 138, 87), outline="white", width=3)


def bar(im, d, x0, y0, w):
    c = (matplotlib.colormaps["turbo"](np.linspace(0, 1, w))[:, :3] * 255).astype(np.uint8); im.paste(Image.fromarray(np.repeat(c[None], 18, 0)), (x0, y0))
    for v in (20, 30, 40): put(d, (x0 + w * (v - 20) / 26, y0 + 34), str(v), 21, a="mm")
    put(d, (x0 + w + 10, y0 + 9), "℃", 23)


def profile(i):
    fig = plt.figure(figsize=(8, 3.9)); ax = fig.add_axes([.1, .2, .86, .77])
    for k, (n, c, ls, lw) in STY.items(): ax.plot(x, D[k][i, 1:], ls, color=c, lw=lw, label=n)
    ax.plot(x[[4, 16]], D["truth"][i, [5, 17]], "o", ms=13, color=GR, mec="w", mew=2, label="温度計の位置", zorder=6)
    ax.set(xlim=(0, 300), ylim=(18, 48), xticks=range(0, 301, 50), yticks=(20, 30, 40), xlabel="左端からの距離 [mm]", ylabel="温度 [℃]"); ax.legend(frameon=False, loc="upper right", fontsize=17, labelspacing=.25); return fig_image(fig)


def frame(sec):
    im = Image.new("RGB", (800, 770), "white"); d = ImageDraw.Draw(im); on = sec % 600 < 450; put(d, (20, 24), f"{sec:3d} 秒", 30); put(d, (170, 24), "左端を加熱中" if on else "加熱を停止", 28, (200, 60, 20) if on else (90, 90, 90)); bar(im, d, 560, 14, 180)
    rods(im, d, 62, sec, True, "pv_plain"); im.paste(profile(int(sec // 5)), (0, 375)); return im


ff = [frame(s) for s in (0, 60, 120, 180, 240, 300, 360, 420, 450, 510, 570, 600, 660, 720, 780, 840, 900)]; 
sheet = Image.new("RGB", (800, 1000), "white")                 # 棒の色を多めに残す色見本
for j, k in enumerate((3, 8, 16)): sheet.paste(ff[k].crop((60, 70, 740, 360)), (0, 290 * j))
sheet.paste(ff[16].crop((60, 380, 800, 500)), (0, 880)); pal = sheet.quantize(68, method=Image.Quantize.MEDIANCUT); cc = pal.getpalette(); cc = [255 if min(cc[i // 3 * 3:i // 3 * 3 + 3]) > 235 else v for i, v in enumerate(cc)]; pal.putpalette(cc); q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in ff]
q[0].save(OUT / "rods.gif", save_all=True, append_images=q[1:], loop=0, optimize=True, duration= [700] + [300] * 7 + [1300] + [300] * 7 + [3500]); print((OUT / "rods.gif").stat().st_size // 1024, "KB")
im = Image.new("RGB", (800, 430), "white"); d = ImageDraw.Draw(im); put(d, (20, 24), "加熱 450 秒後（OpenFOAM の計算）", 27); rods(im, d, 60, 450, True); bar(im, d, 250, 378, 300); d.ellipse([610, 384, 628, 402], fill=(44, 138, 87)); put(d, (638, 393), "温度計の位置", 24, (44, 138, 87)); im.save(OUT / "rods_450.png")

plt.rcParams.update({"font.size": 19, "axes.labelsize": 19}); fig, axs = plt.subplots(2, 1, figsize=(8, 8.6), layout="constrained", sharex=True)
for ax, n, ti in zip(axs, (16, 28), ("温度計を付けた場所（左端から 124 mm）", "温度計のない場所（左端から 214 mm）")):
    for a, b in ((0, 450), (600, 900)): ax.axvspan(a, b, color="#fdebd8", lw=0)
    for k, (s, c, ls, lw) in STY.items(): ax.plot(t, D[k][:, n + 1], ls, color=c, lw=lw, label=s)
    ax.set(xlim=(0, 900), ylim=(19, 35), xticks=range(0, 901, 150), yticks=range(20, 36, 5), ylabel="温度 [℃]"); ax.set_title(ti, loc="left", weight="bold", size=20)
axs[0].legend(frameon=False, loc="upper left", fontsize=18); axs[1].set_xlabel("時刻 [秒]　（色付きの時間は加熱中）"); save(fig, OUT / "history.png")
for k in ("model_only", "with_da"):
    e = D[k][:, 1:] - D["truth"][:, 1:]; w = t >= 600; print(k, "600–900 s 全体 RMSE", np.sqrt((e[w]**2).mean()).round(3), "214 mm", np.sqrt((e[w, 28]**2).mean()).round(3), "274 mm", np.sqrt((e[w, 36]**2).mean()).round(3), "900 s", D[k][-1, [5, 17, 29, 37]].round(2))
