"""局所化の章の図。先に lo_calc.py を流す。
  python lo_figs.py [関数名 ...]"""
import sys
import numpy as np
from lo_calc import *
from figstyle import *
for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc"):
    if Path(p).exists(): font_manager.fontManager.addfont(p)
OUT = ROOT/"fig/local"; OUT.mkdir(exist_ok=True); RED = "#b03030"; T = np.arange(STEPS + 1)*10
res = lambda: np.load(ROOT/"results/lo/calc.npz")
title = lambda ax, s, **k: ax.set_title(s, weight="bold", size=20, loc="left", **k)


def rod(ax, y=0, h=.16, c="#d5dbe3"):
    ax.add_patch(plt.Rectangle((0, y - h/2), 1000, h, fc=c, ec="#555", lw=2))


def spots():
    """1 節：温度計と地点 A・B の位置、直す前と後"""
    fig, axs = plt.subplots(2, 1, figsize=(8, 8.2), layout="constrained", height_ratios=(1, 2.1)); ax = axs[0]; rod(ax)
    for X, s, c in ((300, "温度計\n45 ℃", GR), (350, "地点 A", BL), (900, "地点 B", RED)): ax.plot(X, 0, "o", ms=17, color=c, mec="w", mew=2, zorder=5)
    ax.text(318, .16, "温度計（45 ℃）", color=GR, weight="bold", ha="right"); ax.text(345, .16, "地点 A（50 mm）", color=BL, weight="bold"); ax.text(900, .16, "地点 B", color=RED, weight="bold", ha="center")
    ax.annotate("", (900, -.2), (300, -.2), arrowprops=dict(arrowstyle="<|-|>", color="#333", lw=2.5, mutation_scale=20)); ax.text(600, -.25, "600 mm 離れている", ha="center", va="top"); ax.set(xlim=(-20, 1020), ylim=(-.45, .36)); ax.axis("off")
    ax = axs[1]; a0 = MEM.mean(0); a1 = hand()[2]
    for y, i, nm, c in ((1, 0, "地点 A", BL), (0, 2, "地点 B", RED)):
        ax.plot(a0[i], y, "o", ms=20, color="#999"); arrow(ax, (a0[i] + .25, y), (a1[i] - .22, y), c); ax.plot(a1[i], y, "o", ms=20, color=c); ax.text(a0[i], y + .2, f"{a0[i]:.0f} ℃", ha="center", color="#555"); ax.text(a1[i], y + .2, f"{a1[i]:.2f} ℃" if i == 0 else f"{a1[i]:.0f} ℃", ha="center", color=c, weight="bold")
    ax.text(30, -.36, "本当の温度も 30 ℃\n動かす必要はなかった", ha="left", va="center", color=RED, weight="bold"); ax.text(35.3, 1, "直す前", ha="right", va="center", color="#555"); ax.text(38.4, 1, "直した後", va="center", color=BL)
    ax.set(xlim=(28.6, 41), ylim=(-.65, 1.45), yticks=(0, 1), xlabel="4 本の平均の温度 [℃]"); ax.set_yticklabels(["地点 B", "地点 A"], weight="bold"); title(ax, "温度計の読みで、遠くの地点 B まで動いた"); save(fig, OUT/"spots.png")


def pairs():
    """1 節：4 本の散布図"""
    fig, axs = plt.subplots(1, 2, figsize=(10, 5.6), layout="constrained", sharex=True)
    for ax, i, t, c in zip(axs, (0, 2), ("地点 A（50 mm）", "地点 B（600 mm）"), (BL, RED)):
        m = MEM.mean(0); C = hand()[0]; X = np.array([36.5, 45.5]); ax.plot(X, m[i] + C[i]/C[1]*(X - m[1]), "--", color="#999", lw=2.5); ax.plot(MEM[:, 1], MEM[:, i], "o", ms=18, color=c)
        for k, a in enumerate(MEM): ax.text(a[1] - .35, a[i] + .45, k + 1, color=c, weight="bold", ha="right")
        ax.set(xlim=(36, 46), ylim=(m[i] - 5, m[i] + 5), xticks=(38, 40, 42, 44), xlabel="温度計の位置 [℃]", ylabel=("地点 A" if i == 0 else "地点 B") + " [℃]"); title(ax, t); ax.text(.95, .06, "近いので、\n一緒に変わる" if i == 0 else "たまたま、\n並んだだけ", transform=ax.transAxes, ha="right", va="bottom", color=c, weight="bold")
    save(fig, OUT/"pairs.png")


def wcurve():
    """2 節：重みの曲線"""
    fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); d = np.linspace(0, 700, 701); ax.plot(d, weight(d, 200.), color=OR, lw=4.5); ax.axvline(200, color="#777", ls="--", lw=2.5); ax.text(210, .9, "切る距離 200 mm\nここから先は 0")
    for X, s, c in ((50, "地点 A\n0.685", BL), (600, "地点 B　0", RED)): y = weight(np.array([X*1.]), 200.)[0]; ax.plot(X, y, "o", ms=17, color=c, zorder=5, clip_on=False); ax.text(X + (18 if X == 50 else 0), y + (.03 if X == 50 else .07), s, color=c, weight="bold", ha="left" if X == 50 else "center")
    ax.set(xlim=(0, 700), ylim=(0, 1.06), xlabel="温度計からの距離 [mm]", ylabel="共分散に掛ける重み", yticks=(0, .5, 1)); save(fig, OUT/"weight.png")


def ggain():
    """3 節：温度計が 1 本のときの、1 回目の割合"""
    X = x*1000; k0, k1, k2 = gain(), gain(10), gain(10, .2); fig, axs = plt.subplots(2, 1, figsize=(8, 9), layout="constrained", sharex=True)
    for ax, k, c, t in zip(axs, (k1, k2), (RED, OR), ("10 本、局所化なし", "10 本、局所化あり（200 mm）")):
        ax.axhline(0, color="k", lw=1.2); ax.plot(X, k, color=c, lw=4, label="10 本の散らばりから"); ax.plot(X, k0, "--", color="k", lw=2.8, label="カルマンフィルタ（目標）"); ax.plot(300, k0[30], "o", ms=14, color=GR, mec="w", mew=2, zorder=6); ax.set(ylim=(-.6, 1.5), yticks=(-.5, 0, .5, 1), ylabel="カルマンゲイン"); title(ax, t); ax.legend(frameon=False, loc="upper right")
    axs[0].text(285, 1.12, "温度計", color=GR, weight="bold", ha="right"); axs[1].set(xlim=(0, 1000), xlabel="左端からの距離 [mm]"); far = np.abs(X - 300) > 200; print("200 mm より遠い割合の最大", abs(k0[far]).max().round(3), abs(k1[far]).max().round(2), abs(k2[far]).max()); save(fig, OUT/"gain.png")


def rods():
    """3 節：同じ棒・同じ読みで、局所化なし・ありを比べる。90 番目は、誤差が 200 通りの平均に近い例"""
    j = 90; U, Y = truth(j); L = {}
    for k, c in (("no", None), ("lo", .2)): g = []; enkf(Y, 10, c, seed=j, log=g); L[k] = g
    fr = [(0, "はじめ", None, None)]; q = [(a[0], a[1], a[2].mean(1), b[2].mean(1)) for a, b in zip(L["no"], L["lo"])]
    fr += [f for f in q if f[0] in (3, 6, 9)] + [f for f in q if f[1] == "修正" and f[0] in (15, 21, 30, 45, 60)]; X = x*1000; rr = lambda e: np.sqrt((e**2).mean())
    def draw(fig, f):
        k, st, a, b = f; a, b = (u0, u0) if a is None else (a, b); gs = fig.add_gridspec(2, 1, height_ratios=(1, 1.5)); ax = fig.add_subplot(gs[0])
        for y, v, s, c in ((2, U[k], "正解", "k"), (1, a, "局所化なし", RED), (0, b, "局所化あり", BL)):
            ax.imshow(v[None], extent=(0, 1000, y - .27, y + .27), aspect="auto", cmap="turbo", vmin=10, vmax=90, interpolation="bilinear"); ax.text(-15, y, s, ha="right", va="center", color=c, weight="bold")
        ax.plot(X[S], [2]*6, "o", ms=11, color=GR, mec="w", mew=2); ax.set(xlim=(0, 1000), ylim=(-.5, 2.5)); ax.axis("off"); ax.set_title(f"{10*k} 秒　" + ("測る前" if k == 0 else {"予測": "① 予測", "修正": "② 温度計で直した後"}[st]), weight="bold", size=22, color=OR if st == "修正" else "k")
        ax = fig.add_subplot(gs[1]); ax.plot(X, U[k], color="k", lw=5, alpha=.35, label="正解"); ax.plot(X, a, color=RED, label=f"局所化なし　誤差 {rr(a - U[k]):.1f} ℃"); ax.plot(X, b, color=BL, label=f"局所化あり　誤差 {rr(b - U[k]):.1f} ℃"); ax.plot(X[S], U[k][S], "o", ms=11, color=GR, mec="w", mew=2, zorder=6)
        ax.set(xlim=(0, 1000), ylim=(-20, 150), yticks=(0, 50, 100), xlabel="左端からの距離 [mm]", ylabel="温度 [℃]"); ax.legend(frameon=False, loc="upper center", ncols=1, labelspacing=.2)
        print(10*k, st, rr(a - U[k]).round(1), rr(b - U[k]).round(1), a.min().round(), a.max().round(), end=" | ")
    gif(OUT/"rods.gif", draw, fr, (8, 9), [2200] + [1300, 2200]*3 + [900]*4 + [3500], 72); fig = plt.figure(figsize=(8, 9), layout="constrained"); draw(fig, fr[2]); save(fig, OUT/"rods_30.png")


def error():
    """3 節：200 通りの棒でまとめた誤差"""
    r = res(); fig, ax = plt.subplots(figsize=(8, 6.4), layout="constrained")
    for k, c, ls, s in (("n10", RED, "-", "10 本、局所化なし"), ("free", "#888", "-", "測らずに計算だけ"), ("n10_c200", BL, "-", "10 本、局所化 200 mm"), ("kf", "k", "--", "カルマンフィルタ")): ax.plot(T, r[k], ls, color=c, lw=4 if ls == "-" else 2.8, label=s)
    ax.set(xlim=(0, 600), ylim=(0, 21), xticks=range(0, 601, 100), xlabel="時刻 [秒]", ylabel="棒全体の誤差 [℃]"); ax.legend(frameon=False, loc="upper right"); save(fig, OUT/"error.png")


def cut():
    """4 節：切る距離と誤差"""
    r = res(); c = [50, 100, 200, 300, 400, 600, 800, 1200]; fig, ax = plt.subplots(figsize=(8, 6.6), layout="constrained")
    for N, col in ((10, BL), (50, OR)):
        v = [r[f"n{N}_c{k}"][30] for k in c]; ax.plot(range(8), v, "o-", color=col, ms=12, label=f"{N} 本"); ax.plot(8.5, r[f"n{N}"][30], "s", ms=14, color=col); i = int(np.argmin(v)); print(N, dict(zip(c, np.round(v, 2))), "なし", r[f"n{N}"][30].round(2), "最小", c[i])
    ax.text(8.1, r["n10"][30], "切らないと\n3.9 ℃", ha="right", va="center", color=BL, weight="bold"); ax.set(ylim=(0, 4.3), xlim=(-.4, 8.9), xlabel="重みが 0 になる距離 [mm]", ylabel="300 秒の誤差 [℃]"); ax.set_xticks([*range(8), 8.5], [*c[:-1], "1200", "なし"]); ax.legend(frameon=False, loc="upper center"); save(fig, OUT/"cut.png")


def infl():
    """5 節：膨張の倍率と、実際の誤差・予想した誤差"""
    r = res(); f = (1, 1.02, 1.05, 1.1, 1.2); ks = ["n10_c200"] + [f"n10_c200_i{i}" for i in f[1:]]; fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(f, [r[k][30] for k in ks], "o-", color=OR, ms=12, label="実際の誤差"); ax.plot(f, [r[k + "_sd"][30] for k in ks], "s-", color=BL, ms=11, label="散らばりから予想した誤差"); ax.plot([1.05]*2, [0, 2.9], color="#777", ls="--", lw=2.5); ax.text(1.056, 2.3, "1.05 倍で\nほぼ一致"); ax.set(ylim=(0, 4.6), xlim=(.975, 1.21), xticks=(1, 1.05, 1.1, 1.2), xlabel="膨張の倍率", ylabel="300 秒の誤差 [℃]"); ax.set_xticklabels(("なし", "1.05", "1.1", "1.2")); ax.legend(frameon=False, loc="upper left"); save(fig, OUT/"infl.png")


def ans1():
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained"); a = MEM.mean(0)[0]; ax.set(xlim=(35.6, 38.9), ylim=(-.5, 2.5), xlabel="地点 A の平均の温度 [℃]", yticks=(2, 1, 0)); ax.set_yticklabels(("切らない", "200 mm", "100 mm"), weight="bold")
    for y, c, col in ((2, None, RED), (1, 200, BL), (0, 100, OR)): v = hand(c)[2][0]; ax.plot(a, y, "o", ms=17, color="#999"); arrow(ax, (a + .06, y), (v - .05, y), col); ax.plot(v, y, "o", ms=17, color=col); ax.text(v + .1, y, f"{v:.2f} ℃", va="center", color=col, weight="bold"); print(c, hand(c)[1:], end=" ")
    title(ax, "切る距離が短いほど、動く量が減る"); save(fig, OUT/"ans1.png")


def ans2():
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained"); d = np.linspace(0, 1000, 1001); p = (200, 500, 800); w = np.array([weight(np.abs(d - q), 100.) for q in p]).max(0); ax.fill_between(d, 0, w, color=LB); ax.plot(d, w, color=BL, lw=3.5)
    for a, b in ((0, 100), (300, 400), (600, 700), (900, 1000)): ax.axvspan(a, b, color="#f6dada", lw=0); 
    for q in p: ax.plot(q, 0, "o", ms=17, color=GR, clip_on=False, zorder=5)
    ax.text(350, .5, "直ら\nない", ha="center", color=RED, weight="bold"); ax.text(650, .5, "直ら\nない", ha="center", color=RED, weight="bold"); ax.text(500, 1.04, "温度計（緑）の間隔 300 mm、切る距離 100 mm", ha="center"); ax.set(xlim=(0, 1000), ylim=(0, 1.15), yticks=(0, .5, 1), xlabel="左端からの距離 [mm]", ylabel="重み"); save(fig, OUT/"ans2.png")


for f in sys.argv[1:] or ("spots", "pairs", "wcurve", "ggain", "rods", "error", "cut", "infl", "ans1", "ans2"): globals()[f](); print()
