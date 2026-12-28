"""四次元変分法の章の図。先に va4_calc.py を流す。
  python va4_figs.py [関数名 ...]"""
import sys
from va4_calc import *
from figstyle import *
for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc"):
    if Path(p).exists(): font_manager.fontManager.addfont(p)
OUT = ROOT/"fig/var4"; OUT.mkdir(exist_ok=True); RED = "#b03030"; X = x*1000
res = lambda: np.load(ROOT/"results/va4/calc.npz")
title = lambda ax, t, **k: ax.set_title(t, weight="bold", size=20, loc="left", **k)


def back():
    """冒頭：繰り返すたびに、0 秒の温度が正解に近づく"""
    d = res(); ids = [0, 1, 3, 10, len(d["h"]) - 1]
    def draw(fig, i):
        v = d["h"][i]; gs = fig.add_gridspec(2, 1, height_ratios=(1, 2.2)); ax = fig.add_subplot(gs[0])
        for yy, w, s_, c_ in ((1, ut, "正解", "k"), (0, v, "推定", OR)): ax.imshow(w[None], extent=(0, 300, yy - .3, yy + .3), aspect="auto", cmap="turbo", vmin=20, vmax=100, interpolation="bilinear"); ax.text(-5, yy, s_, ha="right", va="center", color=c_, weight="bold")
        ax.plot(X[sp], [0]*3, "o", ms=13, color="w", mec=GR, mew=4); ax.set(xlim=(0, 300), ylim=(-.45, 1.45)); ax.axis("off"); ax.set_title(f"{i} 回直した、0 秒の温度", weight="bold", size=22)
        ax = fig.add_subplot(gs[1]); ax.plot(X, ut, color="k", lw=5, alpha=.35, label="正解"); ax.plot(X, v, color=OR, lw=4, label="推定"); ax.plot(X[sp], [-24]*3, "^", ms=15, color=GR, label="温度計の位置", clip_on=False); ax.set(xlim=(0, 300), ylim=(-28, 118), xlabel="左端からの距離 [mm]", ylabel="0 秒の温度 [℃]"); ax.legend(frameon=False, loc="upper left")
    gif(OUT/"back.gif", draw, ids, (8, 8.4), [1800, 1400, 1400, 1400, 3500], 72)


def hand():
    """2 節：初めの推定と答えの、温度差の変化"""
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
    for u0, c_, s_ in ((40, BL, "初めの推定から計算"), (55.95, OR, "直した答えから計算")): ax.plot([0, 1, 2], one(u0)[2], "o-", color=c_, ms=13, lw=4, label=s_)
    for k, v in OB.items(): ax.plot([k, k], [one(40)[2][k], v], ":", color=RED, lw=4); ax.plot(k, v, "s", ms=15, color=GR, zorder=6, label="温度計の読み" if k == 1 else None); ax.text(k - .05, (one(40)[2][k] + v)/2, f"差 {one(40)[2][k] - v:.1f}".replace("-", "−"), color=RED, weight="bold", ha="right", va="center")
    ax.text(.06, 56.5, "55.9 ℃", color=OR, weight="bold"); ax.text(.02, 36.5, "40 ℃", color=BL, weight="bold", va="top"); ax.set(xlim=(-.15, 2.25), ylim=(15, 72), xticks=(0, 1, 2), xlabel="刻み", ylabel="空気との温度差 [℃]"); ax.legend(frameon=False, loc="upper right"); save(fig, OUT/"hand.png")


def flow():
    """2 節：前へ計算して、差を後ろへ運ぶ"""
    fig, ax = plt.subplots(figsize=(8, 7.6), layout="constrained"); xs = (1.1, 4, 6.9)
    def box(xx, yy, s_, c_, w=1.75, h_=.95): ax.add_patch(plt.Rectangle((xx - w/2, yy - h_/2), w, h_, fc="w", ec=c_, lw=3.5, zorder=4)); ax.text(xx, yy, s_, ha="center", va="center", color=c_, weight="bold", size=19, zorder=5)
    ax.text(.1, 7.5, "① 前へ計算する", color=BL, weight="bold", size=20); ax.text(.1, .0, "③ 差を足しながら、後ろへ運ぶ", color=OR, weight="bold", size=20)
    for xx, v in zip(xs, ("$u_0=40$", "$u_1=32$", "$u_2=25.6$")): box(xx, 6.5, v, BL)
    for a, b in zip(xs, xs[1:]): arrow(ax, (a + .92, 6.5), (b - .95, 6.5), BL); ax.text((a + b)/2, 6.75, "×0.8", ha="center", color=BL); arrow(ax, (b - .95, 1.2), (a + .95, 1.2), OR); ax.text((a + b)/2, 1.45, "×0.8", ha="center", color=OR)
    for xx, k, dd in ((4, 1, "差 −12"), (6.9, 2, "差 −11.4")): box(xx, 4.9, f"読み {OB[k]:.0f}", GR); ax.text(xx + .12, 3.6, dd, color=RED, weight="bold", va="center"); arrow(ax, (xx, 4.4), (xx, 1.72), RED); ax.plot([xx, xx], [5.4, 6.02], color=GR, lw=3)
    for xx, v in zip(xs, ("$\\lambda_0=-16.9$", "$\\lambda_1=-21.1$", "$\\lambda_2=-11.4$")): box(xx, 1.2, v, OR, 1.9)
    ax.text(.1, 3.6, "② 差を出す", color=RED, weight="bold", size=20, va="center"); ax.set(xlim=(0, 8.6), ylim=(-.4, 8)); ax.axis("off"); save(fig, OUT/"flow.png")


def cost():
    """3 節：傾きを求めるのに必要な計算の回数"""
    fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained"); N = np.array([1, 10, 100, 1e3, 1e4, 1e5, 1e6]); ax.loglog(N, N + 1, "o-", color=RED, ms=10, lw=4); ax.loglog(N, N*0 + 2, "o-", color=BL, ms=10, lw=4); ax.text(1.5e4, 2e2, "1 点ずつ動かす", color=RED, weight="bold", ha="left"); ax.text(1.5e2, 4, "前へ 1 回、後ろへ 1 回", color=BL, weight="bold"); ax.set(xlabel="棒を分けた点の数", ylabel="必要な計算の回数", ylim=(1, 3e6), xticks=(1, 1e2, 1e4, 1e6), yticks=(1, 1e2, 1e4, 1e6)); ax.set_xticklabels(("1", "100", "1 万", "100 万")); ax.set_yticklabels(("1", "100", "1 万", "100 万")); ax.minorticks_off(); save(fig, OUT/"cost.png")


def check():
    """4 節：傾きの確かめ"""
    c_ = res()["chk"]; fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); ax.loglog(c_[:8, 0], c_[:8, 1], "o-", color=BL, ms=12, lw=4); ax.invert_xaxis(); ax.set(xlabel="動かした大きさ $\\epsilon$", ylabel="比と 1 の差"); ax.text(3e-2, 1e-6, "1/10 にすると、\n差も 1/10 になる", color=BL, weight="bold", ha="left"); save(fig, OUT/"check.png")


def start():
    """5 節：温度計 3 本と 4 本（予想の前に結果が見えないように、図を分ける）"""
    d = res()
    for v, pos, c_, t, f in ((d["ua"], POS, OR, "温度計 3 本の答え", "start"), (d["m4"], (.05, .15, .2, .25), BL, "200 mm に 1 本足した答え", "start_4")):
        fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); ax.plot(X, ut, color="k", lw=5, alpha=.35, label="正解"); ax.plot(X, ub, "--", color="#777", label="初めの推定"); ax.plot(X, v, color=c_, lw=4, label="4DVar"); ax.plot(np.array(pos)*1000, [-24]*len(pos), "^", ms=15, color=GR, clip_on=False, label="温度計の位置")
        i = v.argmax(); ax.plot(X[i], v[i], "o", ms=12, color=c_, zorder=6); ax.annotate(f"{v[i]:.0f} ℃", (X[i], v[i]), (X[i], v[i] - 14) if v[i] < 80 else (X[i] + 20, v[i] + 5), color=c_, weight="bold", ha="center" if v[i] < 80 else "left")
        ax.set(xlim=(0, 300), ylim=(-28, 118), ylabel="0 秒の温度 [℃]", xlabel="左端からの距離 [mm]"); title(ax, t); ax.legend(frameon=False, loc="upper left"); save(fig, OUT/f"{f}.png")


def kfvs():
    """6 節：カルマンフィルタと 4DVar の誤差"""
    d = res(); t = np.arange(31)*10; fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(t, rms(d["uk"] - U[:31]), color=BL, lw=4, label="カルマンフィルタ"); ax.plot(t, rms(d["u4"] - U[:31]), "--", color=OR, lw=4, label="4DVar"); [ax.axvline(10*k, ymax=.04, color=GR, lw=4) for k in KS]; ax.plot([], [], color=GR, lw=4, label="温度計を読んだ時刻"); ax.annotate("300 秒では同じ", (298, .7), (215, 8), color="k", weight="bold", ha="center", arrowprops=dict(arrowstyle="-|>", lw=2.5)); ax.set(xlim=(0, 303), ylim=(0, 29), xlabel="時刻 [秒]", ylabel="棒全体の誤差 [℃]"); ax.legend(frameon=False, loc="upper right"); save(fig, OUT/"kfvs.png")


def wave():
    """7 節：細かい凹凸ほど早く消える"""
    fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained"); al = 50/(7850*480); xx = np.linspace(0, 600, 1200)
    for i, (l, c_) in enumerate(((600, BL), (200, OR), (100, RED))): f = lambda t: np.exp(-al*(2*np.pi/l*1e3)**2*t); b = (2 - i)*2.6; ax.plot(xx, b + np.cos(2*np.pi*xx/l), color="#bbb", lw=2.5); ax.plot(xx, b + f(60)*np.cos(2*np.pi*xx/l), color=c_, lw=4); ax.text(615, b, f"波長 {l} mm\n{f(60)*100:.0f} % 残る", color=c_, weight="bold", va="center")
    ax.set(xlim=(0, 830), ylim=(-1.3, 6.5), yticks=(), xticks=(0, 200, 400, 600), xlabel="左端からの距離 [mm]"); ax.spines["left"].set_visible(False); title(ax, "60 秒後の温度の波（灰色は 0 秒）"); save(fig, OUT/"wave.png")


def late():
    """7 節：測り始めが遅いと戻れない"""
    d = res(); fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained"); ax.plot(range(6), d["le"], "o-", color=OR, ms=13, lw=4); ax.axhline(20, color="#777", ls="--"); ax.text(.0, 20.5, "測らない場合 20 ℃", color="#555"); ax.set(ylim=(0, 24), ylabel="0 秒の温度の誤差 [℃]", xlabel="測り始めた時刻 [秒]"); ax.set_xticks(range(6), d["lt"]); [ax.text(i, v - 2.3, f"{v:.1f}", ha="center", color=OR, weight="bold") for i, v in enumerate(d["le"])]; title(ax, "測り始めた時刻と、0 秒の温度の誤差"); save(fig, OUT/"late.png")


def jbar():
    """7 節：J の大きさで、モデルの間違いに気づく"""
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained"); ax.barh((1, 0), (16.1, 340), color=(BL, RED), height=.55); ax.axvline(15, color="k", ls="--", lw=2.5); ax.text(24, 1.42, "目安 15（読みの数の半分）", va="center"); ax.text(24, 1, "16", color=BL, weight="bold", va="center"); ax.text(333, 0, "340", color="w", weight="bold", va="center", ha="right"); ax.set(xlim=(0, 350), ylim=(-.5, 1.7), xlabel="最小にした後の $J$"); ax.set_yticks((1, 0), ("放射を\n入れたモデル", "放射を\n忘れたモデル")); save(fig, OUT/"jbar.png")


def ans1():
    fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained"); xs = (1.2, 4, 6.8)
    for xx, v in zip(xs, ("$\\lambda_0=-7.30$", "$\\lambda_1=-9.12$", "$\\lambda_2=-11.4$")): ax.add_patch(plt.Rectangle((xx - 1, .55), 2, .9, fc="w", ec=OR, lw=3.5)); ax.text(xx, 1, v, ha="center", va="center", color=OR, size=20)
    for a, b in zip(xs, xs[1:]): arrow(ax, (b - 1.02, 1), (a + 1.02, 1), OR); ax.text((a + b)/2, 1.2, "×0.8", ha="center", color=OR)
    arrow(ax, (6.8, 2.5), (6.8, 1.5), RED); ax.text(6.6, 2.3, "差 −11.4", color=RED, weight="bold", ha="right", va="center"); ax.text(4, .1, "読みがないので、足すものはない", ha="center", va="center", color="#555"); ax.set(xlim=(0, 8), ylim=(-.2, 2.7)); ax.axis("off"); save(fig, OUT/"ans1.png")


def ans2():
    fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained")
    for a, c_ in ((.8, BL), (.1, RED)): g = np.linspace(33.4, 46.6, 200) if a == .8 else np.linspace(20, 60, 200); f = lambda u: (u - 40)**2/200 + (a*a*(u - 40))**2/2; ax.plot(g, f(g), color=c_, lw=4, label=f"1 刻みで {a} 倍　標準偏差 {(.01 + a**4)**-.5:.1f} ℃")
    ax.set(xlim=(20, 60), ylim=(0, 18), xlabel="0 刻み目の温度差 [℃]", ylabel="$J$ の、底からの高さ"); ax.legend(frameon=False, loc="upper center"); save(fig, OUT/"ans2.png")


for f in sys.argv[1:] or ("back", "hand", "flow", "cost", "check", "start", "kfvs", "wave", "late", "jbar", "ans1", "ans2"): globals()[f]()
