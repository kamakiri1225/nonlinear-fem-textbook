"""7・8 章の図とアニメ。先に ch07_01_calc.py と ch08_01_calc.py を流す。  python3 servo_figs.py [章]"""
import sys
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon
from figstyle import *
from servo import R, TS
MM, RD = R * 1e3, "#b5271d"; load = lambda ch: np.load(ROOT / f"results/ch{ch:02d}/calc.npz", allow_pickle=True)
def out(ch, n): p = ROOT / f"fig/ch{ch:02d}"; p.mkdir(parents=True, exist_ok=True); return p / n
def box(ax, x, y, w, h, t, c=LB, e=BL, fs=19): ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=.12", fc=c, ec=e, lw=2.5)); ax.text(x, y, t, ha="center", va="center", fontsize=fs, linespacing=1.35)
def blank(w, h, xl, yl):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set(xlim=xl, ylim=yl); ax.axis("off"); return fig, ax
def zig(ax, a, b, y, n=6, h=.16, c=OR): x = np.linspace(a, b, 2 * n + 1); ax.plot(np.r_[a, x[1:-1], b], y + h * np.r_[0, [(-1)**i for i in range(2 * n - 1)], 0], color=c, lw=3)
def c7():
    d = load(7)
    fig, ax = blank(8.6, 3.9, (0, 8.6), (.2, 4.1))
    for x, w, t, c in ((1.95, 1.3, "位置\nの制御", "#d8efe2"), (3.95, 1.3, "速さ\nの制御", "#d8efe2"), (5.95, 1.3, "電流\nの制御", "#d8efe2"), (7.75, 1.25, "モーター", "#fbe3d4")): box(ax, x, 2.6, w, 1.1, t, c, GR if c[1] == "d" else OR, 18)
    for a, b, t in ((.15, 1.28, "位置の\n指令"), (2.62, 3.28, "速さの\n指令"), (4.62, 5.28, "トルク\nの指令"), (6.62, 7.1, "電流")): arrow(ax, (a, 2.6), (b, 2.6), "k", 2.5); ax.text((a + b) / 2, 3.35, t, ha="center", fontsize=16, linespacing=1.2)
    for x, y, t in ((3.95, 1.15, "測った速さ"), (1.95, .55, "測った位置")):
        if t: ax.plot([7.75, 7.75, x], [2.05, y, y], color=BL, lw=2.5); arrow(ax, (x, y), (x, 2.02), BL, 2.5); ax.text(x + .2, y + .1, t, color=BL, fontsize=17, va="bottom")
    ax.plot([7.4, 7.4, 5.95], [2.05, 1.7, 1.7], color=BL, lw=2.5); arrow(ax, (5.95, 1.7), (5.95, 2.02), BL, 2.5); ax.text(6.05, 1.32, "測った電流", color=BL, fontsize=16)
    save(fig, out(7, "01_三重のループ.png"))
    t = d["p_t"] * 1e3; fig, ax = plt.subplots(figsize=(8.6, 5), layout="constrained")
    for k, c, n in (("p_only", OR, "位置だけを見る"), ("pd0.2", GR, "速さも見る（減衰比 0.2）"), ("pd1.0", BL, "速さも見る（減衰比 1）")): ax.plot(t, d[k] * 10, color=c, label=n)
    ax.axhline(10, color=GY, lw=1.5, ls="--"); ax.set(xlabel="時間 [ms]", ylabel="テーブルの位置 [mm]", xlim=(0, 500), ylim=(0, 30)); ax.legend(frameon=False, loc="upper right"); ax.text(5, 10.6, "目標", fontsize=17, color=GY); save(fig, out(7, "02_位置だけでは揺れる.png"))
    fig, ax = plt.subplots(figsize=(8.6, 5), layout="constrained")
    for k, c in ((40, GR), (75, BL), (150, OR), (300, RD)): r = d[f"step{k}"]; ax.plot(r[0] * 1e3, r[1] * 100, color=c, label=f"$K_p$ = {k}")
    ax.axhline(100, color=GY, lw=1.5, ls="--"); ax.set(xlabel="時間 [ms]", ylabel="目標に対する割合 [%]", xlim=(0, 100), ylim=(0, 128)); ax.legend(frameon=False, loc="lower right"); save(fig, out(7, "03_位置のゲイン.png"))
    t = d["cmdt"] * 1e3
    for name, ks in (("04_指令からの遅れ", "ab"), ("04_2_先回り", "acd")):
        fig, ax = plt.subplots(2, 1, figsize=(8.6, 8), sharex=True, layout="constrained")
        for n, c, l in (("a", OR, "$K_p$ = 40"), ("b", GR, "$K_p$ = 75"), ("c", GR, "$K_p$ = 40、速さだけ先回り"), ("d", BL, "$K_p$ = 40、速さとトルクの先回り")):
            if n in ks: y = d["mv" + n][3] * 1e3; ax[0].plot(t, y, color=c, label=l); ax[1].plot(t, d["cmd"] - y, color=c)
        ax[0].plot(t, d["cmd"], "--", color="k", lw=2, label="指令"); ax[0].set(ylabel="テーブルの位置 [mm]", ylim=(0, 10.8)); ax[0].legend(frameon=False, loc="lower right", fontsize=15, borderaxespad=0); ax[1].set(xlabel="時間 [ms]", ylabel="指令からの遅れ [mm]", xlim=(0, 250), ylim=(-.6, 4.4)); save(fig, out(7, name + ".png"))
    fig, ax = plt.subplots(figsize=(8.6, 5), layout="constrained")
    for n, c, l in (("p", OR, "積分なし"), ("i", BL, "積分あり")): r = d["F" + n]; t = r[0] * 1e3 - 20; ax.plot(t, r[3] * 1e6, color=c, label=l + "：テーブル"); ax.plot(t, r[1] * MM * 1e3, "--", color=c, lw=2, label=l + "：モーター側")
    ax.set(xlabel="力をかけてからの時間 [ms]", ylabel="押されて動いた量 [µm]", xlim=(-10, 200), ylim=(-98, 62)); ax.legend(frameon=False, ncols=2, loc="upper center", fontsize=16, columnspacing=1); save(fig, out(7, "05_削る力で押す.png"))
    fig, ax = plt.subplots(2, 1, figsize=(8.6, 8), sharex=True, layout="constrained"); f = d["f"]
    for k, c, n in (("L", BL, "$K_v$ = 0.8"), ("L4", GR, "$K_v$ = 4")): ax[0].plot(f, abs(d[k]), color=c, label=n)
    ax[1].plot(f, np.degrees(np.unwrap(np.angle(d["L"]))), color="k"); ax[0].axhline(1, color=GY, ls="--", lw=1.5); ax[1].axhline(-180, color=GY, ls="--", lw=1.5)
    for a in ax: a.axvline(412, color=GY, ls=":", lw=2.5)
    for x, y, z, t in ((412, .094, -180, "①"), (47.75, 1, -101, "②")): ax[0].plot(x, y, "o", color=BL, ms=9); ax[0].text(x + 8, y + .1, t, color=BL, fontsize=19); ax[1].plot(x, z, "o", color=BL, ms=9); ax[1].text(x + 8, z + 4, t, color=BL, fontsize=19)
    ax[0].set(ylim=(0, 3), ylabel="ひと回りの倍率"); ax[1].set(xlim=(0, 600), ylim=(-230, -80), xlabel="振動数 [Hz]", ylabel="ひと回りの遅れ [度]"); ax[0].legend(frameon=False); ax[0].text(420, 2.0, "412 Hz\n（180° 遅れる）", color="#555555", fontsize=17); save(fig, out(7, "06_遅れと余裕.png"))
    fig, ax = plt.subplots(figsize=(8.6, 5), layout="constrained")
    for k, c in (("0.8", BL), ("4.0", GR), ("8.0", OR)): r = d["lag" + k]; ax.plot(r[0] * 1e3, r[1], color=c, label=f"$K_v$ = {float(k):g}")
    ax.axhline(1, color=GY, ls="--", lw=1.5); ax.set(xlabel="時間 [ms]", ylabel="速さ ÷ 指令した速さ", xlim=(0, 30), ylim=(0, 2.4)); ax.legend(frameon=False, ncols=3, loc="upper right"); save(fig, out(7, "07_速さのゲインを上げる.png"))
    A, B, cm = d["mva"][3] * 1e3, d["mvd"][3] * 1e3, d["cmd"]
    def draw(fig, i):
        ax = fig.add_subplot(); ax.set(xlim=(-1.2, 13.2), ylim=(-.6, 4.3)); ax.axis("off"); fig.get_layout_engine().set(w_pad=0, h_pad=0)
        for y, X, c, l in ((2.35, A, OR, "Kp = 40"), (.35, B, BL, "Kp = 40、速さとトルクの先回り")):
            ax.add_patch(Rectangle((-1.1, y - .25), .9, .5, fc="#fbe3d4", ec=OR, lw=2)); ax.plot([-.2, 12.9], [y, y], color=GY, lw=9); ax.plot(np.linspace(-.2, 12.9, 90), y + .11 * (-1.)**np.arange(90), color="w", lw=1.2)
            ax.add_patch(Rectangle((X[i], y - .33), 2, .66, fc=c, ec="k", lw=1.5)); ax.plot([cm[i]] * 2, [y - .45, y + .75], "k", lw=3); ax.text(-1.1, y + .95, l, fontsize=19, color=c); ax.text(12.9, y + .95, f"遅れ {abs(cm[i] - X[i]):.2f} mm", fontsize=19, ha="right")
        ax.text(6, 4.02, f"{i * TS * 1e3:.0f} ms", fontsize=19, ha="center"); ax.text(-1.1, -.5, "黒い線：指令の位置（板の左の端）", fontsize=17)
    gif(out(7, "B1_指令を追うテーブル.gif"), draw, list(range(0, 760, 24)) + [760] * 6, (8, 4.2), 90, 32)
def c8():
    d = load(8); f = d["f"]
    fig, ax = blank(8.6, 3.7, (0, 8.6), (.1, 3.8))
    for x, w, t, s in ((1.2, 1.7, "モーターの\n回転子", "慣性 1.5"), (4.1, 1.5, "ねじ", "慣性 0.65"), (7.3, 1.9, "テーブル\n200 kg", "慣性 0.51")): box(ax, x, 2.1, w, 1.25, t); ax.text(x, 1.1, s, ha="center", fontsize=17)
    zig(ax, 2.05, 3.35, 2.1); zig(ax, 4.85, 6.35, 2.1); ax.text(2.7, 2.95, "ねじれのばね\n（軸継手など）", ha="center", fontsize=17, color=OR); ax.text(5.6, 2.95, "伸び縮みのばね\n（ねじと軸受）", ha="center", fontsize=17, color=OR); ax.text(4.3, .35, "慣性は、モーターの軸で見た値 [×10⁻³ kg m²]", ha="center", fontsize=17); save(fig, out(8, "01_三つの慣性と二つのばね.png"))
    fig, ax = plt.subplots(2, 1, figsize=(8.6, 8), sharex=True, layout="constrained"); g = .8 * d["P"]; m = f < 800; ax[0].plot(f[m], abs(g[m]), color=BL, label="$K_v$ = 0.8"); ax[0].plot(f[m], 2 / .8 * abs(g[m]), color=OR, label="$K_v$ = 2"); ax[0].plot(f[m], 2 / 2.6566e-3 / 2 / np.pi / f[m], ":", color=OR, lw=2, label="$K_v$ = 2（硬い軸）"); ax[1].plot(f[m], np.degrees(np.unwrap(np.angle(g[m]))), color="k"); ax[0].axhline(1, color=GY, ls="--", lw=1.5); ax[1].axhline(-180, color=GY, ls="--", lw=1.5)
    for a in ax: a.axvline(553, color=GR, ls=":", lw=2.5)
    ax[0].set(ylim=(0, 3), ylabel="ひと回りの倍率"); ax[1].set(xlim=(0, 800), ylim=(-300, 110), xlabel="振動数 [Hz]", ylabel="ひと回りの遅れ [度]"); ax[0].legend(frameon=False, loc="center", bbox_to_anchor=(.45, .5)); ax[0].text(150, 2.62, "山の上は図の外\n（$K_v$ = 2 で約 6 倍）", fontsize=16, va="center"); ax[0].text(565, 2.3, "553 Hz\n（180° 遅れる）", color=GR, fontsize=17); save(fig, out(8, "02_共振の山.png"))
    fig, ax = plt.subplots(2, 1, figsize=(8.6, 8), sharex=True, layout="constrained"); m = f < 1200
    for k, c, n in (("N1", GR, "幅 0.1"), ("N", BL, "幅 0.5")): ax[0].plot(f[m], abs(d[k][m]), color=c, label=n); ax[1].plot(f[m], np.degrees(np.angle(d[k][m])), color=c)
    [a.axvline(536, color=GY, ls=":", lw=2.2) for a in ax]; ax[0].text(560, .06, "536 Hz で 0.1 倍", fontsize=17, color="#555555"); ax[1].axhline(0, color=GY, lw=1.5); ax[0].set(ylim=(0, 1.08), ylabel="通す倍率"); ax[0].legend(frameon=False, loc="center right"); ax[1].set(xlim=(0, 1200), ylim=(-75, 75), xlabel="振動数 [Hz]", ylabel="進み（＋）と遅れ（−）[度]"); save(fig, out(8, "03_ノッチの形.png"))
    fig, ax = plt.subplots(2, 1, figsize=(8.6, 8), sharex=True, layout="constrained"); g = 2 * d["P"]; m = f < 800
    for k, c, n in ((1, OR, "ノッチなし"), (d["N"], BL, "ノッチあり")): ax[0].plot(f[m], abs(g * k)[m], color=c, label=n); ax[1].plot(f[m], np.degrees(np.unwrap(np.angle(g * k)))[m], color=c)
    ax[0].axhline(1, color=GY, ls="--", lw=1.5); ax[1].axhline(-180, color=GY, ls="--", lw=1.5); ax[0].set(ylim=(0, 3), ylabel="ひと回りの倍率"); ax[0].legend(frameon=False, loc="upper center"); ax[1].set(xlim=(0, 800), ylim=(-300, 110), xlabel="振動数 [Hz]", ylabel="ひと回りの遅れ [度]")
    for x, y, z, t in ((274, .386, -180, "①"), (169.25, 1, -143, "②")): ax[0].plot(x, y, "o", color=BL, ms=9); ax[0].text(x + 10, y + .12, t, color=BL, fontsize=19); ax[1].plot(x, z, "o", color=BL, ms=9); ax[1].text(x + 10, z + 12, t, color=BL, fontsize=19)
    save(fig, out(8, "04_ノッチを入れたあと.png"))
    fig, ax = plt.subplots(3, 1, figsize=(8.6, 8.6), sharex=True, layout="constrained"); top = [1.15 * abs(d[k][2]).max() for k in ("G0", "Ga", "Gb")]
    for a, k, c, n, y in zip(ax, ("G0", "Ga", "Gb"), (GR, OR, BL), ("$K_v$ = 0.8、ノッチなし", "$K_v$ = 2、ノッチなし（縦の範囲が広い）", "$K_v$ = 2、ノッチあり"), top): y = max(y, top[0]); a.plot(d[k][0] * 1e3, d[k][2], color=c, lw=1.6); a.set(ylim=(-y, y), xlim=(0, 200)); a.set_title(n, fontsize=19, color=c, loc="left")
    ax[1].set_ylabel("モーターの速さ [rad/s]"); ax[2].set_xlabel("時間 [ms]"); save(fig, out(8, "05_揺れが育つ.png"))
    fig, ax = plt.subplots(figsize=(8.6, 5), layout="constrained")
    for k, c, n in (("Fa", GR, "$K_v$ = 0.8、ノッチなし"), ("Fb", BL, "$K_v$ = 2、ノッチあり")): r = d[k]; ax.plot(r[0] * 1e3 - 20, r[1] * MM * 1e3, color=c, label=n)
    ax.set(xlabel="力をかけてからの時間 [ms]", ylabel="モーター側の動き [µm]", xlim=(-10, 150), ylim=(-33, 9)); ax.legend(frameon=False, loc="lower right"); save(fig, out(8, "06_押されたときの戻り.png"))
    fig, ax = plt.subplots(figsize=(8.6, 5.2), layout="constrained"); x = (d["kk"] - 1) * 100
    for k, c, n in (("rob0.1_0.1", GR, "幅 0.1"), ("rob0.5_0.1", BL, "幅 0.5")): ax.plot(x, d[k], color=c, label=n)
    ax.axhline(4, color=GY, ls="--", lw=1.8); ax.axhline(float(d["k0"]), color=OR, ls="--", lw=1.8); ax.text(-29, 4.12, "2 倍の余裕がある線", color=GY, fontsize=17); ax.text(-29, float(d["k0"]) - .5, "ノッチなしの限界", color=OR, fontsize=17); ax.set(xlabel="ノッチの振動数のずれ [%]", ylabel="$K_v$ の限界", xlim=(-30, 30), ylim=(0, 6.8)); ax.legend(frameon=False, loc="upper right"); save(fig, out(8, "07_ノッチがずれたら.png"))
    fig, ax = plt.subplots(figsize=(8.6, 5), layout="constrained")
    for k, c, n, t0 in (("Mb", OR, "台形の指令", 90), ("Mc", BL, "なめらかにした指令", 90)): r = d[k]; ax.plot(r[0] * 1e3, (r[3] - r[1] * R) * 1e6, color=c, label=n)
    ax.axvline(90, color=OR, ls=":", lw=2.2); ax.axvline(98.9, color=BL, ls=":", lw=2.2); ax.text(104, -21, "点線：指令が終わる時刻", fontsize=17); ax.set(xlabel="時間 [ms]", ylabel="ねじの伸び縮み [µm]", xlim=(0, 200), ylim=(-24, 30)); ax.legend(frameon=False, loc="upper right"); save(fig, out(8, "08_テーブルの揺れ.png"))
    import subprocess                                    # 立体のねじれ：vib_pv.py が書いた絵を並べる
    ims = [Image.open(ROOT / f"results/pv/shaft_{i}.png").convert("RGB") for i in range(9)]; fr = []
    for i in list(range(9)) + list(range(7, 0, -1)):
        fig = plt.figure(figsize=(8, 3.8)); a = fig.add_axes([0, 0, 1, .84]); a.imshow(ims[i]); a.axis("off"); fig.text(.02, .92, f"FrontISTR　{float(d['ff3']):.0f} Hz のねじれ", fontsize=20); fig.text(.98, .92, "色：回った角度（赤と青は逆）", fontsize=16, ha="right"); fr.append(fig_image(fig))
    save_gif(out(8, "P1_軸のねじれ.gif"), fr, 90, 64)
for c in sys.argv[1:] or ("7", "8"): dict(zip("78", (c7, c8)))[c]()
