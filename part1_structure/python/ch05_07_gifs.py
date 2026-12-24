"""第5章の説明アニメーション（matplotlib。ParaView の図ではない）"""
import io
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import ch05_06_figs as base          # フォントと色の設定を使い回す
import fem2d as fe

FIG, BL, OR, GR, GY = base.FIG, base.BL, base.OR, base.GR, base.GY


def to_palette(frames, n):
    """全コマ共通の色を決める（白と強調色が必ず残るように、色見本を混ぜる）"""
    w, h = frames[0].size
    pick = [frames[0], frames[len(frames) // 2], frames[-1]]
    sheet = Image.new("RGB", (w, h * 3 + 200), "white")
    for i, f in enumerate(pick):
        sheet.paste(f, (0, h * i))
    for i, c in enumerate((BL, OR, GR, GY, "#cfe0f3")):
        sheet.paste(c, (i * w // 6, h * 3, (i + 1) * w // 6, h * 3 + 200))
    pal = sheet.quantize(n)
    return [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]


def gif(name, draw, frames, size, ms, colors=64):
    out = []
    for fr in frames:
        fig = plt.figure(figsize=size, layout="constrained"); draw(fig, fr)
        b = io.BytesIO(); fig.savefig(b, dpi=100, facecolor="w"); plt.close(fig)
        out.append(Image.open(b).convert("RGB"))
    out = to_palette(out, colors)
    out[0].save(FIG / name, save_all=True, append_images=out[1:], duration=ms, loop=0, optimize=True)
    print(name, (FIG / name).stat().st_size // 1024, "KB", len(out), "コマ")


# A1 形状関数：1つの節点だけを 0→1→0 と持ち上げる
g = np.linspace(-1, 1, 9); XI, ETA = np.meshgrid(g, g)


def draw_shape(fig, fr):
    node, h = fr
    ax = fig.add_subplot(projection="3d")
    N = .25 * (1 + fe.XI_NODE[node] * XI) * (1 + fe.ETA_NODE[node] * ETA)
    ax.plot_surface(XI, ETA, N * h, cmap="viridis", vmin=0, vmax=1, edgecolor="#335", lw=.5, antialiased=False)
    ax.plot(np.r_[fe.XI_NODE, -1], np.r_[fe.ETA_NODE, -1], np.zeros(5), color="k", lw=2)
    for i in range(4):
        ax.text(fe.XI_NODE[i] * 1.3, fe.ETA_NODE[i] * 1.3, .04, str(i + 1), fontsize=26, ha="center", zorder=99,
                color=OR if i == node else "k")
    ax.plot([fe.XI_NODE[node]], [fe.ETA_NODE[node]], [h], "o", ms=16, color=OR, zorder=99)
    ax.set(zlim=(0, 1), xticks=[-1, 0, 1], yticks=[-1, 0, 1], zticks=[0, .5, 1])
    ax.set_xlabel(r"$\xi$", labelpad=10, fontsize=22); ax.set_ylabel(r"$\eta$", labelpad=10, fontsize=22)
    ax.view_init(28, -60)
    fig.suptitle(f"節点{node + 1}だけを動かしたときの形 $N_{node + 1}$", fontsize=22)


hs = [0, .5, 1, 1]
if __name__ == "__main__":
    gif("A1_形状関数.gif", draw_shape, [(n, h) for n in range(4) for h in hs], (8, 5.6), 400)

# A2 要素剛性を全体へ足し込む（3×2要素）
nodes, elems = fe.rect_mesh(3, 2, 3, 2)


def draw_asm(fig, n):
    fig.set_layout_engine(None)
    a, b = fig.add_axes([.01, .2, .42, .6]), fig.add_axes([.5, .19, .48, .69])
    K = np.zeros((24, 24))      # 何個の要素が足し込んだかを数える
    for conn in elems[:n]:
        d = fe.element_dofs(conn); K[np.ix_(d, d)] += 1
    for i, c in enumerate(elems):
        col = OR if i == n - 1 else ("#cfe0f3" if i < n else "w")
        a.add_patch(plt.Polygon(nodes[c], fc=col, ec=BL, lw=2.5)); a.text(*nodes[c].mean(0), str(i + 1), ha="center", va="center", fontsize=22)
    a.set(xlim=(-.1, 3.1), ylim=(-.1, 2.1), aspect="equal", title=f"要素{n}まで足した" if n else "はじめ"); a.axis("off")
    b.imshow(K, cmap="Blues", vmin=0, vmax=4)
    if n:
        for i in elems[n - 1]:
            for j in elems[n - 1]:
                b.add_patch(plt.Rectangle((2 * j - .5, 2 * i - .5), 2, 2, fc=OR, ec="w", lw=.5))
    b.set(title="全体剛性行列 K", xticks=[0, 11, 23], yticks=[0, 11, 23]); b.set_xticklabels([1, 12, 24]); b.set_yticklabels([1, 12, 24])
    b.set_xlabel("自由度の番号"); b.spines[:].set_visible(True)


if __name__ == "__main__":
    gif("A2_剛性行列の組み立て.gif", draw_asm, list(range(7)) + [6], (8, 5.2), 900)

# A3 力を増やすと、積分点の応力がどう育つか（1要素の引張り）
xy = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], float); uf = np.array([[0, 0], [.01, 0], [.01, -.003], [0, -.003]])


def draw_flow(fig, s):
    a, b = fig.subplots(1, 2)
    p = xy + uf * s * 200
    a.add_patch(plt.Polygon(xy, fc="none", ec=GY, ls="--", lw=2)); a.add_patch(plt.Polygon(p, fc="#cfe0f3", ec=BL, lw=3))
    for x, y, _ in fe.gauss_points(2):
        a.plot(*(fe.shape(x, y)[0] @ p), "o", ms=12, color=OR)
    for q in p[1:3]:
        if s > 0: base.arrow(a, q, q + [3 * s, 0], "k")
    a.set(xlim=(-1, 15.5), ylim=(-2, 12), aspect="equal", title="変形（200倍）"); a.axis("off")
    b.plot([0, .1], [0, 205], color="#cccccc"); b.plot([0, .1 * s], [0, 205 * s], color=OR); b.plot(.1 * s, 205 * s, "o", ms=14, color=OR)
    b.set(xlim=(0, .115), ylim=(0, 235), xlabel=r"ひずみ $\varepsilon_x$ [%]", ylabel=r"応力 $\sigma_x$ [MPa]", title=f"{205 * s:.0f} MPa", xticks=[0, .05, .1])


if __name__ == "__main__":
    gif("A3_引張りと応力.gif", draw_flow, list(np.linspace(0, 1, 11)) + [1, 1, 1], (8, 4.6), 180)
