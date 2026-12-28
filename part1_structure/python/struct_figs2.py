"""1〜4・7〜10 章の説明図と、演習の答えの図。先に chNN_01_calc.py と ch10_02_bolt.py を流す。  python3 struct_figs2.py [章]"""
from struct_figs import *          # 引数があるときは、struct_figs の同じ章も作り直す
from beam import beam
RD = "#f6c9b0"
def bars(ch, name, labels, vals, unit, cols, xlab, xmax, size=(8.8, 3.6), fmt="{:g}", title=None):
    fig, ax, p = fg(ch, name, figsize=size); n = len(vals); y = np.arange(n)[::-1]; ax.barh(y, vals, color=cols, height=.6); ax.set(yticks=y, yticklabels=labels, xlabel=xlab, xlim=(0, xmax), title=title or "")
    for a, v in zip(y, vals): ax.text(v + xmax * .012, a, fmt.format(v) + unit, va="center", fontsize=19)
    save(fig, p)
def sup(ax, x, y, c=GR): ax.add_patch(Polygon([(x, y), (x - 2.2, y - 4), (x + 2.2, y - 4)], fc=c, ec="none"))
def dim(ax, a, b, s, c="k", dx=0, dy=2.6, fs=18): ax.annotate("", a, b, arrowprops=dict(arrowstyle="<|-|>", color=c, lw=2, shrinkA=0, shrinkB=0)); T(ax, (a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, s, c, fs)
def d1():
    bars(1, "02_何が効くか", ["もとの棚板", "長さを 2 倍", "幅を 2 倍", "厚さを 2 倍"], [1, 16, .5, .125], " 倍", [GY, OR, BL, GR], "たわみ（もとの棚板を 1 とする）", 19, title="1 mm あたりに載せる本の重さは同じ")
    bars(1, "A1_演習1", ["厚さ 15 mm", "厚さ 18 mm"], [2.76, 1.60], " mm", [GY, GR], "真ん中のたわみ [mm]", 3.4, (8.8, 2.8), "{:.2f}")
    fig, ax, p = pic(1, "A2_演習2", 100, 40, (9, 3.8))
    for x, r, t, c in ((25, "147 N", "正しい", GR), (75, "1472 N", "10 倍になっている", OR)):
        box(ax, x - 20, 20, 40, 2.5, "#e9dcc6", "#8a6d3b"); arrow(ax, (x, 32), (x, 23.5), BL); T(ax, x, 35.5, "本の重さ 147 N", BL, 18); h = 5 if c == GR else 11
        for s in (-18, 18): arrow(ax, (x + s, 19 - h), (x + s, 19.5), c, 3 if c == GR else 6)
        T(ax, x, 11, "支えの力の合計\n" + r, c, 19); T(ax, x, 2.5, t, c, 18)
    save(fig, p)
def d2():
    fig, ax, p = pic(2, "03_反力の求め方", 100, 44, (9, 4.3)); box(ax, 8, 20, 84, 2.5, "#e9dcc6", "#8a6d3b"); arrow(ax, (36, 38), (36, 23.2), OR, 5); T(ax, 45, 35, "100 N", OR, 20)
    arrow(ax, (8, 6), (8, 19.6), GR, 5); arrow(ax, (92, 10), (92, 19.6), GR, 4); T(ax, 17, 8, "$R_A$", GR, 20); T(ax, 84, 11, "$R_B$", GR, 20); ax.plot(8, 21.2, "o", color="k", ms=11); T(ax, 9, 28, "回転の中心", fs=17, ha="left") if 0 else T(ax, 8, 27, "中心", fs=18)
    dim(ax, (8, 15), (36, 15), "300 mm", dy=-3); dim(ax, (8, 3), (92, 3), "900 mm", dy=-2.4 if 0 else 2.6); save(fig, p)
    fig, axs = plt.subplots(1, 3, figsize=(10, 4.2), layout="constrained")
    for ax, t, u, kind in zip(axs, ("上下だけ止める", "左端の点だけ止める", "左端の点と、\n右端の上下を止める"), ("横にすべる", "回ってしまう", "動けない"), (0, 1, 2)):
        ax.set(xlim=(0, 40), ylim=(0, 32), aspect="equal"); ax.axis("off"); ax.set_title(t, fontsize=18); box(ax, 6, 15, 28, 4, "#e9dcc6", "#8a6d3b")
        if kind == 0: [sup(ax, x, 15) or ax.add_patch(Circle((x, 10), .9, fc=GR)) for x in (7, 33)]; arrow(ax, (14, 23), (27, 23))
        if kind == 1: sup(ax, 7, 15); ax.annotate("", (31, 5.5), (34, 14.5), arrowprops=dict(arrowstyle="-|>", color=OR, lw=3.5, mutation_scale=24, connectionstyle="arc3,rad=-.25"))
        if kind == 2: sup(ax, 7, 15); sup(ax, 33, 15); ax.add_patch(Circle((33, 10), .9, fc=GR))
        T(ax, 20, 2.5, u, OR if kind < 2 else GR, 19)
    p = ROOT / "fig/ch02/04_動ける向き.png"; save(fig, p)
    lo = np.array([0, .5, 1, 2, 2.76]); m = [92, 75.3, 58.6, 25.3, 0]; s = [27.6, 35.9, 44.3, 60.9, 73.6]; fig, ax, p = fg(2, "05_低い支え", figsize=(8.6, 4.6)); ax.plot(lo, m, "o-", color=OR, ms=9, label="真ん中の支え"); ax.plot(lo, s, "o-", color=BL, ms=9, label="端の支え（1 つ分）"); ax.set(xlabel="真ん中の支えが低い量 [mm]", ylabel="反力 [N]", xlim=(0, 3), ylim=(0, 100)); ax.legend(frameon=False, loc="upper right"); save(fig, p)
    fig, ax, p = pic(2, "A1_演習1", 100, 38, (9, 3.7)); box(ax, 8, 18, 84, 2.5, "#e9dcc6", "#8a6d3b"); arrow(ax, (71, 35), (71, 21.2), OR, 5); T(ax, 80, 32, "80 N", OR, 20); arrow(ax, (8, 12), (8, 17.6), GR, 3); arrow(ax, (92, 4), (92, 17.6), GR, 6); T(ax, 15, 8, "左 20 N", GR); T(ax, 82, 6, "右 60 N", GR); dim(ax, (8, 13.5), (71, 13.5), "450 mm", dy=-3); dim(ax, (71, 13.5), (92, 13.5), "150", dy=-3); save(fig, p)
    fig, ax, p = pic(2, "A2_演習2", 100, 40, (9, 3.8))
    for x, a, t, c in ((22, 0, "はじめの位置", GY), (70, -14, "形を保ったまま、遠くへ動く", OR)): ax.add_patch(Rectangle((x - 13, 20), 26, 7, angle=a, rotation_point="center", fc=LB if c == GY else RD, ec=c, lw=2.5)); T(ax, x, 6, t, c)
    arrow(ax, (38, 24), (53, 24)); save(fig, p)
def d3():
    fig, ax, p = pic(3, "03_切り口の力", 100, 40, (9, 3.9))
    for y, h, t, n, c in ((29, 3, "5 mm 角　25 mm² で分ける\n100 MPa", 2, OR), (11, 6, "10 mm 角　100 mm² で分ける\n25 MPa", 4, BL)):
        box(ax, 12, y - h, 34, 2 * h); arrow(ax, (12, y), (2, y), "k", 3); ax.plot((46, 46), (y - h - 1, y + h + 1), "--", color=GY, lw=2)
        for q in np.linspace(y - h * .72, y + h * .72, n): arrow(ax, (47, q), (47 + (11 if n == 2 else 5), q), c, 3)
        T(ax, 62, y, t, c, 18, ha="left")
    T(ax, 7, 19.5, "2500 N", fs=17); save(fig, p)
    fig, ax, p = pic(3, "04_斜めの切り口", 100, 44, (9, 4.3)); ax.add_patch(Polygon([(12, 12), (58, 12), (44, 32), (12, 32)], fc=LB, ec=BL, lw=2.5)); arrow(ax, (12, 22), (2, 22), "k", 3); ax.plot((51, 51), (8, 38), "--", color=GY, lw=2); T(ax, 51, 41, "0° の面", GY, 17)
    n = np.array([20, 14]) / np.hypot(20, 14); q = np.array([51, 22]); arrow(ax, q, q + 17 * n, BL, 4); T(ax, 80, 33, "はがす応力 σθ", BL, 18); tt = np.array([14, -20]) / np.hypot(20, 14); arrow(ax, q + (1, 0), q + (1, 0) + 15 * tt, OR, 4); T(ax, 80, 8, "すべらせる応力 τθ", OR, 18)
    a = np.linspace(np.pi / 2, np.arctan2(20, -14), 20); ax.plot(51 + 10 * np.cos(a), 22 + 10 * np.sin(a), color="k", lw=2); T(ax, 47.6, 35, "θ", fs=20); save(fig, p)
    fig, ax, p = pic(3, "05_並べるとつなぐ", 100, 48, (9, 4.6)); z = lambda x, a, b, c=OR: ax.plot(x + 1.6 * np.r_[0, 0, np.tile((1, -1), 5), 0, 0], np.r_[a, a - 1, np.linspace(a - 2, b + 2, 10), b + 1, b], color=c, lw=2.6)
    for x, k, t, s in ((17, 0, "1 本", "伸び Δ"), (50, 1, "並べる", "伸び Δ／2"), (83, 2, "つなぐ", "伸び 2Δ")):
        box(ax, x - 10, 40, 20, 2.5, "#999", "#555"); b = (26, 28, 14)[k]
        if k == 1: z(x - 5, 40, b); z(x + 5, 40, b); ax.plot((x - 6, x + 6), (b, b), color="k", lw=3)
        elif k == 2: z(x, 40, 27); z(x, 27, 14)
        else: z(x, 40, b)
        arrow(ax, (x, b), (x, b - 6), BL, 4); T(ax, x, 45.5, t, fs=19); T(ax, x, 3, s, OR, 20)
    save(fig, p)
    bars(3, "A1_演習1", ["いまの応力", "降伏"], [173, 235], " MPa", [OR, GY], "応力 [MPa]", 290, (8.8, 2.8))
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    for ax, v, t, l, f in zip(axs, ([1, 1], [1, 2.93]), ("応力", "伸び"), (3.6, 3.6), ("{:.0f}", "{:.1f}")): ax.bar(["鋼", "アルミ"], v, color=[GY, OR], width=.55); ax.set(title=t, ylim=(0, l), ylabel="鋼を 1 とした比" if t == "応力" else ""); [ax.text(i, a + .08, f.format(a) + " 倍", ha="center", fontsize=19) for i, a in enumerate(v)]
    save(fig, ROOT / "fig/ch03/A2_演習2.png")
def d4():
    fig, ax, p = pic(4, "03_棚板の案", 100, 56, (9.6, 5.6)); k = .17
    for i, (n, R, w, d, c) in enumerate((("もとの板　厚さ 15 mm", [(0, 200, 15, 0)], "1.0", "2.76", GY), ("厚さ 18 mm", [(0, 200, 18, 0)], "1.2", "1.60", BL), ("前と奥に 15×20 mm の桟", [(0, 200, 15, 20), (0, 15, 20, 0), (185, 15, 20, 0)], "1.2", "0.68", OR), ("前と奥に 15×40 mm の桟", [(0, 200, 15, 40), (0, 15, 40, 0), (185, 15, 40, 0)], "1.4", "0.18", GR))):
        y = 43.5 - 11.6 * i
        for x, a, b, z in R: box(ax, 2 + x * k, y - (3 if len(R) > 1 else 0) + z * k * 1, a * k, b * k, LB)
        T(ax, 40, y + 1.5, n, fs=17, ha="left"); T(ax, 80.5, y + 1.5, w + " 倍", fs=18); T(ax, 94, y + 1.5, d + " mm", c, 19)
    T(ax, 19, 53, "断面", fs=18); T(ax, 80.5, 53, "重さ", fs=18); T(ax, 94, 53, "たわみ", fs=18); save(fig, p)
    fig, ax, p = fg(4, "04_片側だけの桟", figsize=(8.6, 4)); ax.plot([0, 100, 200], [-.364, -.496, -.640], "o-", color=OR, ms=10, label="前だけに桟（15×40 mm）"); ax.plot([0, 100, 200], [-.682, -.674, -.682], "o-", color=BL, ms=10, label="前と奥に桟（15×20 mm）"); [ax.text(x, v + .04, f"{-v:.2f}", color=OR, ha="center", fontsize=18) for x, v in ((0, -.364), (100, -.496), (200, -.640))]; ax.set(xlabel="前の縁からの位置 [mm]", ylabel="下がり [mm]", xlim=(-12, 212), ylim=(-.8, 0)); ax.legend(frameon=False, loc="upper right", fontsize=16); save(fig, p)
    fig, ax, p = pic(4, "05_せん断応力の流れ", 100, 50, (9, 4.6)); from matplotlib.patches import Wedge
    for x, c, t, s in ((25, GR, "閉じた管", "腕の長さは、管の半径（20 mm）"), (75, OR, "切れ目のある管", "腕の長さは、板の厚さ（1 mm）")):
        a0, a1 = (0, 360) if c == GR else (97, 443); ax.add_patch(Wedge((x, 27), 15, a0, a1, width=4.5, fc=LB, ec=BL, lw=2)); T(ax, x, 27, t, c, 18) if 0 else None
        for r, sg in (((12.75, 1),) if c == GR else ((14.0, 1), (11.5, -1))):
            for q in (range(20, 380, 60) if c == GR else range(130, 400, 60)):
                b = np.radians(np.linspace(q, q + 38, 12)[::sg]); X, Y = x + r * np.cos(b), 27 + r * np.sin(b); ax.plot(X[:-2], Y[:-2], color=c, lw=2.2); ax.annotate("", (X[-1], Y[-1]), (X[-4], Y[-4]), arrowprops=dict(arrowstyle="-|>", color=c, lw=2, mutation_scale=15, shrinkA=0, shrinkB=0))
        T(ax, x, 46.5, t, fs=20); T(ax, x, 5, s, c, 16.5)
    save(fig, p)
    fig, ax, p = pic(4, "A1_演習1", 100, 40, (9, 3.8)); x = np.linspace(0, 60, 50); y = 28 - 9 * (x / 60)**2 * (3 - x / 60) / 2; ax.plot((14, 74), (28, 28), "--", color=GY, lw=2); ax.plot(14 + x, y, color=BL, lw=9); box(ax, 8, 18, 6, 20, "#999", "#555"); arrow(ax, (74, 36), (74, 22), OR, 5); T(ax, 84, 34, "100 N", OR, 20); T(ax, 87, 20, "0.52 mm", BL, 20); T(ax, 24, 14, "根元の表面に 40 MPa", OR, 18, ha="center"); arrow(ax, (18, 17), (16, 26), OR, 2.5); dim(ax, (14, 6), (74, 6), "200 mm"); save(fig, p)
    fig, ax, p = pic(4, "A2_演習2", 100, 42, (9, 4))
    for q, w, h, t, u in ((25, 30, 10, "幅 30、高さ 10", "たわみ 1　応力 1"), (72, 10, 30, "幅 10、高さ 30", "たわみ 1/9　応力 1/3")): box(ax, q - w * .35, 25 - h * .35, w * .7, h * .7); T(ax, q, 9.5, t, fs=18); T(ax, q, 3, u, OR, 20)
    save(fig, p)
def d7():
    fig, ax, p = pic(7, "02_手計算の寸法", 100, 56, (9.4, 5.4)); k = .8; ax.add_patch(Polygon([(18, 10), (18 + 50 * k, 10), (18 + 50 * k, 12.4), (20.4, 12.4), (20.4, 50), (18, 50)], fc=LB, ec=BL, lw=2.5)); arrow(ax, (6, 34), (17.6, 34), OR, 5); T(ax, 8, 39, "50 N", OR, 20); w = 18 + 30 * k; box(ax, w - 4.5 * k, 12.4, 9 * k, 1.8, "#9fb6c6", "#555"); box(ax, w - 2.6, 14.2, 5.2, 4, "#9fb6c6", "#555"); T(ax, 51, 17.5, "ボルトと座金", fs=17, ha="left"); dim(ax, (26, 11.4), (26, 34), "a = 28.5 mm", BL, 11, 0); ax.plot((21, 28), (34, 34), color=GY, lw=1.5); dim(ax, (19.2, 5), (w - 4.5 * k, 5), "b = 24 mm", GR, 0, -3)
    T(ax, 79, 49, "軸の動き", fs=19); T(ax, 79, 41, "立てた板　21 µm", BL, 18); T(ax, 79, 34.5, "底の板　53 µm", GR, 18); T(ax, 79, 27, "合計　74 µm", OR, 20); save(fig, p)
    bars(7, "03_答えのはば", ["底の面を全部固定", "座金を固定、引く（床あり）", "座金を固定、押す", "ボルト穴の面を固定", "手計算"], [28, 37, 70, 74, 74], " µm", [GY, BL, OR, OR, GR], "軸の動き [µm]", 88, (9.4, 4.4))
    fig, ax, p = pic(7, "A1_演習1", 100, 42, (9, 4)); ax.add_patch(Polygon([(18, 12), (78, 16 - 4), (78, 14.4), (20.4, 16.6), (17.6, 40), (15.2, 40)], fc=LB, ec=BL, lw=2.5)) if 0 else ax.add_patch(Polygon([(18, 10), (82, 10), (82, 12.4), (20.4, 12.4), (20.4, 40), (18, 40)], fc=LB, ec=BL, lw=2.5)); arrow(ax, (6, 30), (17.6, 30), OR, 5)
    for x, c, t in ((36, OR, "角に近い 2 本\n強く引かれる"), (66, GY, "遠い 2 本\nほとんど働かない")): box(ax, x - 4, 12.4, 8, 1.8, c, c); box(ax, x - 2.4, 14.2, 4.8, 4, c, c); T(ax, x, 25, t, c, 18)
    arrow(ax, (19, 3), (19, 9.4), BL, 3); T(ax, 34, 4, "角が浮こうとする", BL, 18); save(fig, p)
    fig, ax, p = pic(7, "A2_演習2", 100, 40, (9, 3.8)); box(ax, 10, 12, 80, 14); box(ax, 4, 8, 6, 22, "#999", "#555"); box(ax, 90, 8, 6, 22, "#999", "#555"); [ax.add_patch(Circle(q, 2.6, fc=OR, ec="none")) for q in ((10, 26), (10, 12), (90, 26), (90, 12))]; T(ax, 22, 35, "ふちの点：使わない", OR, 18, ha="center"); dim(ax, (10, 19), (24, 19), "板の厚さ", dy=2.8, fs=16); ax.plot((24, 24), (12, 26), color=GR, lw=4); T(ax, 34, 5, "ここより内側の応力を読む", GR, 18); save(fig, p)
def d8():
    bars(8, "02_分割と曲げ", ["長さ 10 × 厚さ 1", "長さ 30 × 厚さ 1", "長さ 30 × 厚さ 4", "長さ 60 × 厚さ 4", "長さ 120 × 厚さ 8"], [68, 88, 96, 99, 100], " %", [GY, GY, BL, BL, GR], "理論のたわみに対する割合 [%]", 118, (9, 4.4))
    for n, v, t, c in (("A1_演習1", [80, 96, 100], "差は 16 → 4。101.3 MPa に近づく", GR), ("A2_演習2", [80, 112, 157], "差は 32 → 45。広がり続ける", OR)):
        fig, ax, p = fg(8, n, figsize=(8.6, 4)); ax.plot([0, 1, 2], v, "o-", color=c, ms=11); [ax.text(i, a + ((-6 if i == 1 else 4) if n[1] == "1" else 7), f"{a}", ha="center", fontsize=19) for i, a in enumerate(v)]; ax.axhline(101.3, ls="--", color=GY, lw=2) if n[1] == "1" else None; ax.set(xticks=[0, 1, 2], xticklabels=["1 回目", "2 回目", "3 回目"], ylabel="応力の最大 [MPa]", xlabel="要素を半分ずつ小さくする", ylim=(60, 115) if n[1] == "1" else (60, 180), xlim=(-.3, 2.3), title=t); save(fig, p)
def d9():
    fig, ax, p = pic(9, "A1_演習1", 100, 40, (9, 3.8))
    for x, t, a, c, s in ((25, "σ₁ = 20、σ₃ = −150 MPa", 0, BL, "押しつぶす力が主役"), (75, "σ₁ = 90 MPa", 1, OR, "割れ目を開く力が主役")):
        box(ax, x - 7, 14, 14, 14, LB if not a else RD, c); [arrow(ax, (x + 7.6 * g, 21), (x + 18 * g, 21), c) if a else arrow(ax, (x + 18 * g, 21), (x + 7.6 * g, 21), c) for g in (-1, 1)]; T(ax, x, 35, t, c, 19); T(ax, x, 6, s, c, 18); ax.plot((x, x), (14, 28), color="k", lw=2.5) if a else None
    save(fig, p)
    fig, ax, p = fg(9, "A2_演習2", figsize=(8.6, 4)); m = np.array([2, 1, .5, .25]); ax.plot(range(4), [30, 44, 61, 85], "o-", color=OR, ms=10, label="特異点：上がり続ける"); ax.plot(range(4), [32, 33, 32, 32], "o-", color=GR, ms=10, label="丸みのある角：落ち着く"); ax.set(xticks=range(4), xticklabels=["粗い", "1/2", "1/4", "1/8"], xlabel="要素の大きさ", ylabel="応力 [MPa]", ylim=(0, 100)); ax.legend(frameon=False, loc="upper left"); save(fig, p)
def d10():
    fig, ax, p = pic(10, "02_寸法図", 100, 62, (9.4, 5.9)); k = .84; x0, y0 = 14, 12; q = lambda a, b: (x0 + a * k, y0 + b * k); ax.add_patch(Polygon([q(6, 6), q(48, 6), q(6, 48)], fc="#d8efe2", ec=GR, lw=2.5)); ax.add_patch(Polygon([q(0, 0), q(50, 0), q(50, 6), q(6, 6), q(6, 50), q(0, 50)], fc=LB, ec=BL, lw=2.5)); T(ax, *q(19, 19), "リブ", GR); ax.plot(*zip(q(-3, 30), q(9, 30)), "-.", color=OR, lw=2); ax.plot(*zip(q(30, -3), q(30, 10)), "-.", color=OR, lw=2)
    dim(ax, q(-6, 0), q(-6, 30), "30", dx=-3.5, dy=0); dim(ax, q(56, 0), q(56, 50), "50", dx=4, dy=0); dim(ax, q(0, -4.5), q(30, -4.5), "30", dy=-3); T(ax, *q(38, 45), "軸の中心の高さ 30\nボルトの中心まで 30", OR, 17) ; T(ax, 82, 45, "横から見た図", fs=18); T(ax, 82, 33, "板の厚さ 6\nリブの厚さ 5\n幅 40", BL, 18); T(ax, 82, 17, "単位は mm", GY, 17); save(fig, p)
    fig, ax, p = fg(10, "03_ヤング率と動き", figsize=(8.8, 5)); E = np.linspace(1.8, 3.6, 100); ax.axhspan(0, .1, color="#e3f1e8"); ax.plot(E, .0828 * 2.5 / E, color=OR, label="5 mm＋リブ 4 mm"); ax.plot(E, .0486 * 2.5 / E, color=BL, label="6 mm＋リブ 5 mm"); ax.plot([2, 2], [.1035, .0608], "o", color="k", ms=10); ax.text(2.04, .1055, "2 GPa で 0.104 mm（不合格）", fontsize=17, color=OR); ax.text(3.58, .093, "目標 0.1 mm 以下", fontsize=17, color=GR, ha="right"); ax.set(xlabel="PLA のヤング率 [GPa]", ylabel="軸の動き [mm]", xlim=(1.8, 3.6), ylim=(0, .12)); ax.legend(frameon=False, loc="lower left"); save(fig, p)
    bars(10, "A2_演習2", ["リブなし 3 mm、ボルト 30 mm", "リブなし 3 mm、ボルト 20 mm", "リブ付き 5 mm、ボルト 30 mm", "リブ付き 5 mm、ボルト 20 mm"], [100, 70, 100, 89], " %", [GY, OR, GY, GR], "軸の動き（30 mm のときを 100 % とする）", 122, (9.4, 3.9))
if __name__ == "__main__":
    for k in sys.argv[1:] or (1, 2, 3, 4, 7, 8, 9, 10): globals()[f"d{k}"]()
