"""カルマンフィルタの章の図。先に kf_calc.py、kf_openfoam.py、kf_errcase.py、pv_kf.py を流す。
  python kf_figs.py <oi/results フォルダ> [関数名 ...]"""
import sys
from PIL import Image, ImageDraw, ImageFont
from story import *
from kf_calc import one, update, forecast, twin, XF, PF, IN, M
from kf_rod import heat
OUT = ROOT / "fig/kalman"; OUT.mkdir(exist_ok=True); SRC = Path(sys.argv[1]); RED = "#b03030"
FT = next(p for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc") if Path(p).exists())


def loop():
    fig, ax = blank(6.6, (0, 6.6), (0, 8))
    def card(y, h, t, a, b, c):
        ax.add_patch(matplotlib.patches.FancyBboxPatch((.35, y), 5.9, h, boxstyle="round,pad=.05,rounding_size=.18", fc="w", ec=c, lw=4)); ax.text(.65, y + h - .42, t, color=c, weight="bold", size=22, va="center"); ax.text(.65, y + h - 1.05, a, va="center"); ax.text(.65, y + h - 1.6, b, va="center")
    card(4.15, 2.0, "① 予測　計算で先へ進める", "温度：2 秒後の温度を計算する", "誤差：どれくらい外れるかも計算する", BL); card(.45, 2.0, "② 修正　温度計の読みで直す", "温度：読みとの差を反映する", "誤差：測った分だけ小さくする", GR)
    arrow(ax, (3.3, 4.02), (3.3, 2.6), lw=5); ax.text(3.55, 3.3, "予測した温度と誤差", va="center", color=OR, weight="bold"); ax.annotate("", (6.4, 5.1), (6.4, 1.4), arrowprops=dict(arrowstyle="-|>", lw=5, color=OR, mutation_scale=24, connectionstyle="arc3,rad=.45")); ax.text(7.55, 3.3, "次\nの\n時\n刻", ha="center", va="center", color=OR, weight="bold"); save(fig, OUT / "loop.png")


def hill():
    v = one(); fr = [("はじめ：60 ℃、標準偏差 4 ℃", (60, 4.), None, None)]; T, p = 60., 16.; ys = (50, 46, 45)
    for n, (Tf, pf, k, Ta, pa) in enumerate(v):
        fr += [(f"{n+1} 回目 ① 予測：{Tf:.1f} ℃、標準偏差 {pf**.5:.1f} ℃", (Tf, pf**.5), (T, p**.5), None), (f"{n+1} 回目 ② 修正：{Ta:.1f} ℃、標準偏差 {pa**.5:.1f} ℃", (Ta, pa**.5), (Tf, pf**.5), ys[n])]; T, p = Ta, pa
    x = np.linspace(36, 74, 700)
    def draw(fig, f):
        t, new, old, y = f; ax = fig.add_subplot(); c = OR if y else BL
        if old: ax.plot(x, pdf(x, *old), color="#999" if not y else BL, lw=2.5, ls=":" if not y else "-"); i = pdf(old[0], *old); ax.text(old[0] + 1.1 * old[1] + .4, i * .62, "前の推定" if not y else "予測", color="#777" if not y else BL, weight="bold")
        ax.fill_between(x, pdf(x, *new), color=c, alpha=.25, lw=0); ax.plot(x, pdf(x, *new), color=c, lw=4)
        if y: ax.plot([y], [.008], "s", ms=15, color=GR, zorder=6); ax.text(y + .8 if y != 45 else y + .9, .012, f"温度計 {y} ℃", color=GR, weight="bold", bbox=dict(fc="w", ec="none", alpha=.8, pad=1))
        ax.set(xlim=(36, 74), ylim=(0, .36), yticks=[], xticks=range(40, 75, 5), xlabel="部品の温度 [℃]", ylabel="確からしさ"); ax.set_title(t, size=20, weight="bold")
    gif(OUT / "hill.gif", draw, fr, (8, 5.4), [2200, 2600, 2600, 2000, 2000, 2000, 3800]); fig = plt.figure(figsize=(8, 5.4), layout="constrained"); draw(fig, fr[2]); save(fig, OUT / "hill.png")


def gain():
    n = 14; a, b = one(ys=[50.] * n), one(ys=[50.] * n, q=0.); fig, axs = plt.subplots(2, 1, figsize=(8, 9.2), layout="constrained"); ax = axs[0]
    xs, v = [0], [16.]
    for i, r in enumerate(a[:8]): xs += [i + .96, i + 1.04]; v += [r[1], r[4]]
    ax.plot(xs, v, color="#999", lw=2); ax.plot([0], [16], "o", color="k", ms=10); ax.plot(np.arange(8) + .96, a[:8, 1], "o", color=BL, ms=12, label="① 予測した後"); ax.plot(np.arange(8) + 1.04, a[:8, 4], "o", color=OR, ms=12, label="② 修正した後"); ax.text(.3, 16, "はじめ 16", va="center")
    ax.set(xlim=(-.3, 8.4), ylim=(0, 18), xticks=range(9), yticks=(0, 5, 10, 15), ylabel="誤差の分散 [℃²]"); ax.set_title("分散は、増えたり減ったりしながら落ち着く", size=20, weight="bold"); ax.legend(frameon=False, loc="upper right")
    ax = axs[1]; ax.plot(range(1, n + 1), a[:, 2], "o-", color=OR, ms=10); ax.plot(range(1, n + 1), b[:, 2], "s--", color=BL, ms=9); ax.text(8, .41, "モデル誤差あり（$Q=1$）", color=OR, weight="bold"); ax.text(6.4, .16, "モデル誤差なし（$Q=0$）", color=BL, weight="bold")
    ax.set(xlim=(0, n + .4), ylim=(0, .9), xticks=range(0, n + 1, 2), yticks=(0, .2, .4, .6, .8), xlabel="温度計を読んだ回数", ylabel="カルマンゲイン $K$"); ax.set_title("温度計の読みを反映する割合", size=20, weight="bold"); save(fig, OUT / "gain.png")


def matrix():
    xa, Pa, _ = update(XF, PF, 45); Pf = forecast(xa, Pa, .5 * IN)[1]; fig, ax = blank(11.4, (11.7, -1.35), (-1.45, 4.55))
    for y0, P, t, c in ((0, Pa, "修正した直後の誤差の共分散 $P^a$", OR), (6.55, Pf, "2 秒後の予測の誤差の共分散 $P^f$", BL)):
        ax.text(-1.3, y0 - 1.0, t, weight="bold", color=c, size=21, va="center")
        for i in range(4):
            ax.text(i, y0 - .55 + .02, i + 1, ha="center", va="center", color="#555", weight="bold"); ax.text(-.75, y0 + i * .98 + .15, i + 1, ha="center", va="center", color="#555", weight="bold")
            for j in range(4): q = P[i + 1, j + 1]; ax.add_patch(Rectangle((j - .48, y0 + i * .98 - .33), .96, .94, fc=colormaps["Blues"](q / 11), ec="#ccc")); ax.text(j, y0 + i * .98 + .15, f"{q:.2f}", ha="center", va="center", size=21, weight="bold" if i == j else None)
    ax.annotate("", (1.5, 5.15), (1.5, 3.75), arrowprops=dict(arrowstyle="-|>", lw=6, color=OR, mutation_scale=28, shrinkA=0, shrinkB=0)); ax.text(1.75, 4.4, r"$M P^a M^{\mathsf{T}}+Q$", va="center", size=24, color=OR); ax.text(1.5, 11.0, "単位は ℃²。数字 1〜4 は位置の番号", ha="center", va="center"); save(fig, OUT / "matrix.png")


def compare():
    S, sd, Ks = twin(.3); t = np.arange(31) * 2; fig, axs = plt.subplots(2, 1, figsize=(8, 9.4), layout="constrained", sharex=True)
    for ax, i, ti in zip(axs, (3, 2), ("温度計のある位置 3", "温度計のない位置 2")):
        ax.plot(t, S["none"][:, i], color=BL, label="計算だけ"); ax.plot(t, S["fixed"][:, i], "--", color="#888", label="割合を固定"); ax.plot(t, S["kf"][:, i], color=OR, lw=5, label="カルマンフィルタ"); ax.plot(t[::2], sd[::2, i], "o", color="k", ms=6, label="フィルタが予想した誤差", zorder=6)
        ax.set(xlim=(0, 60), ylim=(0, 4.3), ylabel="誤差の大きさ [℃]"); ax.set_title(ti, loc="left", weight="bold", size=20)
    axs[0].legend(frameon=False, loc="upper right"); axs[1].set_xlabel("時刻 [秒]"); save(fig, OUT / "compare.png"); print("60 秒 位置1〜4", {k: v[-1, 1:5].round(2) for k, v in S.items()}, sd[-1, 1:5].round(2), "K", Ks[[0, -1]].round(3))


NAMES = ("最適内挿法", "カルマン（加熱の間違いを見込まない）", "カルマン（加熱の間違いを見込む）"); COL = ("#555555", RED, "#d9661f")


def rods():
    put = lambda d, xy, s, z=25, c="#1e1e1e", a="lm": d.text(xy, s, font=ImageFont.truetype(FT, z), fill=c, anchor=a)
    def frame(t):
        im = Image.new("RGB", (800, 480), "white"); d = ImageDraw.Draw(im); put(d, (20, 28), f"{t} 秒　正解との差の大きさ", 29); p = Image.open(ROOT / f"results/pv_kf/e{t:04d}.png").convert("RGB").resize((800, 300), Image.LANCZOS)
        for k in range(3): im.paste(p.crop((0, 93 * k + (18 if k else 10), 800, 93 * (k + 1) + 18)), (0, 88 + 112 * k)); 
        for k in range(3): put(d, (78, 78 + 112 * k), NAMES[k], 24, COL[k])
        c = (matplotlib.colormaps["turbo"](np.linspace(0, 1, 300))[:, :3] * 255).astype(np.uint8); im.paste(Image.fromarray(np.repeat(c[None], 18, 0)), (250, 428))
        for v in (0, .5, 1): put(d, (250 + 300 * v, 462), f"{v:g}" + (" 以上" if v == 1 else ""), 22, a="mm")
        put(d, (562, 437), "℃", 23); return im
    ff = [frame(t) for t in [5] + list(range(60, 901, 60))]; save_gif(OUT / "rods.gif", ff, [800] + [450] * 14 + [3500], 96); ff[-1].save(OUT / "rods_900.png")


def history():
    r = lambda p: np.loadtxt(p, delimiter=",", skiprows=1 if "axial" in str(p) else 0)[:, 1:]; T = r(SRC / "truth/axial_temperature_history.csv"); D = [r(SRC / "with_da/axial_temperature_history.csv"), r(ROOT / "results/kf_over/T.csv"), r(ROOT / "results/kf/T.csv")]; t = np.arange(1, 181) * 5
    fig, axs = plt.subplots(2, 1, figsize=(8, 10.4), layout="constrained", sharex=True)
    for ax, i, ti, yl in zip(axs, (0, 28), ("左端に最も近いセル（左端から約 4 mm）", "温度計のない場所（左端から 214 mm）"), ((-1.7, .9), (-.45, .45))):
        for a, b in ((0, 450), (600, 900)): ax.axvspan(a, b, color="#fdebd8", lw=0)
        ax.axhline(0, color="k", lw=1.5)
        for d, n, c, ls in zip(D, NAMES, COL, ("--", "-", "-")): ax.plot(t, d[:, i] - T[:, i], ls, color=c, lw=3.5, label=n)
        ax.set(xlim=(0, 900), ylim=yl, xticks=range(0, 901, 150), ylabel="正解との差 [℃]"); ax.set_title(ti, loc="left", weight="bold", size=20)
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper left", frameon=False); axs[1].set_xlabel("時刻 [秒]　（色付きの時間は加熱中）"); save(fig, OUT / "history.png")


if __name__ == "__main__":
    for f in sys.argv[2:] or "loop hill gain matrix compare rods history".split(): globals()[f]()
