"""拡張カルマンフィルタの章の図。先に ekf_calc.py を流す。  python ekf_figs.py [vtk tangent spread compare coef rods]"""
import sys
from PIL import Image, ImageDraw, ImageFont
from story import *
from ekf_calc import m, dm, ball, fine
OUT = ROOT / "fig/ekf"; OUT.mkdir(exist_ok=True); RES = ROOT / "results"; RED = "#b03030"
FT = next(p for p in ("/mnt/c/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/meiryob.ttc") if Path(p).exists())
TIMES = (0, 15, 30, 45, 60, 90, 120, 180, 240, 300, 420, 600)


def vtk():
    d = np.load(RES / "ekf_bars.npz"); W = RES / "ekf_vtk"; W.mkdir(exist_ok=True); x = d["x"]; nt = 40; th = np.linspace(0, 2 * np.pi, nt + 1); xs = np.linspace(0, .3, 121)
    for k, A in (("truth", d["tr"]), ("norad", d["X_norad"]), ("ekf", d["X_ekf"])):
        for t in TIMES:
            T = np.interp(xs, x, A[t // 5]); L = ["# vtk DataFile Version 3.0", "rod", "ASCII", "DATASET STRUCTURED_GRID", f"DIMENSIONS {len(xs)} {nt+1} 2", f"POINTS {len(xs)*(nt+1)*2} float"]
            L += [f"{a:.5f} {r*np.cos(b):.6f} {r*np.sin(b):.6f}" for r in (0, .005) for b in th for a in xs]; L += [f"POINT_DATA {len(xs)*(nt+1)*2}", "SCALARS T float 1", "LOOKUP_TABLE default"] + [f"{v:.2f}" for _ in range(2 * (nt + 1)) for v in T]
            (W / f"{k}_{t:04d}.vtk").write_text("\n".join(L) + "\n")


def tangent():
    T = np.linspace(400, 1000, 400); b = ball()
    def draw(fig, i):
        ax = fig.add_subplot(); T0 = b[i, 0]; ax.plot(T, m(T), color=BL, lw=5); ax.text(985, 690, "本当の関係", color=BL, weight="bold", ha="right", va="top")
        t = np.array([T0 - 190, T0 + 190]); ax.plot(t, m(T0) + dm(T0) * (t - T0), color=OR, lw=4); ax.plot([T0], [m(T0)], "o", ms=16, color=OR, mec="w", mew=2, zorder=6)
        ax.plot([T0, T0], [390, m(T0)], ":", color="#888", lw=2.5); ax.text(415, 805, f"{i+1} 回目の予測\n今の推定　{T0:.0f} ℃\n接線の傾き　{dm(T0):.2f}", va="top", color=OR, weight="bold", size=21, linespacing=1.6)
        ax.set(xlim=(400, 1000), ylim=(390, 830), xticks=range(400, 1001, 100), yticks=range(400, 801, 100), xlabel="今の温度 [℃]", ylabel="10 秒後の温度 [℃]"); ax.set_title("接線は、予測のたびに引き直す", size=21, weight="bold")
    gif(OUT / "tangent.gif", draw, range(3), (8, 6.6), [2600, 2600, 3200]); fig = plt.figure(figsize=(8, 6.6), layout="constrained"); draw(fig, 0); save(fig, OUT / "tangent.png")


def spread():
    z = np.random.default_rng(0).normal(size=400000); fig, axs = plt.subplots(2, 1, figsize=(8, 9.4), layout="constrained", sharex=True)
    for ax, sd in zip(axs, (50, 200)):
        v = fine(800 + sd * z)[0]; f0, fd = fine(800.); s = fd * sd; g = np.linspace(200, 1100, 700); h = ax.hist(v, 160, range=(200, 1100), density=True, color=LB, label="本当の関係で進めた 40 万個")[0]; ax.plot(g, pdf(g, f0, s), color=OR, lw=4, label="接線で予想した広がり"); ax.axvline(v.mean(), color=BL, lw=3, ls="--", label="実際の平均"); ax.axvline(f0, color=OR, lw=3, ls=":", label="接線で予想した平均")
        top = pdf(f0, f0, s); ax.set(xlim=(200, 1100), ylim=(0, top * 1.55), yticks=[], ylabel="確からしさ"); ax.set_title(f"初めの標準偏差 {sd} ℃", loc="left", weight="bold", size=20)
        ax.text(215, top * 1.25, f"平均のずれ\n{v.mean()-f0:+.0f} ℃".replace("-", "−"), color=BL, weight="bold", va="center", linespacing=1.5)
    axs[1].set_xlabel("10 秒後の温度 [℃]"); fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper left", frameon=False); save(fig, OUT / "spread.png")


NAMES = dict(none=("放射を入れた計算だけ（温度計なし）", "#777777", ":"), norad=("カルマンフィルタ（放射を無視）", RED, "--"), const=("カルマンフィルタ（一定の係数に直す）", BL, "-."), ekf=("拡張カルマンフィルタ", OR, "-"))
def compare():
    d = np.load(RES / "ekf_bars.npz"); t = np.arange(121) * 5; fig, ax = plt.subplots(figsize=(8, 7.6), layout="constrained")
    for k, (n, c, ls) in NAMES.items(): ax.plot(t, d["E_" + k], ls, color=c, lw=5 if k == "ekf" else 3.5, label=n)
    ax.plot(t[6::9], d["SD_ekf"][6::9], "o", color="k", ms=8, label="拡張カルマンフィルタが予想した誤差", zorder=6); ax.set(xlim=(0, 600), ylim=(0, 80), xticks=range(0, 601, 100), xlabel="時刻 [秒]", ylabel="誤差の大きさ [℃]"); fig.legend(*ax.get_legend_handles_labels(), loc="outside upper left", frameon=False); save(fig, OUT / "compare.png")


def coef():
    a, b = np.load(RES / "ekf_h.npz"), np.load(RES / "ekf_h_fix.npz"); t = np.arange(121) * 5; fig, axs = plt.subplots(2, 1, figsize=(8, 9.8), layout="constrained", sharex=True); ax = axs[0]; mu, s = a["h"].mean(0), a["s"].mean(0)
    ax.fill_between(t, mu - s, mu + s, color=OR, alpha=.25, lw=0); ax.plot(t, mu, color=OR, lw=4); ax.axhline(20, color="k", lw=2, ls="--"); ax.text(295, 21.2, "正解 20", weight="bold"); ax.text(100, 13.6, "帯は、フィルタが予想した\n標準偏差", color=OR, weight="bold", linespacing=1.5); ax.text(30, 7.6, "初めの推定 10", va="center", weight="bold")
    ax.set(ylim=(0, 30), ylabel="熱伝達率 [W/(m²K)]"); ax.set_title("推定した熱伝達率", loc="left", weight="bold", size=20); ax = axs[1]; r = lambda e: np.sqrt((e**2).mean(0))
    ax.plot(t, r(b["e"]), color=BL, ls="--"); ax.plot(t, r(a["e"]), color=OR, lw=4); ax.text(250, 17.6, "10 のまま直さない", color=BL, weight="bold"); ax.text(330, 1.6, "温度と一緒に推定する", color=OR, weight="bold"); ax.set(xlim=(0, 300 * 2), ylim=(0, 20), xticks=range(0, 601, 100), xlabel="時刻 [秒]", ylabel="温度の誤差 [℃]"); ax.set_title("棒全体の温度の誤差", loc="left", weight="bold", size=20); save(fig, OUT / "coef.png")


def rods():
    put = lambda d, xy, s, z=25, c="#1e1e1e", a="lm": d.text(xy, s, font=ImageFont.truetype(FT, z), fill=c, anchor=a)
    def frame(t):
        im = Image.new("RGB", (800, 480), "white"); d = ImageDraw.Draw(im); put(d, (20, 28), f"{t} 秒　棒の温度", 29); p = Image.open(RES / f"pv_ekf/r{t:04d}.png").convert("RGB").resize((800, 300), Image.LANCZOS)
        for k in range(3):
            q = np.asarray(p.crop((0, 93 * k + (18 if k else 10), 800, 93 * (k + 1) + 18))).copy(); ink = (q.min(2) < 245)
            for j in range(800):                                   # となりの棒の切れ端を消す。各列で、いちばん長い塊だけを残す
                e = np.flatnonzero(np.diff(np.r_[0, ink[:, j], 0])); r = e.reshape(-1, 2)
                if len(r) > 1: a, b = max(r, key=lambda u: u[1] - u[0]); q[:a, j] = 255; q[b:, j] = 255
            im.paste(Image.fromarray(q), (0, 88 + 112 * k))
        for k, (n, c) in enumerate((("本当の棒（正解）", "#333333"), ("カルマンフィルタ（放射を無視）", RED), ("拡張カルマンフィルタ", OR))): put(d, (78, 78 + 112 * k), n, 24, c)
        c = (colormaps["turbo"](np.linspace(0, 1, 300))[:, :3] * 255).astype(np.uint8); im.paste(Image.fromarray(np.repeat(c[None], 18, 0)), (250, 428))
        for v in (20, 200, 400, 600): put(d, (250 + 300 * (v - 20) / 680, 462), f"{v}", 22, a="mm")
        put(d, (562, 437), "℃", 23); return im
    ff = [frame(t) for t in TIMES]; save_gif(OUT / "rods.gif", ff, [1500] + [800] * 10 + [3200], 96); ff[6].save(OUT / "rods_120.png")


if __name__ == "__main__":
    for f in sys.argv[1:] or "tangent spread compare coef rods".split(): globals()[f]()
