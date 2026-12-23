"""ParaView の画像に、文字と色の目盛を書き足して、図と GIF に仕上げる"""
from pathlib import Path
from PIL import Image
import matplotlib.pyplot as plt
import ch01_06_figs as base
from ch01_07_gifs import to_palette

PV = base.RES / "_pv"


def compose(panels, size, bar_y, rects, notes=()):
    """panels: (画像, 見出し)、rects: 図の中での置き場所"""
    fig = plt.figure(figsize=size)
    for (png, title), rc in zip(panels, rects):
        ax = fig.add_axes(rc); ax.imshow(Image.open(PV / png)); ax.axis("off")
        ax.set_title(title, loc="left", fontsize=20)
    for x, y, s in notes:
        fig.text(x, y, s, fontsize=18)
    cax = fig.add_axes([.2, bar_y, .6, .035 * 5 / size[1]])
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(-60, 60), "coolwarm"), cax=cax,
                      orientation="horizontal", ticks=[-60, -30, 0, 30, 60])
    cb.set_label(r"曲げ応力 $\sigma_x$ [MPa]（変形は50倍）", fontsize=18)
    return fig


f = compose([("2d_py.png", "Python（この章のプログラム）"), ("2d_fi.png", "FrontISTR")],
            (8, 6), .16, [[0, .58, 1, .33], [0, .21, 1, .33]])
base.save(f, "P1_PythonとFrontISTRの応力.png")

RC = [[0, .2, 1, .72]]


def solid(t):
    return compose([(f"3d_{t:02d}.png", f"右の面を下へ {10 * t} N")], (8, 5.5), .17, RC,
                   [(.02, .3, "左の面を固定")])


base.save(solid(10), "P2_立体の片持ちはり_FrontISTR.png")
ims = []
for t in range(11):
    fig = solid(t); fig.savefig(PV / "tmp.png", dpi=100, facecolor="w"); plt.close(fig)
    ims.append(Image.open(PV / "tmp.png").convert("RGB"))
q = to_palette(ims + [ims[-1]] * 4, 128)
out = base.FIG / "P3_力を増やす_FrontISTR.gif"
q[0].save(out, save_all=True, append_images=q[1:], duration=200, loop=0, optimize=True)
print(out.stat().st_size // 1024, "KB")
