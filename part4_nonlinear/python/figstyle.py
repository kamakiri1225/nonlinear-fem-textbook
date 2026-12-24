"""図の共通設定（第1部 第6章から使う）：フォント、色、矢印、GIF"""
import io
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image

for p in ("/mnt/c/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/meiryo.ttc"):
    if Path(p).exists():
        font_manager.fontManager.addfont(p)
plt.rcParams.update({"font.family": "Meiryo", "font.size": 18, "axes.titlesize": 20, "axes.labelsize": 19,
                     "legend.fontsize": 17, "mathtext.fontset": "cm", "axes.spines.top": False,
                     "axes.spines.right": False, "lines.linewidth": 3})
ROOT = Path(__file__).resolve().parents[1]
BL, OR, GR, GY, LB = "#1f5fa8", "#d9661f", "#2c8a57", "#777777", "#cfe0f3"


def save(fig, path):
    fig.savefig(path, dpi=200, facecolor="w")
    plt.close(fig)


def arrow(ax, a, b, c=OR, lw=3.5):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, mutation_scale=24, shrinkA=0, shrinkB=0))


def to_palette(frames, n):
    """全コマ共通の色を決める（白と強調色が残るように、色見本を混ぜる）"""
    w, h = frames[0].size
    pick = [frames[0], frames[len(frames) // 2], frames[-1]]
    sheet = Image.new("RGB", (w, h * 3 + 200), "white")
    for i, f in enumerate(pick):
        sheet.paste(f, (0, h * i))
    for i, c in enumerate((BL, OR, GR, GY, LB)):
        sheet.paste(c, (i * w // 6, h * 3, (i + 1) * w // 6, h * 3 + 200))
    pal = sheet.quantize(n)
    c = pal.getpalette()                       # ほぼ白の色は、真っ白に直す
    for i in range(0, len(c), 3):
        if min(c[i:i + 3]) > 243:
            c[i:i + 3] = [255] * 3
    pal.putpalette(c)
    return [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]


def save_gif(path, images, ms, colors=64):
    q = to_palette(images, colors)
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True)
    print(Path(path).name, Path(path).stat().st_size // 1024, "KB", len(q), "コマ")


def fig_image(fig, dpi=100):
    b = io.BytesIO(); fig.savefig(b, dpi=dpi, facecolor="w"); plt.close(fig)
    return Image.open(b).convert("RGB")


def gif(path, draw, frames, size, ms, colors=64):
    out = []
    for fr in frames:
        fig = plt.figure(figsize=size, layout="constrained"); draw(fig, fr); out.append(fig_image(fig))
    save_gif(path, out, ms, colors)


def compliance3(fq, curves, path):
    """コンプライアンスを普通の目盛りで描く（全体、0 Hz 側、谷のまわり）。curves = [(値 [mm/N], 色, 太さ, 線, 名前)]"""
    fig, axs = plt.subplots(3, 1, figsize=(8, 13), layout="constrained")
    for ax, (t, x, y) in zip(axs, (("全体", (0, 8000), (0, 500)), ("0 Hz 側の拡大", (0, 400), (20, 36)), ("谷（反共振）のまわりの拡大", (1000, 3000), (0, 25)))):
        for h, c, lw, ls, lab in curves:
            ax.plot(fq, h * 1e6, ls, color=c, lw=lw, label=lab)
        ax.set(title=t, xlim=x, ylim=y, ylabel="変位/力 [nm/N]")
    axs[-1].set_xlabel("力の振動数 [Hz]"); fig.get_layout_engine().set(hspace=0.06)
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncols=3, frameon=False, borderaxespad=0, columnspacing=1.0, handlelength=1.5)
    save(fig, path)
