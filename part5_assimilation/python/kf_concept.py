"""カルマンフィルタの章の説明図（値は説明用に決めたもの）。
  python kf_concept.py"""
import numpy as np
from story import plt, save, ROOT, BL, OR, GR
OUT = ROOT / "fig/kalman"; normal = lambda x, m, v: np.exp(-(x - m)**2 / (2 * v)) / np.sqrt(2 * np.pi * v)


def gain_idea():
    """予測誤差と観測誤差の大小で、解析値の位置が変わる"""
    f, axs = plt.subplots(2, 1, figsize=(8, 8.6), layout="constrained")
    for ax, sf, sy, t in zip(axs, (4, 2), (2, 4), ("予測誤差が大きい → 観測値に近づける", "観測誤差が大きい → 予測値に近づける")):
        Tf, y = 56, 46; K = sf**2 / (sf**2 + sy**2); Ta = Tf + K * (y - Tf); ax.set_title(t, loc="left", weight="bold", size=20)
        for h, m, s, c, n in ((3, Tf, sf, BL, "予測値 $T^f$"), (2, y, sy, GR, "観測値 $y$")):
            ax.plot([m - s, m + s], [h, h], color=c, lw=12, alpha=.3, solid_capstyle="round"); ax.plot(m, h, "o", color=c, ms=15); ax.text(m, h + .28, n, ha="center", color=c, weight="bold")
        ax.plot(Ta, 1, "D", color=OR, ms=15); ax.text(Ta, 1.28, "解析値 $T^a$", ha="center", color=OR, weight="bold")
        ax.annotate("", (Ta, .55), (Tf, .55), arrowprops=dict(arrowstyle="-|>", lw=4, color=OR, mutation_scale=24, shrinkA=0, shrinkB=0)); ax.text(Tf + .6, .55, f"$K={K:.1f}$", va="center", color=OR, size=21)
        ax.plot([Tf, Tf], [.55, 3], ":", color=BL, lw=2); ax.set(xlim=(39, 64), ylim=(.2, 3.75), yticks=[], xlabel="温度 [℃]"); ax.spines["left"].set_visible(False)
    save(f, OUT / "gain_idea.png")


def bayes_idea():
    x = np.linspace(38, 72, 900); P, R = 13.96, 4.; Pa = P * R / (P + R); Ta = 56 + P / (P + R) * (50 - 56)
    f, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
    for m, v, c, ls in ((56, P, BL, "-"), (50, R, GR, "--"), (Ta, Pa, OR, "-")): ax.plot(x, normal(x, m, v), ls, color=c, lw=4)
    ax.fill_between(x, normal(x, Ta, Pa), color=OR, alpha=.2, lw=0)
    ax.text(60.2, .075, "事前分布\n（予測）", color=BL, weight="bold"); ax.text(39, .15, "尤度\n（観測）", color=GR, weight="bold"); ax.text(53.6, .19, "事後分布（解析）", color=OR, weight="bold")
    ax.set(xlim=(38, 72), ylim=(0, .25), yticks=[], xlabel="温度 [℃]", ylabel="確率密度"); ax.set_title("事後分布 ∝ 尤度 × 事前分布", size=20, weight="bold"); save(f, OUT / "bayes_idea.png")


def cov_idea():
    rng = np.random.default_rng(1); f, axs = plt.subplots(2, 1, figsize=(6.4, 10.4), layout="constrained")
    for ax, r, c, t in zip(axs, (.85, -.85), (OR, BL), ("共分散がプラス", "共分散がマイナス")):
        e = rng.multivariate_normal((0, 0), 4 * np.array([[1, r], [r, 1]]), 250); ax.plot(*e.T, "o", color=c, ms=7, alpha=.45, mec="none"); ax.axhline(0, color="k", lw=1); ax.axvline(0, color="k", lw=1)
        ax.set(xlim=(-7, 7), ylim=(-7, 7), aspect="equal", xticks=(-5, 0, 5), yticks=(-5, 0, 5), xlabel="点 $i$ の誤差 [℃]", ylabel="点 $j$ の誤差 [℃]"); ax.set_title(t, weight="bold", size=21, color=c)
    save(f, OUT / "cov_idea.png")


if __name__ == "__main__": gain_idea(); bayes_idea(); cov_idea()
