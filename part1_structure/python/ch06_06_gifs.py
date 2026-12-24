"""第6章の説明アニメーション（matplotlib。ParaView の図ではない）"""
import numpy as np
from figstyle import *
FIG = ROOT / "fig" / "ch06"


def bend(fig, k):
    """曲げると、表は縮み、裏は伸びる"""
    a, b = fig.subplots(1, 2, width_ratios=[2.1, 1])
    s = np.linspace(-5, 5, 80); c = k * .11 + 1e-9; h = .9
    F = lambda s, z: ((1/c - z) * np.sin(c*s), 1/c - (1/c - z) * np.cos(c*s))
    for z, col in ((h, OR), (0, "k"), (-h, BL)):
        a.plot(*F(s, z), color=col, lw=5 if z else 2, ls="-" if z else ":")
    for q in np.linspace(-5, 5, 9): a.plot(*F(np.array([q, q]), np.array([-h, h])), color=GY, lw=2.5)
    a.text(0, 1.5, "表：縮む", color=OR, ha="center", fontsize=20); a.text(0, -2.0, "裏：伸びる", color=BL, ha="center", fontsize=20)
    a.set(xlim=(-5.8, 5.8), ylim=(-2.6, 4.4), aspect="equal", title="板の断面"); a.axis("off")
    b.plot([.0, 0], [-1, 1], color="k", lw=2); b.plot([k, -k], [-1, 1], color=GR)
    b.plot(-k, 1, "o", ms=13, color=OR); b.plot(k, -1, "o", ms=13, color=BL)
    b.set(xlim=(-1.2, 1.2), ylim=(-1.15, 1.15), xticks=[0], yticks=[-1, 0, 1], title="ひずみ"); b.set_yticklabels(["裏", "中央", "表"])


def dof(fig, fr):
    """1 節点の 6 自由度"""
    i, v = fr
    ax = fig.add_subplot(projection="3d")
    g = np.linspace(-1, 1, 9); X, Y = np.meshgrid(g, g); N = (1 + X) * (1 + Y) / 4      # 右奥の節点
    d = np.zeros((3,) + X.shape); names = ["x へ移動", "y へ移動", "z へ移動", "x 軸まわりの回転", "y 軸まわりの回転", "z 軸まわりの回転"]
    if i < 3: d[i] = .6 * v * N
    t = 1.1 * v * np.eye(3)[i - 3] if i >= 3 else np.zeros(3)
    for z, col in ((.22, "#a9c8ea"), (-.22, LB)):
        ax.plot_surface(X + d[0] + N*z*t[1], Y + d[1] - N*z*t[0], z + d[2], color=col, edgecolor=BL, lw=.6, alpha=.9)
    p = np.array([1, 1, 0]) + d[:, -1, -1]; n = np.array([t[1], -t[0], 1.0]); n /= np.linalg.norm(n)
    ax.quiver(*p, *(n * 1.1), color=OR, lw=5, arrow_length_ratio=.25)
    ax.set(xlim=(-1, 1.4), ylim=(-1, 1.4), zlim=(-.6, 1.1)); ax.set_box_aspect((2.4, 2.4, 1.7), zoom=1.2); ax.view_init(26, -62); ax.axis("off")
    fig.suptitle(f"節点の自由度 {i + 1}：{names[i]}", fontsize=22)


if __name__ == "__main__":
    k = list(np.sin(np.linspace(0, np.pi, 13)))
    gif(FIG / "A1_板の曲げとひずみ.gif", bend, k, (8, 4.2), 160)
    gif(FIG / "A2_シェルの6自由度.gif", dof, [(i, v) for i in range(6) for v in (0, .5, 1, 1)], (8, 5), 330)
