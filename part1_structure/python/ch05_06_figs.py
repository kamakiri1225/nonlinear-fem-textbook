"""第5章の説明図とグラフ（matplotlib。ParaView の図ではない）"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Rectangle
import fem2d as fe

for p in ("/mnt/c/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/meiryo.ttc"):
    if Path(p).exists():
        font_manager.fontManager.addfont(p)
plt.rcParams.update({"font.family": "Meiryo", "font.size": 18, "axes.titlesize": 20,
                     "axes.labelsize": 19, "legend.fontsize": 17, "mathtext.fontset": "cm",
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 3})
R = Path(__file__).resolve().parents[1]
FIG, RES = R / "fig" / "ch05", R / "results" / "ch05"
BL, OR, GR, GY = "#1f5fa8", "#d9661f", "#2c8a57", "#777777"


def save(fig, name):
    fig.savefig(FIG / name, dpi=200, facecolor="w")
    plt.close(fig)


def arrow(ax, a, b, c=OR, lw=3.5):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, mutation_scale=24,
                                          shrinkA=0, shrinkB=0))


# 01 ひずみの3つの形
fig, axs = plt.subplots(1, 3, figsize=(8, 3.9), layout="constrained")
sq = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
maps = [([[.35, 0], [0, 0]], "x方向の伸び", r"$\varepsilon_x=\partial u/\partial x$"),
        ([[0, 0], [0, .35]], "y方向の伸び", r"$\varepsilon_y=\partial v/\partial y$"),
        ([[0, .3], [0, 0]], "角度の変化", r"$\gamma_{xy}=\partial u/\partial y+\partial v/\partial x$")]
for ax, (g, t, eq) in zip(axs, maps):
    ax.add_patch(Polygon(sq, fc="none", ec=GY, ls="--", lw=2))
    ax.add_patch(Polygon(sq + sq @ np.array(g).T, fc="#cfe0f3", ec=BL, lw=3, alpha=.85))
    ax.set(xlim=(-.12, 1.5), ylim=(-.12, 1.5), aspect="equal"); ax.axis("off")
    ax.set_title(t); ax.text(.68, -.2, eq, ha="center", va="top", fontsize=17)
save(fig, "01_ひずみの3つの形.png")

# 02 応力の成分
fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained")
ax.add_patch(Rectangle((-1, -1), 2, 2, fc="#cfe0f3", ec=BL, lw=3))
for s in (1, -1):
    arrow(ax, (s * 1.12, 0), (s * 2.1, 0)); arrow(ax, (0, s * 1.12), (0, s * 2.0))
    arrow(ax, (s * 1.2, -s * .85), (s * 1.2, s * .85), GR)
    arrow(ax, (-s * .85, s * 1.2), (s * .85, s * 1.2), GR)
ax.text(2.2, 0, r"$\sigma_x$", fontsize=28, color=OR, va="center")
ax.text(.15, 1.85, r"$\sigma_y$", fontsize=28, color=OR, va="center")
ax.text(1.35, .8, r"$\tau_{xy}$", fontsize=28, color=GR, va="center")
ax.text(0, 0, "小さく切り出した\n四角形", ha="center", va="center")
ax.text(-3.7, 1.75, "橙：面を引く力\n（垂直応力）", color=OR, va="center")
ax.text(-3.7, -1.65, "緑：面をずらす力\n（せん断応力）", color=GR, va="center")
ax.set(xlim=(-3.8, 3.4), ylim=(-2.3, 2.3), aspect="equal"); ax.axis("off")
save(fig, "02_応力の成分.png")

# 03 段つき棒
fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
ax.add_patch(Rectangle((-.35, -.9), .35, 1.8, fc="#bbbbbb", ec="k", hatch="//"))
ax.add_patch(Rectangle((0, -.5), 4, 1, fc="#cfe0f3", ec=BL, lw=3))
ax.add_patch(Rectangle((4, -.25), 4, .5, fc="#fbe0cf", ec=OR, lw=3))
arrow(ax, (8.1, 0), (9.5, 0), "k"); ax.text(8.5, .28, "P = 1000 N", ha="center")
ax.text(2, 0, "要素1  A = 20 mm²", ha="center", va="center")
ax.text(6, 0, "要素2  A = 10 mm²", ha="center", va="center")
for i, x in enumerate((0, 4, 8)):
    ax.plot(x, -1.35, "o", ms=16, color="k"); ax.text(x, -1.65, f"節点{i+1}（$u_{i+1}$）", ha="center", va="top")
for a, b, c in ((0, 4, BL), (4, 8, OR)):
    xs = np.linspace(a + .9, b - .9, 13); z = np.r_[0, 0, [.18, -.18] * 4, .18, 0, 0]
    ax.plot(np.r_[a + .15, xs, b - .15], np.r_[0, z, 0] - 1.35, color=c)
ax.text(2, -1.0, "ばね 82000 N/mm", ha="center", color=BL, fontsize=17)
ax.text(6, -1.0, "ばね 41000 N/mm", ha="center", color=OR, fontsize=17)
ax.set(xlim=(-.9, 9.7), ylim=(-2.2, 1.1)); ax.axis("off")
save(fig, "03_段つき棒とばね.png")

# 04 自然座標と実際の座標
xy = np.array([[1, .5], [5.2, 1.2], [4.4, 4.4], [.6, 3.4]])
fig, axs = plt.subplots(1, 2, figsize=(8, 4.7), layout="constrained")
g = np.linspace(-1, 1, 5); s = np.linspace(-1, 1, 20)
for ax, phys in zip(axs, (False, True)):
    P = (lambda a, b: fe.shape(a, b)[0] @ xy) if phys else (lambda a, b: np.array([a, b]))
    for c in g:
        for q, col in (([P(c, v) for v in s], BL), ([P(v, c) for v in s], GR)):
            ax.plot(*np.array(q).T, color=col, lw=3 if abs(c) == 1 else 1.2)
    corner = np.array([P(a, b) for a, b in zip(fe.XI_NODE, fe.ETA_NODE)]); cen = corner.mean(0)
    for i, p in enumerate(corner):
        ax.plot(*p, "ko", ms=10); ax.text(*(p + (p - cen) * .2), str(i + 1), ha="center", va="center", fontsize=20)
    q = P(.5, .5); ax.plot(*q, "o", ms=15, color=OR)
    ax.set_aspect("equal"); ax.margins(.15)
axs[0].set(title="自然座標（いつも正方形）", xlabel=r"$\xi$", ylabel=r"$\eta$", xticks=[-1, 0, 1], yticks=[-1, 0, 1])
axs[1].set(title="実際の要素", xlabel="x [mm]", ylabel="y [mm]", xticks=[0, 2, 4, 6], yticks=[0, 2, 4])
save(fig, "04_自然座標と実際の要素.png")

# 05 B行列の中身
sq10 = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], float)
B, _ = fe.b_matrix(sq10, -1 / np.sqrt(3), -1 / np.sqrt(3))
fig, ax = plt.subplots(figsize=(8, 3.7), layout="constrained")
ax.imshow(B, cmap="RdBu_r", vmin=-.13, vmax=.13, aspect="auto")
for i in range(3):
    for j in range(8):
        ax.text(j, i, "0" if B[i, j] == 0 else f"{B[i, j]:.3f}".replace("0.", "."), ha="center", va="center",
                fontsize=17, color=GY if B[i, j] == 0 else "k")
for j in (1.5, 3.5, 5.5): ax.axvline(j, color="k", lw=2)
ax.set_xticks(range(8), [f"${c}_{i}$" for i in range(1, 5) for c in "uv"], fontsize=21)
ax.set_yticks(range(3), [r"$\varepsilon_x$", r"$\varepsilon_y$", r"$\gamma_{xy}$"], fontsize=22)
ax.xaxis.tick_top(); ax.tick_params(length=0); ax.spines[:].set_visible(False)
ax.set_xlabel("積分点1でのB行列 [1/mm]（赤：正、青：負）")
save(fig, "05_B行列の中身.png")

# 06 ガウス積分（1次元）
fn = lambda x: 1 + .6 * x + 1.2 * x**2 - .5 * x**3
gp = 1 / np.sqrt(3); x = np.linspace(-1, 1, 200)
fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
ax.fill_between(x, fn(x), color="#cfe0f3"); ax.plot(x, fn(x), color=BL)
for a, b, q in ((-1, 0, -gp), (0, 1, gp)):
    ax.add_patch(Rectangle((a, 0), 1, fn(q), fc=OR, alpha=.22, ec=OR, lw=2.5))
    ax.plot(q, fn(q), "o", ms=14, color=OR)
    ax.text(q, fn(q) + .13, f"{fn(q):.3f}", ha="center", color=OR, fontsize=20)
ax.text(0, .33, f"曲線の下の面積 = 2.800\n2点の高さ × 重み1 の和 = {fn(gp) + fn(-gp):.3f}", ha="center", va="center",
        bbox=dict(fc="w", ec="none", alpha=.9))
ax.set(xlabel=r"$\xi$", ylabel=r"$g(\xi)$", xticks=[-1, -gp, 0, gp, 1], ylim=(0, 2.7))
ax.set_xticklabels(["-1", "-0.577", "0", "0.577", "1"])
save(fig, "06_ガウス積分_1次元.png")

# 07 積分点の位置
fig, axs = plt.subplots(1, 3, figsize=(8, 3.6), layout="constrained")
for ax, n in zip(axs, (1, 2, 3)):
    ax.add_patch(Rectangle((-1, -1), 2, 2, fc="#eef4fb", ec=BL, lw=3))
    for a, b, w in fe.gauss_points(n):
        ax.plot(a, b, "o", ms=7 + 8 * np.sqrt(w), color=OR)
    ax.set(xlim=(-1.15, 1.15), ylim=(-1.15, 1.15), aspect="equal", title=f"{n}×{n}点"); ax.axis("off")
save(fig, "07_積分点の位置.png")

# 08 曲げの変形とせん断ロッキング
fig, axs = plt.subplots(1, 2, figsize=(8, 4.1), layout="constrained")
k = .28; s = np.linspace(-1, 1, 30)
for ax, true in zip(axs, (True, False)):
    # 曲げ：u = -kxy, v = k x^2/2。四角形要素は v の x^2 を表せない
    F = (lambda a, b: np.array([a - k * a * b, b + k * (a * a - 1) / 2])) if true else \
        (lambda a, b: np.array([a - k * a * b, b]))
    for c in np.linspace(-1, 1, 5):
        for q in ([F(c, v) for v in s], [F(v, c) for v in s]):
            ax.plot(*np.array(q).T, color=GR if true else OR, lw=3 if abs(c) == 1 else 1.4)
    for a, b in zip(fe.XI_NODE, fe.ETA_NODE): ax.plot(*F(a, b), "ko", ms=10)
    ax.set(xlim=(-1.4, 1.4), ylim=(-1.4, 1.2), aspect="equal"); ax.axis("off")
axs[0].set_title("本当の曲げ\n（線は直角に交わる）"); axs[1].set_title("4節点要素の曲げ\n（余分なせん断が出る）")
save(fig, "08_曲げの変形とロッキング.png")

# 09 応力分布
a = np.load(RES / "cantilever_40x4.npz")
p, sx = a["pos"].reshape(-1, 2), a["sig"].reshape(-1, 3)[:, 0]
x0 = p[np.argmin(np.abs(p[:, 0] - 50)), 0]; m = np.isclose(p[:, 0], x0)
I = 1000 / 12; y = np.linspace(0, 10, 50)
fig, ax = plt.subplots(figsize=(8, 5.2), layout="constrained")
ax.plot(10 * (100 - x0) * (y - 5) / I, y, color=GY, label="材料力学の式 My/I")
ax.plot(sx[m], p[m, 1], "o", ms=13, color=OR, label="有限要素法（積分点の値）")
for yy in (2.5, 5, 7.5): ax.axhline(yy, color="#dddddd", lw=1.5, zorder=0)
ax.set(xlabel=r"曲げ応力 $\sigma_x$ [MPa]", ylabel="高さ y [mm]", title=f"断面 x = {x0:.1f} mm（40×4 分割）"); ax.legend(loc="upper left")
save(fig, "09_断面の応力.png")

# 10 分割とたわみ
c = json.loads((RES / "cantilever_convergence.json").read_text()); q8 = json.loads((RES / "compare.json").read_text())
ny = [r["ny"] for r in c["rows"]]; w = c["w_theory"]
fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained")
ax.axhline(100, color=GY, lw=2.5, ls="--")
ax.plot(ny, [r["full"] / w * 100 for r in c["rows"]], "o-", ms=12, color=BL, label="4節点・2×2点積分")
ax.plot(ny[1:], [r["reduced"] / w * 100 for r in c["rows"]][1:], "s-", ms=12, color=OR, label="4節点・1点積分")
ax.plot(1, q8["20261222_004_cantilever_q8_10x1"]["ratio"] * 100, "*", ms=26, color=GR, label="8節点（FrontISTR）")
ax.set_xscale("log", base=2); ax.set_xticks(ny, [str(n) for n in ny])
ax.set(xlabel="高さ方向の分割数", ylabel="たわみ / 理論 [%]", ylim=(60, 140)); ax.legend(loc="upper right")
save(fig, "10_分割とたわみ.png")
