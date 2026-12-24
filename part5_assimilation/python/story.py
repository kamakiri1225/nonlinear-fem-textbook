"""データ同化入門の図。棒は模式図（温度の数字は説明用の例）。  python story.py [関数名 ...]"""
import sys, io
import numpy as np
from matplotlib import colormaps
from matplotlib.patches import Ellipse, Rectangle
from figstyle import *
OUT = ROOT / "fig/story"; OUT.mkdir(parents=True, exist_ok=True)
for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc"):
    if Path(p).exists(): font_manager.fontManager.addfont(p)
plt.rcParams.update({"font.size": 19, "axes.labelsize": 19, "legend.fontsize": 18})
BEFORE, F, A = np.array([20, 25, 35, 45, 30, 20.]), np.array([20, 26, 35, 40, 31, 20.]), np.array([20, 26.5, 37, 44, 32.5, 20])
K = np.array([0, .1, .4, .8, .3, 0]); PF = np.outer([0, 2, 8, 16, 6, 0], [0, 2, 8, 16, 6, 0]) / 16 + np.diag([0, 3.75, 5, 0, 6.75, 0])
assert np.allclose(PF[:, 3] / (PF[3, 3] + 4), K) and np.allclose(F + K * 5, A) and abs(.2 * BEFORE[2] + .6 * BEFORE[3] + .2 * BEFORE[4] - 40) < 1e-9
LO, HI = 15, 50; hot = lambda t: np.asarray(colormaps["turbo"]((np.asarray(t, float) - LO) / (HI - LO)))[..., :3]
n1 = lambda v: f"{v:g}"


def blank(h, ylim, xlim=(-.75, 5.75)):
    fig = plt.figure(figsize=(8, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set(xlim=xlim, ylim=ylim); ax.axis("off"); return fig, ax


def rod(ax, T, y, h=.6, x=(-.42, 5.42), cells=False, alpha=1.):
    """丸棒。T=None なら温度が分からない灰色の棒"""
    xs = np.linspace(*x, 700); v = np.linspace(-1, 1, 80)[:, None]; light = 1.08 - .5 * np.clip(-v, 0, 1)**2 - .22 * np.clip(v, 0, 1)**2
    if T is None: T = np.full(6, np.nan)
    c = np.asarray(T, float)[np.clip(np.round(xs), 0, 5).astype(int)] if cells else np.interp(xs, range(6), T)
    c = np.where(np.isnan(c)[:, None], .8, hot(np.nan_to_num(c)))
    im = np.clip(c[None] * light[..., None], 0, 1); e = .2
    ax.add_patch(Ellipse((x[0], y), e, h, fc=im[40, 0], lw=0, zorder=2, alpha=alpha))
    ax.imshow(im, extent=(*x, y - h / 2, y + h / 2), origin="lower", aspect="auto", zorder=3, alpha=alpha, interpolation="bilinear")
    ax.add_patch(Ellipse((x[1], y), e, h, fc=np.clip(c[-1] * .75 + .25, 0, 1), ec="#555", lw=.8, zorder=4, alpha=alpha))
    if cells:
        for q in np.arange(.5, 5): ax.plot([q, q], [y - h / 2, y + h / 2], color="w", lw=2.5, zorder=4)


def sensor(ax, x, y, s, h=.75, side="left"):
    ax.plot([x, x], [y, y + h], color=GR, lw=9, solid_capstyle="round", zorder=6); ax.plot([x], [y], "o", ms=19, color=GR, mec="w", mew=2, zorder=7)
    if s: ax.text(x + (.18 if side == "left" else -.18), y + h * .72, s, ha=side, va="center", color=GR, weight="bold", zorder=8)


def bar(fig, rect):
    c = fig.add_axes(rect); c.imshow(hot(np.linspace(LO, HI, 300))[None], extent=(LO, HI, 0, 1), aspect="auto"); c.set(yticks=[], xticks=range(20, 51, 10)); c.tick_params(length=0, labelsize=17)
    for s in c.spines.values(): s.set_visible(False)
    c.text(HI + 1, .5, "℃", va="center")


def intro():
    fig = plt.figure(figsize=(8, 7.6)); ax = fig.add_axes([.1, .5, .88, .5]); ax.set(xlim=(-.6, 5.75), ylim=(-1.75, 2.1)); ax.axis("off")
    rod(ax, F, 0, .9); sensor(ax, 3, .3, "温度計 45 ℃", 1.2)
    ax.text(-.55, 1.75, "金属の棒（計算した温度で色分け）", weight="bold")
    for i, t in enumerate(F): ax.text(i, -.82, n1(t), ha="center", va="center", color=BL, weight="bold")
    ax.text(5.45, -.82, "℃", ha="left", va="center", color=BL); ax.annotate("位置 1 も、低く計算している？", (1, -1.05), (.0, -1.55), color=OR, weight="bold", va="center")
    g = fig.add_axes([.1, .18, .88, .32]); g.plot(range(6), F, "o-", color=BL, ms=10, label="計算"); g.plot([3], [45], "s", color=GR, ms=14, label="温度計")
    g.plot([3, 3], [40, 45], color=OR, lw=5, zorder=1); g.text(3.12, 42, "5 ℃", color=OR, weight="bold", va="center")
    g.set(xlim=(-.6, 5.75), ylim=(15, 50), xticks=range(6), yticks=(20, 30, 40, 50), ylabel="温度 [℃]"); g.set_xlabel("棒の上の位置", labelpad=0); g.legend(frameon=False, loc="upper left", handlelength=1.4); bar(fig, [.3, .035, .5, .03])
    save(fig, OUT / "intro.png")


def weak():
    fig, ax = blank(5.6, (-3.6, 2.35))
    ax.text(-.6, 2.0, "実験：温度計を付けた場所だけ分かる", weight="bold", color=GR); rod(ax, None, .55, .8); ax.add_patch(Rectangle((2.8, .15), .4, .8, fc=hot(45), zorder=5)); sensor(ax, 3, .75, "45 ℃", .75)
    for i in (0, 1, 2, 4, 5): ax.text(i, .55, "？", ha="center", va="center", zorder=8, size=24, color="#444")
    ax.text(-.6, -1.05, "シミュレーション：全体が分かるが、ずれる", weight="bold", color=BL); rod(ax, F, -2.0, .8)
    for i, t in enumerate(F): ax.text(i, -2.75, n1(t), ha="center", va="center", color=BL, weight="bold")
    ax.text(5.35, -2.75, "℃", ha="left", va="center", color=BL); ax.text(3, -3.3, "温度計より 5 ℃ 低い", ha="center", va="center", color=OR, weight="bold"); save(fig, OUT / "weak.png")


def error():
    fig, ax = blank(4.6, (.6, 5.2), (38.4, 46.6)); ax.plot([38.8, 46.2], [2.3, 2.3], color="#444", lw=2.5)
    for t in range(39, 47): ax.plot([t, t], [2.2, 2.4], color="#444", lw=2)
    for t, s, c in ((40, "計算\n40 ℃", BL), (44, "本当の温度\n44 ℃（仮定）", "#333"), (45, "温度計\n45 ℃", GR)): ax.plot([t], [2.3], "o", ms=18, color=c, zorder=5)
    ax.text(40, 1.95, "計算\n40 ℃", ha="center", va="top", color=BL, weight="bold"); ax.text(43.75, 1.95, "本当の温度\n44 ℃（仮）", ha="center", va="top", weight="bold"); ax.text(45.65, 1.95, "温度計\n45 ℃", ha="center", va="top", color=GR, weight="bold")
    for a, b, y, s, c in ((44, 40, 2.95, "計算の誤差 −4 ℃", BL), (44, 45, 2.95, "＋1 ℃", GR), (40, 45, 3.95, "実験で分かる差 5 ℃", OR)):
        ax.annotate("", (b, y), (a, y), arrowprops=dict(arrowstyle="-|>", lw=4, color=c, mutation_scale=24, shrinkA=0, shrinkB=0)); ax.text((a + b) / 2, y + .2, s, ha="center", va="bottom", color=c, weight="bold")
    ax.text(45.15, 3.4, "", ha="left"); ax.text(38.6, 4.85, "位置 3 の温度を比べる", weight="bold", va="center"); save(fig, OUT / "error.png")


def heat():
    def draw(k):
        fig, ax = blank(6.2, (-3.75, 2.3)); ax.text(-.6, 2.0, "2 秒前", weight="bold"); rod(ax, BEFORE, .75, .8, cells=True)
        for i, t in enumerate(BEFORE): ax.text(i, 1.45, n1(t), ha="center", va="center", weight="bold")
        now = [0, 5] + list(range(1, min(k, 4) + 1)); ax.text(-.6, -.62 if k in (0, 5) else -.62, "現在（計算）", weight="bold", va="center") if k in (0, 5) else None; rod(ax, [F[i] if i in now else np.nan for i in range(6)], -1.75, .8, cells=True)
        for i in now:
            ax.text(i, -2.5, n1(F[i]), ha="center", va="center", color=BL, weight="bold")
        if 1 <= k <= 4:
            for j, w in ((-1, .2), (0, .6), (1, .2)):
                ax.annotate("", (k + j * .22, -1.3), (k + j, .3), arrowprops=dict(arrowstyle="-|>", lw=3 + 9 * w, color=OR, mutation_scale=26, shrinkA=0, shrinkB=0), zorder=9)
                ax.text(k + j * .78 + (.13 if j == 0 else .14 * j), -.42 if j else .08, f"×{w}", ha="left" if j >= 0 else "right", va="center", color=OR, weight="bold", zorder=10)
            a, b, c = BEFORE[k - 1:k + 2]; s = f"位置 {k}：0.2×{a:g}＋0.6×{b:g}＋0.2×{c:g}＝{F[k]:g} ℃"
        else: s = "両どなりの温度から、2 秒後の温度を計算する" if k == 0 else "6 点の温度を計算できた"
        ax.text(2.5, -3.25, s, ha="center", va="center", weight="bold", size=20); return fig_image(fig)
    save_gif(OUT / "heat.gif", [draw(k) for k in range(6)], [1800, 2300, 2300, 2800, 2300, 3500])
    draw(3).save(OUT / "heat.png")


def observe():
    fig, ax = blank(6.3, (-4.2, 2.35)); ax.text(-.6, 2.0, "計算した棒", weight="bold", color=BL); rod(ax, F, .85, .8)
    for i, t in enumerate(F): ax.text(i, 1.52, n1(t), ha="center", va="center", color=BL if i == 3 else "#777", weight="bold")
    ax.add_patch(Rectangle((2.7, .33), .6, 1.45, fill=False, ec=OR, lw=4, zorder=9)); ax.text(2.55, -.22, r"$H$ が位置 3 だけを取り出す", ha="right", va="center", color=OR, weight="bold")
    arrow(ax, (3, .3), (3, -.62)); ax.text(3, -.95, "40 ℃", ha="center", va="center", color=BL, weight="bold", size=23)
    ax.text(3.6, -.95, "45 − 40 ＝ 5 ℃", va="center", color=OR, weight="bold"); ax.text(3, -1.6, "45 ℃", ha="center", va="center", color=GR, weight="bold", size=23)
    ax.plot([3, 3], [-2.65, -1.95], color=GR, lw=9, solid_capstyle="round", zorder=6); ax.plot([3], [-2.7], "o", ms=19, color=GR, mec="w", mew=2, zorder=7)
    ax.text(-.6, -2.1, "実物の棒と温度計", weight="bold", color=GR); rod(ax, None, -3.0, .8); ax.text(2.5, -3.9, "比べられるのは、温度計のある位置 3 だけ", ha="center", va="center", weight="bold"); save(fig, OUT / "observe.png")


def cov():
    fig, ax = blank(9.4, (-8.9, 2.45))
    for y0, title, tr, res, c in ((0, "例 1　棒全体を低く計算した", [20, 29, 39, 44, 34, 20], "位置 1 も位置 3 も低い → 積はプラス", BL), (-5.7, "例 2　温かい部分を左寄りに計算した", [20, 23, 31, 44, 37, 20], "位置 1 は高く、位置 3 は低い → 積はマイナス", "#b03030")):
        ax.text(-.6, y0 + 1.95, title, weight="bold", size=21); ax.text(-.6, y0 + 1.3, "本当", weight="bold"); rod(ax, tr, y0 + .65, .7); ax.text(-.6, y0 - .95, "計算", weight="bold", color=BL); rod(ax, F, y0 - 1.6, .7)
        for i in (1, 3):
            ax.text(i, y0 + 1.28, f"{tr[i]} ℃", ha="center", va="center", weight="bold"); ax.text(i, y0 - .96, f"{F[i]:g} ℃", ha="center", va="center", color=BL, weight="bold"); d = F[i] - tr[i]
            ax.add_patch(Rectangle((i - .25, y0 + .28), .5, .74, fill=False, ec="k", lw=2.5, zorder=9)); ax.add_patch(Rectangle((i - .25, y0 - 1.97), .5, .74, fill=False, ec="k", lw=2.5, zorder=9))
            ax.text(i, y0 - .2, f"誤差 {'＋' if d > 0 else '−'}{abs(d):g} ℃", ha="center", va="center", color=OR, weight="bold")
        ax.text(2.5, y0 - 2.5, res, ha="center", va="center", color=c, weight="bold")
    save(fig, OUT / "cov.png")


def gain():
    fig, ax = blank(5.1, (-1.9, 3.0)); rod(ax, F, 0, .8); sensor(ax, 3, .25, "", .85); ax.text(3, 2.6, "位置 3 の差　5 ℃", ha="center", va="center", color=OR, weight="bold", size=22)
    for i, lab in ((1, "$K_1$"), (2, "$K_2$"), (3, "$K_3$"), (4, "$K_4$")):
        if i == 3: ax.annotate("", (3, 1.35), (3, 2.3), arrowprops=dict(arrowstyle="-|>", lw=5, color=OR, mutation_scale=26, shrinkA=0, shrinkB=0), zorder=8); ax.text(3.12, 1.75, "×" + lab, color=OR, va="center", size=22); continue
        ax.annotate("", (i, .5), (3 + (.5 if i > 3 else -.5), 2.25), arrowprops=dict(arrowstyle="-|>", lw=5, color=OR, mutation_scale=26, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={.22 if i < 3 else -.22}"), zorder=8)
        ax.text({1: .75, 2: 1.58, 4: 4.25}[i], {1: 1.5, 2: .85, 4: 1.35}[i], "×" + lab, color=OR, va="center", ha="center", size=22)
    for i, t in enumerate(F): ax.text(i, -.72, n1(t), ha="center", va="center", color=BL, weight="bold")
    ax.text(5.35, -.72, "℃", ha="left", va="center", color=BL); ax.text(2.5, -1.45, "5 ℃ の差を、各点に何割ずつ反映する？", ha="center", va="center", weight="bold"); save(fig, OUT / "gain.png")


def matrix():
    fig, ax = blank(8.6, (7.55, -2.5), (-1.7, 5.75)); fig.axes[0].invert_yaxis if 0 else None
    ax.set_ylim(7.6, -2.2); rod(ax, F, -1.2, .62); ax.plot([3], [-1.2], "o", ms=17, color=GR, mec="w", mew=2, zorder=7); ax.text(3, -1.88, "温度計", ha="center", va="center", color=GR, weight="bold")
    for i in range(6):
        ax.text(i, -.68 + .02, f"{i}", ha="center", va="center", color="#555", weight="bold"); ax.text(-.72, i, f"{i}", ha="center", va="center", color="#555", weight="bold")
        for j in range(6): ax.add_patch(Rectangle((j - .48, i - .48), .96, .96, fc=colormaps["Blues"](PF[i, j] / 24), ec="#ccc")); ax.text(j, i, n1(round(PF[i, j], 2)), ha="center", va="center", size=20, weight="bold" if j == 3 else None)
    ax.add_patch(Rectangle((2.5, -.5), 1, 6, fill=False, ec=OR, lw=5, zorder=9)); ax.text(-1.3, 2.5, "直したい位置", rotation=90, ha="center", va="center"); ax.text(-1.62, -.66, "位置", va="center", color="#555")
    ax.text(3, 5.95, "位置 3 と、それぞれの位置の共分散", ha="center", va="center", color=OR, weight="bold"); ax.text(2.4, 6.75, r"単位は ℃$^2$。値は説明用の仮定", ha="center", va="center"); save(fig, OUT / "matrix.png")


def result():
    fig, ax = blank(6.0, (-4.1, 2.3)); ax.text(-.6, 1.95, "観測を使う前（計算）", weight="bold", color=BL); rod(ax, F, .7, .8); ax.text(-.6, -1.55, "観測を使った後（推定）", weight="bold", color=GR); rod(ax, A, -2.75, .8)
    for i in range(6):
        ax.text(i, 1.42, n1(F[i]), ha="center", va="center", color=BL, weight="bold"); ax.text(i, -2.07, n1(A[i]), ha="center", va="center", color=GR, weight="bold"); d = A[i] - F[i]
        if d: ax.annotate("", (i, -1.2), (i, .22), arrowprops=dict(arrowstyle="-|>", lw=2 + 2.2 * d, color=OR, mutation_scale=22 + 3 * d, shrinkA=0, shrinkB=0)); ax.text(i, -.46, f"＋{d:g}", color=OR, va="center", ha="center", weight="bold", zorder=9, bbox=dict(fc="w", ec="none", pad=3))
        else: ax.text(i, -.4, "0", color=OR, va="center", ha="center", weight="bold")
        ax.text(i, -3.45, f"位置 {i}", ha="center", va="center", size=18)
    save(fig, OUT / "result.png")


N0, T0 = np.array([50, 240, 420, 240, 50]), np.array([32, 36, 40, 44, 48]); LIKE = np.exp(-(45 - T0)**2 / 8) / np.sqrt(8 * np.pi); N1 = np.round(N0 * LIKE).astype(int)


def count():
    print("読みが45", LIKE.round(4), N1, N1.sum(), (N1 * T0).sum() / N1.sum()); rng = np.random.default_rng(0); order = [rng.permutation(n) for n in N0]
    def draw(q, last):
        fig, ax = blank(7.4, (-9, 53), (-.62, 4.62))
        for g, (n, m) in enumerate(zip(N0, N1)):
            i = np.arange(n); x = g + (i % 10 - 4.5) * .083; y = i // 10 + .5; keep = order[g] < m; al = 1 - .9 * q
            ax.scatter(x[~keep], y[~keep], s=46, color=hot(T0[g]) * al + .93 * (1 - al), lw=0); ax.scatter(x[keep], y[keep], s=46 + 60 * q, color=hot(T0[g]), edgecolor="k" if q > .5 else "none", lw=1.2, zorder=4)
            ax.text(g, -1.9, f"{T0[g]} ℃", ha="center", va="center", weight="bold"); ax.text(g, max(n / 10, 1) + 2, f"{m} 本" if last else f"{n} 本", ha="center", va="center", color=OR if last else "k", weight="bold", size=21)
        ax.text(2, -5, "位置 3 の本当の温度", ha="center", va="center"); ax.text(2, 50.5, f"温度計が 45 ℃ を示した {N1.sum()} 本だけを残す" if q else "測る前：1000 本の棒を、本当の温度で分ける", ha="center", va="center", weight="bold", size=21)
        ax.text(2, -7.7, "丸 1 個が棒 1 本", ha="center", va="center", size=18, color="#555"); return fig_image(fig)
    save_gif(OUT / "count.gif", [draw(0, False), draw(.35, False), draw(.7, False), draw(1, True)], [3200, 250, 250, 4800]); draw(1, True).save(OUT / "count.png")


pdf = lambda x, m, s: np.exp(-(x - m)**2 / 2 / s**2) / s / np.sqrt(2 * np.pi)


def curve_ax(fig, s, stage, title):
    ax = fig.add_subplot(); x = np.linspace(28, 56, 600); k = 16 / (16 + s * s); m, v = 40 + 5 * k, 16 * (1 - k)
    ax.fill_between(x, pdf(x, 40, 4), color=BL, alpha=.16, lw=0); ax.plot(x, pdf(x, 40, 4), color=BL); ax.text(35.6, .085, "計算から見た\n確からしさ", color=BL, ha="right", weight="bold")
    if stage > 0: ax.plot(x, pdf(x, 45, s), color=GR, ls="--"); ax.text(51 if s < 3 else 52, .1, "温度計から見た\n確からしさ", color=GR, ha="center", weight="bold")
    if stage > 1:
        ax.fill_between(x, pdf(x, m, v**.5), color=OR, alpha=.22, lw=0); ax.plot(x, pdf(x, m, v**.5), color=OR, lw=4.5); ax.plot([m, m], [0, pdf(m, m, v**.5)], color=OR, lw=2, ls=":"); ax.text(m - .3, pdf(m, m, v**.5) + .012, f"合わせた推定 {m:.3g} ℃", color=OR, weight="bold", ha="center")
    ax.set(xlim=(28, 56), ylim=(0, .48 if s < 1.5 else .3), yticks=[], xticks=range(30, 56, 5), xlabel="位置 3 の本当の温度 [℃]", ylabel="確からしさ"); ax.set_title(title, size=20, weight="bold")


def bayes():
    ti = ["計算だけでは、40 ℃ を中心に広がる", "温度計が 45 ℃ を示した", "二つを掛け合わせると、44 ℃ が中心になる"]
    gif(OUT / "bayes.gif", lambda fig, i: curve_ax(fig, 2, i, ti[i]), range(3), (8, 5.4), [2200, 2200, 4500]); fig = plt.figure(figsize=(8, 5.4), layout="constrained"); curve_ax(fig, 2, 2, ti[2]); save(fig, OUT / "bayes.png")
    ss = [2, 1.7, 1.4, 1.2, 1, 1.2, 1.5, 2, 2.5, 3, 3.5, 4, 3.4, 2.8, 2.4]
    def one(fig, s): curve_ax(fig, s, 2, f"温度計の誤差（標準偏差）{s:.1f} ℃"); fig.axes[0].set_ylim(0, .52)
    gif(OUT / "bayes_R.gif", one, ss, (8, 5.4), [1500 if s in (1, 4) or i == 0 else 180 for i, s in enumerate(ss)])


def pair():
    rng = np.random.default_rng(3); z = rng.multivariate_normal([40, 35], [[16, 8], [8, 9]], 1000); w = np.exp(-(45 - z[:, 0])**2 / 8); keep = rng.random(1000) < w; print("残った数", keep.sum(), z[keep].mean(0), "理論 44, 37")
    def draw(fig, k):
        ax = fig.add_subplot(); ax.scatter(*z[~keep].T, s=36, color=BL if k == 0 else "#d5d9e0", alpha=.55 if k == 0 else 1, lw=0); ax.scatter(*z[keep].T, s=36 if k == 0 else 60, color=BL if k == 0 else OR, alpha=.55 if k == 0 else .85, lw=0)
        ax.axhline(35, color=BL, lw=2.5, ls="--"); ax.text(27.4, 35.25, "計算 35 ℃", color=BL, weight="bold", va="bottom")
        if k: ax.axhline(37, color=OR, lw=3); ax.text(27.4, 37.3, "残った点の中心 37 ℃", color=OR, weight="bold", va="bottom"); ax.axvline(45, color=GR, lw=3); ax.text(45.3, 26, "温度計\n45 ℃", color=GR, weight="bold")
        ax.set(xlim=(27, 53), ylim=(25, 45), yticks=range(25, 46, 5), xlabel="位置 3 の本当の温度 [℃]", ylabel="位置 2 の本当の温度 [℃]"); ax.set_title(["位置 3 が高い棒は、位置 2 も高いことが多い", "45 ℃ という読みに合う棒だけを残す"][k], size=20, weight="bold")
    gif(OUT / "pair.gif", draw, [0, 1], (8, 6.4), [2800, 4500]); fig = plt.figure(figsize=(8, 6.4), layout="constrained"); draw(fig, 1); save(fig, OUT / "pair.png")


if __name__ == "__main__":
    for f in sys.argv[1:] or "intro weak error heat observe cov gain matrix result count bayes pair".split(): globals()[f]()
