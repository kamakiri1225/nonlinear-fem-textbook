"""アンサンブルカルマンフィルタの章の図。先に en_openfoam.py を流す。
  python en_figs.py <oi/results フォルダ> <104 の results フォルダ> [関数名 ...]"""
import sys
from story import *
from en_calc import hand, twin, kf_sd, MEM
from en_rod import run_en, kf_aug, start, N, SEN
OUT = ROOT / "fig/ensemble"; OUT.mkdir(exist_ok=True); SRC, S104 = Path(sys.argv[1]), Path(sys.argv[2]); RED = "#b03030"
load = lambda p: np.loadtxt(p, delimiter=",", skiprows=1 if "axial" in str(p) else 0)[:, 1:]; TR = load(SRC / "truth/axial_temperature_history.csv")


def four():
    m, d, C, K, A = hand(); fig, ax = plt.subplots(figsize=(8, 7.4), layout="constrained"); ax.axvline(45, color=GR, lw=3, ls="--"); ax.text(45.1, 33.2, "温度計\n45 ℃", color=GR, weight="bold", va="bottom")
    for a, b in zip(MEM, A): ax.annotate("", b[::-1], a[::-1], arrowprops=dict(arrowstyle="-|>", color="#999", lw=2.5, mutation_scale=20, shrinkA=9, shrinkB=9))
    ax.plot(MEM[:, 1], MEM[:, 0], "o", ms=17, color=BL, label="予測した 4 本"); ax.plot(A[:, 1], A[:, 0], "o", ms=17, color=OR, label="直した 4 本"); ax.plot(*m[::-1], "D", ms=22, mew=3.5, mfc="none", color=BL, label="予測の平均", ls="none"); ax.plot(*A.mean(0)[::-1], "D", ms=26, mew=3.5, mfc="none", color="k", label="直した後の平均", ls="none")
    for i, a in enumerate(MEM): ax.text(a[1] - .25, a[0] + .3, i + 1, color=BL, weight="bold", ha="right")
    ax.set(xlim=(37, 47), ylim=(33, 41.6), xticks=range(38, 48, 2), yticks=range(34, 42, 2), xlabel="位置 3 の温度 [℃]（温度計あり）", ylabel="位置 2 の温度 [℃]（温度計なし）"); ax.legend(frameon=False, loc="upper left", ncols=2, columnspacing=1., markerscale=.7); save(fig, OUT / "four.png")


def size():
    ns = [3, 5, 10, 20, 50, 100, 300]; v = np.array([twin(n) for n in ns]); k = kf_sd()
    def ticks(ax): ax.set_xscale("log"); ax.set_xlabel("メンバーの数（目盛りは対数）"); ax.set_xticks(ns, ns); ax.minorticks_off()
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
    ax.axhline(k, color="k", lw=2.5, ls="--"); ax.text(330, k - .012, "カルマンフィルタの予想", ha="right", va="top"); ax.plot(ns, v[:, 0], "o-", color=OR, ms=11, label="実際の誤差"); ax.plot(ns, v[:, 1], "s-", color=BL, ms=10, label="メンバーの散らばりから予想した誤差"); ax.set(ylim=(.68, 1.09), yticks=(.7, .8, .9, 1.), ylabel="誤差 [℃]"); ax.legend(frameon=False, loc="upper right"); ax.set_title("実際の誤差と、散らばりから予想した誤差", weight="bold", size=20, loc="left"); ticks(ax); save(fig, OUT / "size.png")
    rng = np.random.default_rng(0); c = [np.std([np.corrcoef(rng.normal(size=(n, 2)).T)[0, 1] for _ in range(4000)]) for n in ns]; fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); ax.plot(ns, c, "o-", color=RED, ms=11); ax.set(ylim=(0, .8), ylabel="見せかけの相関の標準偏差"); ticks(ax); ax.set_title("無関係な 2 点に出る、偶然の相関", weight="bold", size=20, loc="left"); save(fig, OUT / "size_corr.png"); print("本数", ns, "\n", v.T.round(3), "\n相関", np.round(c, 3), "KF", k)


def cloud():
    fc = []; _, _, an = run_en(TR, 20, infl=1.02, fc=fc); y = TR[:, SEN[0]] + np.random.RandomState(42).randn(180, 2)[:, 0] * .05; ks = (0, 1, 2, 5, 11); fr = []
    for k in ks: fr += [(k, "① 予測", fc[k], None, None), (k, "② 修正", an[k], fc[k], y[k])]
    def draw(fig, f):
        k, st, X, old, yy = f; ax = fig.add_subplot(); c = OR if yy else BL; x = lambda Z: Z[:, SEN[0]] - y[k]; ax.axhline(120, color="k", lw=2.5, ls="--"); ax.text(.97, 123, "正解 120", va="bottom", ha="right"); ax.axvline(0, color=GR, lw=3)
        if yy: ax.plot(x(old), old[:, N], "o", ms=9, color=BL, alpha=.3)
        ax.plot(x(X), X[:, N], "o", ms=12, color=c); ax.text(.03, 6, "温度計の読み", color=GR, weight="bold", va="bottom"); m = X[:, N].mean(); ax.set(xlim=(-1, 1), ylim=(0, 200), xticks=(-1, -.5, 0, .5, 1), yticks=range(0, 201, 40), xlabel="34 mm の位置の温度 − 温度計の読み [℃]", ylabel="加熱の温度勾配 [℃/m]"); ax.set_title(f"{5*(k+1)} 秒　{st}　勾配の平均 {m:.0f} ℃/m", size=20, weight="bold", color=c)
    gif(OUT / "cloud.gif", draw, fr, (8, 6), [1800, 2400] * 4 + [1800, 4000]); fig = plt.figure(figsize=(8, 6), layout="constrained"); draw(fig, fr[1]); save(fig, OUT / "cloud.png")
    for f in fr: print(5 * (f[0] + 1), f[1], "g", f[2][:, N].mean().round(1), "±", f[2][:, N].std(ddof=1).round(1), "相関", np.corrcoef(f[2][:, [SEN[0], N]].T)[0, 1].round(2), "T", f[2][:, SEN[0]].mean().round(3), "y", f[4])


def grad():
    d = np.load(ROOT / "results/en/enkf.npz"); H, m, s = d["members"], d["mean"], d["sd"]; kf = load(ROOT / "results/kf/T.csv"); G0 = start(20, np.random.default_rng(0))[:, N].mean(); t = np.arange(1, 181) * 5; fig, axs = plt.subplots(2, 1, figsize=(8, 10.4), layout="constrained", sharex=True)
    for ax in axs: [ax.axvspan(a, b, color="#fdebd8", lw=0) for a, b in ((0, 450), (600, 900))]
    ax = axs[0]; ax.plot(np.r_[0, t], np.vstack([np.full((1, 20), np.nan), H[:, :, N]]), color="#999", lw=1.2); ax.plot([], [], color="#999", lw=2, label="20 本のメンバー"); ax.plot(np.r_[0, t], np.r_[G0, m[:, N]], color=OR, lw=4.5, label="平均（推定値）"); ax.axhline(120, color="k", lw=2.5, ls="--", label="正解 120 ℃/m"); ax.set(ylim=(60, 150), yticks=range(60, 151, 30), ylabel="加熱の温度勾配 [℃/m]"); ax.legend(frameon=False, loc="lower right"); ax.set_title("推定した加熱の温度勾配", weight="bold", size=20, loc="left")
    ax = axs[1]; ax.axhline(0, color="k", lw=1.5); ax.plot(t, kf[:, 0] - TR[:, 0], color="#888", lw=2.5, label="前の章のカルマンフィルタ（見込む）"); ax.plot(t, m[:, 0] - TR[:, 0], color=OR, lw=4, label="アンサンブルカルマンフィルタ"); ax.set(xlim=(0, 900), ylim=(-1., 1.35), xticks=range(0, 901, 150), yticks=(-1, -.5, 0, .5, 1), ylabel="正解との差 [℃]", xlabel="時刻 [秒]　（色付きの時間は加熱中）"); ax.legend(frameon=False, loc="upper left"); ax.set_title("左端に最も近いセルの温度", weight="bold", size=20, loc="left"); save(fig, OUT / "grad.png")
    rm = lambda e: np.sqrt((e**2).mean()); e = m[:, :N] - TR; print("棒", rm(e[119:]), "左端", rm(e[119:, 0]), "予想", rm(s[119:, 0]), "214 mm", rm(e[119:, 28]), "g", [(5 * (k + 1), m[k, N].round(1), s[k, N].round(1)) for k in (0, 1, 5, 11, 89, 179)], "34 mm の残差の符号は n2.py"); a, b = kf_aug(TR); print("厳密 棒", rm(a[119:, :N] - TR[119:]), "左端", rm(a[119:, 0] - TR[119:, 0]), "g", a[-1, N], b[-1, N])


def power():  # 履歴の散らばりは 5 で割った標準偏差なので、4 で割った値に直す
    d = np.loadtxt(S104 / "openfoam_fem_enkf_history.csv", delimiter=",", skiprows=1); t, q, s = d[:, 0], d[:, 3], d[:, 4] * 1.25**.5; fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); ax.axvspan(0, 300, color="#fdebd8", lw=0); ax.axhline(15, color="k", lw=2.5, ls="--", label="正解 15 W"); ax.errorbar(t, q, s, fmt="o-", color=OR, lw=3, ms=10, capsize=8, capthick=3, label="5 本の平均と標準偏差"); ax.set(xlim=(-15, 615), ylim=(4, 19), xticks=range(0, 601, 100), yticks=(5, 10, 15), xlabel="時刻 [秒]　（色付きの時間は加熱中）", ylabel="加熱中の発熱量の推定 [W]"); ax.legend(frameon=False, loc="lower right"); save(fig, OUT / "power.png")


def cylinder():
    from PIL import Image, ImageDraw, ImageFont
    ft = next(p for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc") if Path(p).exists()); d = np.loadtxt(S104 / "openfoam_fem_enkf_history.csv", delimiter=",", skiprows=1); ff = []
    for t in range(0, 601, 60):
        im = Image.new("RGB", (800, 860), "white"); im.paste(Image.open(ROOT / f"results/pv_cyl/c{t:04d}.png").convert("RGB").resize((800, 660), Image.LANCZOS), (0, 96)); g = ImageDraw.Draw(im); put = lambda x, y, s, z=26, c="#1e1e1e": g.text((x, y), s, font=ImageFont.truetype(ft, z), fill=c, anchor="mm")
        put(400, 28, "はじめ：5 本の温度はばらばら" if t == 0 else f"{t} 秒　温度計と変位計で直した後", 30); put(400, 68, f"発熱量の推定 {d[t // 60, 3]:.2f} ± {d[t // 60, 4] * 1.25**.5:.2f} W（正解 15 W）", 25, "#c85519")
        for k in range(6): put(135 + 265 * (k % 3), 112 + 330 * (k // 3), "正解" if k == 0 else f"メンバー {k}", 25, "#1e1e1e" if k == 0 else BL)
        c = (matplotlib.colormaps["turbo"](np.linspace(0, 1, 360))[:, :3] * 255).astype(np.uint8); im.paste(Image.fromarray(np.repeat(c[None], 20, 0)), (220, 780))
        for v, l in ((15, "15 以下"), (20, "20"), (25, "25"), (30, "30 以上")): put(220 + 24 * (v - 15), 822, l, 24)
        put(655, 790, "℃", 25); ff.append(im)
    save_gif(OUT / "cylinder.gif", ff, [3000] + [900] * 9 + [3500], 56); ff[1].save(OUT / "cylinder_60.png")


if __name__ == "__main__":
    for f in sys.argv[3:] or "four size cloud grad power cylinder".split(): print("==", f); globals()[f]()
