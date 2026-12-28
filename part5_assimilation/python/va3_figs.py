"""三次元変分法の章の図。先に va3_calc.py を流す。
  python va3_figs.py [関数名 ...]"""
import sys
from va3_calc import *
from va3_calc import L as LL
from figstyle import *
for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc"):
    if Path(p).exists(): font_manager.fontManager.addfont(p)
OUT = ROOT/"fig/var3"; OUT.mkdir(exist_ok=True); RED = "#b03030"
title = lambda ax, t, **k: ax.set_title(t, weight="bold", size=20, loc="left", **k)
T = np.linspace(56, 70, 400)


def descendgif():
    """冒頭：球が谷を下る"""
    P = descend(n=5); fr = [0, 1, 2, 3, 4, 5]
    def draw(fig, i):
        ax = fig.add_subplot(); ax.plot(T, J1(T), color=OR, lw=5); ax.plot(P[:i + 1], J1(P[:i + 1]), "o--", color="#999", ms=9, lw=2); ax.plot(P[i], J1(P[i]) + .16, "o", ms=26, color=BL, zorder=6)
        for t, c, s, ha in ((TF, BL, "予測 60 ℃", "left"), (Y, GR, "温度計 66 ℃", "left")): ax.axvline(t, color=c, ls=":", lw=3); ax.text(t + (-.2 if ha == "right" else .2), 6.3, s, color=c, weight="bold", ha=ha)
        ax.set(xlim=(56, 70), ylim=(0, 7), xlabel="温度 [℃]", ylabel="評価関数 $J$"); ax.set_title(f"{i} 回目　{P[i]:.1f} ℃　J = {J1(P[i]):.2f}", weight="bold", size=22)
    gif(OUT/"descend.gif", draw, fr, (8, 5.8), [1600, 1200, 1200, 900, 900, 3000], 48)


def valley():
    """1 節：二つの罰と合計"""
    fig, ax = plt.subplots(figsize=(8, 6.4), layout="constrained"); ax.plot(T, (T - TF)**2/2/PF, color=BL, label="予測値から離れた罰"); ax.plot(T, (T - Y)**2/2/R, color=GR, label="温度計の読みから離れた罰"); ax.plot(T, J1(T), color=OR, lw=5, label="合計 $J$")
    ax.plot(64.8, .9, "o", ms=17, color=RED, zorder=6); ax.annotate("いちばん低い所\n64.8 ℃", (64.8, 1.05), (64.3, 2.9), ha="center", color=RED, weight="bold", arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.5))
    ax.set(xlim=(56, 70), ylim=(0, 7.6), xlabel="温度 [℃]", ylabel="罰の大きさ"); ax.legend(frameon=False, loc="upper center"); save(fig, OUT/"valley.png")


def bell():
    """1 節：山の掛け算と、谷の足し算"""
    fig, axs = plt.subplots(2, 1, figsize=(8, 9), layout="constrained", sharex=True); N = lambda m, v: np.exp(-(T - m)**2/2/v); q = N(TF, PF)*N(Y, R)
    ax = axs[0]
    for v, c, s in ((N(TF, PF), BL, "予測"), (N(Y, R), GR, "温度計"), (q/q.max(), OR, "掛けた答え")): ax.plot(T, v, color=c, lw=5 if c == OR else 3, label=s)
    ax.set(ylim=(0, 1.35), yticks=(), ylabel="確からしさ"); ax.legend(frameon=False, loc="upper center", ncols=3); title(ax, "山を掛けて、いちばん高い所を探す"); ax = axs[1]
    ax.plot(T, (T - TF)**2/2/PF, color=BL); ax.plot(T, (T - Y)**2/2/R, color=GR); ax.plot(T, J1(T), color=OR, lw=5); ax.set(ylim=(0, 5.5), xlim=(56, 70), xlabel="温度 [℃]", ylabel="罰の大きさ"); title(ax, "谷を足して、いちばん低い所を探す")
    for a in axs: a.axvline(64.8, color=RED, ls="--", lw=2.5)
    axs[1].text(64.6, 4.7, "64.8 ℃", color=RED, weight="bold", ha="right"); save(fig, OUT/"bell.png")


def rod():
    """3 節：棒の温度"""
    d = np.load(ROOT/"results/va3/calc.npz"); X = x*1000; fig, ax = plt.subplots(figsize=(8, 6.4), layout="constrained"); ax.plot(X, xt, color="k", lw=5, alpha=.35, label="正解"); ax.plot(X, xf, "--", color=BL, label="予測（50 ℃）"); ax.plot(X, d["b"][-1], color=OR, lw=4, label="最小化した答え"); ax.plot(X[s], y, "o", ms=14, color=GR, mec="w", mew=2, zorder=6, label="温度計の読み")
    ax.set(xlim=(0, 1000), ylim=(5, 118), xlabel="左端からの距離 [mm]", ylabel="温度 [℃]"); ax.legend(frameon=False, loc="upper center", ncols=2, columnspacing=1); save(fig, OUT/"rod.png")


def two():
    """4 節：となり合う 2 点の谷。温度をそのまま動かす場合と、置きかえた場合"""
    B2 = 16*np.array([[1, .95], [.95, 1]]); Bi2, L2 = np.linalg.inv(B2), np.linalg.cholesky(B2); g1 = np.r_[1, 0]/4; H1 = Bi2 + np.outer([1, 0], g1); b1 = np.r_[6/4, 0]; H2 = np.eye(2) + L2.T @ np.outer([1, 0], [1, 0]) @ L2/4; b2 = L2.T @ b1
    fig, axs = plt.subplots(2, 1, figsize=(8, 12), layout="constrained")
    for ax, H_, b, lim, t, lab in ((axs[0], H1, b1, (-4, 11), "温度をそのまま動かす", ("左の点の、予測からの差 [℃]", "右の点の、予測からの差 [℃]")), (axs[1], H2, b2, (-2, 3), "変数を置きかえる", ("$v_1$", "$v_2$"))):
        w = np.linalg.eigvalsh(H_); step = 1/w[1] if t[0] == "温" else 2/(w[0] + w[1]); step = 1.8/w[1] if t[0] == "温" else step; z = [np.zeros(2)]
        for _ in range(12): z.append(z[-1] - step*(H_ @ z[-1] - b))
        z = np.array(z); m = np.linalg.solve(H_, b); G = np.linspace(*lim, 300); A, C = np.meshgrid(G, G); d = np.stack([A - m[0], C - m[1]], -1); J = np.einsum("...i,ij,...j", d, H_, d)/2; print(t, "軸の比", np.sqrt(w[1]/w[0]).round(1), "12 回後の残り", np.linalg.norm(z[-1] - m)/np.linalg.norm(m))
        ax.contour(A, C, J, levels=np.array([.02, .1, .3, .8, 1.6, 3, 5])*(1 if t[0] == "温" else 1), colors="#9bb", linewidths=2); ax.plot(z[:, 0], z[:, 1], "o-", color=OR, ms=8, lw=2.5); ax.plot(*z[0], "o", ms=15, color=BL, zorder=5); ax.plot(*m, "*", ms=26, color=RED, zorder=6); ax.set(aspect="equal", xlim=lim, ylim=lim, xlabel=lab[0], ylabel=lab[1]); title(ax, t)
    axs[0].text(-.6, -1.2, "出発", color=BL, weight="bold", va="top"); axs[0].text(5.3, 3.4, "答え", color=RED, weight="bold", va="top"); save(fig, OUT/"two.png")


def speed():
    d = np.load(ROOT/"results/va3/calc.npz"); fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); a, b = rms(d["a"] - d["k"]), rms(d["b"] - d["k"]); ax.plot(range(len(a)), a, color=RED, lw=4, label="温度をそのまま動かす"); ax.plot(range(len(b)), b, "o-", color=BL, lw=4, ms=11, label="変数を置きかえる", clip_on=False); ax.set(xlim=(0, 60), ylim=(0, 14.5), xlabel="繰り返しの回数", ylabel="答えとの差 [℃]"); ax.annotate("2 回で答えに着く", (2, .15), (9, 3.2), color=BL, weight="bold", arrowprops=dict(arrowstyle="-|>", color=BL, lw=2.5)); ax.legend(frameon=False, loc="upper right"); save(fig, OUT/"speed.png")


def radi():
    """5 節：放射温度計"""
    G = np.linspace(300, 1100, 800); fig, axs = plt.subplots(2, 1, figsize=(8, 10), layout="constrained", sharex=True); ax = axs[0]; o = gauss_newton()
    ax.plot(G, h(G), color=OR, lw=5, label="本当の関係"); ax.plot(G, h(TB) + dh(TB)*(G - TB), "--", color=BL, label="400 ℃ で引いた接線"); ax.axhline(h(TT), color=GR, ls=":", lw=3); ax.text(310, h(TT) + .06, "放射温度計の信号", color=GR, weight="bold"); ax.set(ylabel="信号", ylim=(0, 2.6)); ax.legend(frameon=False, loc="upper left"); title(ax, "温度と信号の関係は、曲線")
    ax = axs[1]; ax.plot(G[JR(G) < 34], JR(G)[JR(G) < 34], color=OR, lw=5, label="曲線のまま"); ax.plot(G, JL(G), "--", color=BL, label="接線に直したもの"); ax.axvline(TT, color="k", ls=":", lw=2.5, label="正解 700 ℃")
    for t, f, c, dx in ((697.5, JR, RED, -50), (o[1], JL, BL, 20)): ax.plot(t, f(t), "o", ms=16, color=c, zorder=6); ax.text(t + dx, f(t) - (.6 if dx < 0 else 3.6), f"{t:.0f} ℃", color=c, weight="bold", ha="right" if dx < 0 else "left")
    ax.set(xlim=(300, 1100), ylim=(0, 52), xlabel="温度 [℃]", ylabel="評価関数 $J$"); ax.legend(frameon=False, loc="upper right"); title(ax, "谷の底の位置が変わる"); save(fig, OUT/"radi.png")


def ans1():
    fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained"); J2 = lambda t: J1(t) + (t - Y)**2/2/R; ax.plot(T, J1(T), color="#999", label="温度計 1 本"); ax.plot(T, J2(T), color=OR, lw=5, label="温度計 2 本")
    for t, f, c, ha in ((64.8, J1, "#666", "right"), (588/9, J2, RED, "left")): ax.plot(t, f(t), "o", ms=16, color=c, zorder=5); ax.text(t + (-.5 if ha == "right" else .6), f(t) - .15, f"{t:.1f} ℃", color=c, weight="bold", ha=ha, va="top")
    ax.set(xlim=(58, 71), ylim=(0, 7), xlabel="温度 [℃]", ylabel="評価関数 $J$"); ax.legend(frameon=False, loc="upper center"); save(fig, OUT/"ans1.png")


def ans2():
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); G = np.linspace(48, 80, 400); P = descend(7., 4); ax.plot(G, J1(G), color="#999", lw=4); ax.plot(P, J1(P), "o--", color=RED, ms=13, lw=2.5)
    for i, t in enumerate(P): ax.text(t + (-.7 if t < 64.8 else .7), J1(t), f"{i} 回目 {t:.1f} ℃", color=RED, weight="bold", ha="right" if t < 64.8 else "left", va="center")
    ax.set(xlim=(44, 86), ylim=(0, 25), xlabel="温度 [℃]", ylabel="評価関数 $J$"); title(ax, "歩幅 7 では、谷を飛び越えて離れていく"); save(fig, OUT/"ans2.png")


for f in sys.argv[1:] or ("descendgif", "valley", "bell", "rod", "two", "speed", "radi", "ans1", "ans2"): globals()[f]()
