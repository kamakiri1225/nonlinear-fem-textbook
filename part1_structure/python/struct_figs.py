"""1〜4・7〜10 章のグラフと模式図。先に chNN_01_calc.py を流す。  python3 struct_figs.py [章]"""
import sys
from figstyle import *
import numpy as np
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch
load = lambda ch: np.load(ROOT / f"results/ch{ch:02d}/calc.npz", allow_pickle=True)
def fg(ch, name, *a, **k): fig, ax = plt.subplots(*a, layout="constrained", **k); p = ROOT / f"fig/ch{ch:02d}"; p.mkdir(parents=True, exist_ok=True); return fig, ax, p / f"{name}.png"
def pic(ch, name, w, h, size): fig, ax, p = fg(ch, name, figsize=size); ax.set(xlim=(0, w), ylim=(0, h), aspect="equal"); ax.axis("off"); return fig, ax, p
def box(ax, x, y, w, h, c=LB, e=BL, **k): ax.add_patch(Rectangle((x, y), w, h, fc=c, ec=e, lw=2, **k))
T = lambda ax, x, y, s, c="k", fs=19, **k: ax.text(x, y, s, color=c, fontsize=fs, **{"ha": "center", "va": "center", **k})
def c1():
    fig, ax, p = fg(1, "01_材料のばらつき", figsize=(8.6, 4.4)); E = np.array([7, 9, 11]); w = [3.55, 2.76, 2.26]; ax.barh([2, 1, 0], w, color=[OR, BL, GR], height=.6); ax.set(yticks=[2, 1, 0], yticklabels=[f"ヤング率 {e} GPa" for e in E], xlabel="中央のたわみ [mm]", xlim=(0, 4.4))
    for y, v in zip((2, 1, 0), w): ax.text(v + .06, y, f"{v:.1f} mm", va="center", fontsize=20)
    save(fig, p)
    fig, ax, p = pic(1, "M1_ものさしの実験", 100, 50, (9, 4.7)); box(ax, 2, 0, 34, 22, "#e9dcc6", "#8a6d3b"); T(ax, 19, 10, "机"); box(ax, 2, 22, 76, 1.6, "#b9c4cc", "#555"); box(ax, 6, 23.6, 27, 13, "#d8efe2", GR); T(ax, 19.5, 30, "本か\nクランプ", GR)
    for i in range(4): box(ax, 72, 23.6 + 1.6 * i, 6, 1.6, "#f1c27d", OR)
    T(ax, 75, 34, "100 円玉", OR); ax.annotate("", (36, 17), (75, 17), arrowprops=dict(arrowstyle="<|-|>", color="k", lw=2)); T(ax, 58, 13, "机の端から硬貨の\n中心まで 250 mm", va="top"); box(ax, 88, 4, 3, 40, "#fff", "#555"); [ax.plot((88, 89.6), (y, y), color="#555", lw=1.5) for y in range(6, 44, 2)]; T(ax, 82, 46, "硬貨の所の高さを読む", fs=18, ha="center"); arrow(ax, (84, 27), (84, 18)); T(ax, 80.5, 14, "下がる量", OR, 18, ha="center"); save(fig, p)
def c2():
    d = load(2); fig, ax, p = fg(2, "01_支え方とたわみ", figsize=(8.6, 5)); x = d["x"]
    for k, c, n in (("両端に載せる", OR, "両端に載せる 2.76 mm"), ("両端を固定", BL, "両端を固定 0.55 mm"), ("3 か所", GR, "3 か所で支える 0.07 mm")): ax.plot(x, -d[f"w_{k}"], color=c, label=n)
    ax.set(xlabel="左端からの位置 [mm]", ylabel="たわみ [mm]", xlim=(0, 900), ylim=(-3, .1)); ax.legend(frameon=False, loc=(.27, .40)); save(fig, p)
    fig, ax, p = fg(2, "02_支えを内側へ", figsize=(8.6, 4.8)); a, w = d["A"], d["D"][:, 0]; ax.plot(a * 900, w, color=BL); k = w.argmin(); ax.plot(a[k] * 900, w[k], "o", color=OR, ms=11); ax.annotate("約 200 mm 入れると 0.06 mm", (a[k] * 900, w[k]), (110, 1.25), fontsize=19, color=OR, arrowprops=dict(arrowstyle="-", color=OR, lw=2)); ax.set(xlabel="板の端から支えまでの距離 [mm]", ylabel="いちばん大きいたわみ [mm]", xlim=(0, 360), ylim=(0, 3)); save(fig, p)
    fig, ax, p = pic(2, "M1_はかりの実験", 100, 46, (9, 4.4))
    for x, t in ((12, "左のはかり"), (76, "右のはかり")): box(ax, x - 9, 4, 24, 8, "#e6eaed", "#555"); T(ax, x + 3, 8, t, fs=18); ax.add_patch(Polygon([(x + 1, 12), (x + 5, 12), (x + 3, 16)], fc=GR))
    box(ax, 6, 16, 82, 2.5, "#e9dcc6", "#8a6d3b"); box(ax, 31, 18.5, 11, 14, LB); T(ax, 36.5, 25, "水\n500 g", BL, 18); ax.annotate("", (15, 38), (36.5, 38), arrowprops=dict(arrowstyle="<|-|>", color=OR, lw=2.5)); T(ax, 26, 42, "a（動かす）", OR); ax.annotate("", (36.5, 38), (79, 38), arrowprops=dict(arrowstyle="<|-|>", color=BL, lw=2.5)); T(ax, 58, 42, "b（a＋b＝300 mm）", BL); save(fig, p)
def c3():
    fig, ax, p = fg(3, "01_面の向きと応力", figsize=(8.6, 4.8)); a = np.linspace(0, 90, 181); r = np.radians(a); ax.plot(a, 100 * np.cos(r)**2, color=BL, label="面をはがす応力"); ax.plot(a, 50 * np.sin(2 * r), color=OR, label="面をすべらせる応力"); ax.plot(45, 50, "o", color=OR, ms=10); ax.set(xlabel="面の傾き [°]（0° は引く向きに直角な面）", ylabel="応力 [MPa]", xlim=(0, 90), ylim=(0, 105), xticks=range(0, 91, 15)); ax.legend(frameon=False); save(fig, p)
    fig, ax, p = fg(3, "02_引っ張り続けると", figsize=(8.6, 5)); from scipy.interpolate import PchipInterpolator as P; q = P([1.2, 3, 5, 8, 11, 14, 17, 19], [230, 233, 285, 350, 387, 400, 384, 340]); z = np.linspace(1.2, 19, 200); ax.plot(np.r_[0, 1, z], np.r_[0, 235, q(z)], color=BL); ax.plot(19, 340, "x", color=OR, ms=14, mew=4); ax.annotate("降伏：ここから、元に戻らない", (1, 235), (3.2, 150), fontsize=19, color=OR, arrowprops=dict(arrowstyle="-|>", color=OR, lw=2)); ax.annotate("引張強さ", (14, 400), (12.4, 440), fontsize=19); ax.text(18.2, 295, "切れる", fontsize=19, color=OR); ax.set(xlabel="ひずみ", ylabel="応力 [MPa]", ylim=(0, 480), xlim=(0, 21), xticks=[]); ax.text(20.8, 14, "模式図", fontsize=17, color=GY, ha="right"); save(fig, p)
    fig, ax, p = pic(3, "M1_輪ゴムの実験", 100, 58, (9, 5.4))
    for x, n, t in ((15, 0, "1 本"), (47, 1, "2 本を並べる"), (80, 2, "2 本をつなぐ")):
        box(ax, x - 12, 53, 24, 3, "#999", "#555"); bot = {0: 33, 1: 43, 2: 13}[n]
        for dx in ((0,) if n != 1 else (-3, 3)):
            seg = [(53, bot)] if n != 2 else [(53, 33), (33, 13)]
            for a, b in seg: ax.add_patch(FancyBboxPatch((x + dx - 1, b), 2, a - b, boxstyle="round,pad=0,rounding_size=1", fc="none", ec=OR, lw=4))
        box(ax, x - 5, bot - 10, 10, 10); T(ax, x, bot - 5, "水", BL, 18); T(ax, x + 7, bot + 5 if n != 2 else 24, t, fs=18, ha="left" if n == 0 else "left"); 
    save(fig, p)
def c4():
    fig, ax, p = fg(4, "01_同じ重さの断面", figsize=(9, 5.2)); ax.set(xlim=(0, 100), ylim=(0, 52), aspect="equal"); ax.axis("off"); k = .62
    for x, R, n, r in ((14, [(40, 10, 0)], "平たい板", "1"), (38, [(20, 20, 0)], "正方形", "4"), (60, [(10, 40, 0)], "縦の板", "16"), (84, [(40, 4, 0), (2.5, 32, 4), (40, 4, 36)], "H 形", "33")):
        for w, h, z in R: box(ax, x - w * k / 2, 16 + z * k, w * k, h * k)
        T(ax, x, 10, n); T(ax, x, 3.5, f"{r} 倍", OR, 23)
    T(ax, 50, 48, "面積はどれも 400 mm²。上下に曲げたときの硬さ", fs=20); save(fig, p)
    fig, ax, p = fg(4, "02_曲げの応力の分布", figsize=(8.6, 4.4)); ax.set(xlim=(0, 100), ylim=(0, 46), aspect="equal"); ax.axis("off"); box(ax, 8, 8, 26, 28); ax.plot((4, 96), (22, 22), "--", color=GY, lw=2); T(ax, 21, 41, "断面"); ax.plot((62, 62), (8, 36), color="k", lw=2); ax.add_patch(Polygon([(62, 22), (62, 8), (84, 8)], fc="#f6c9b0", ec=OR, lw=2.5)); ax.add_patch(Polygon([(62, 22), (62, 36), (40, 36)], fc=LB, ec=BL, lw=2.5)); T(ax, 62, 41, "応力の大きさ"); T(ax, 85, 16, "引張", OR); T(ax, 45, 29, "圧縮", BL); T(ax, 88, 25, "真ん中は 0", GY, 18); save(fig, p)
    fig, ax, p = pic(4, "M1_紙の筒の実験", 100, 46, (9, 4.4))
    for x, t, s in ((25, "合わせ目を全部とめる", 1), (75, "合わせ目をとめない", 0)):
        box(ax, x - 18, 14, 36, 16, "#f7f3e8", "#777"); [ax.add_patch(matplotlib.patches.Ellipse((x + d, 22), 6, 16, fc="#fffdf6", ec="#777", lw=2)) for d in (-18, 18)]
        if s: box(ax, x - 15, 21, 30, 3, "#bfe3cf", GR); T(ax, x, 26.6, "テープ", GR, 18)
        else: ax.plot((x - 15, x + 15), (22.5, 22.5), color=OR, lw=4); T(ax, x, 26.6, "すき間", OR, 18)
        T(ax, x, 40, t, fs=20); T(ax, x, 6, "ほとんどねじれない" if s else "軽い力でねじれる", GR if s else OR, 20); 
        for d, c in ((-23, 1), (23, -1)): ax.annotate("", (x + d, 22 + 8 * c), (x + d, 22 - 8 * c), arrowprops=dict(arrowstyle="-|>", color="k", lw=2.5, mutation_scale=20))
    save(fig, p)
def c7():
    d = load(7)["B"]; fig, ax, p = fg(7, "01_ボルトの位置", figsize=(8.6, 4.6)); ax.plot(d[:, 0], d[:, 1], "o-", color=BL, ms=10); ax.set(xlabel="立てた板の外側からボルトまでの距離 [mm]", ylabel="軸の動き [µm]", xlim=(0, 40), ylim=(0, 95), title="座金の所を固定、床なし、50 N で押す"); [ax.text(a, b + 5, f"{b:.0f}", ha="center", fontsize=19) for a, b in d]; save(fig, p)
def c8():
    d = load(8)      # 動きと応力は、本文の別の節で見せるので、図を分ける
    for name, i, y, top, title in (("01_細かくしたとき", 2, "軸の動き [µm]", 75, "要素の細かさと、軸の動き"), ("01_2_角の応力", 3, "角の応力 [MPa]", 95, "要素の細かさと、内側の角の応力")):
        fig, ax, p = fg(8, name, figsize=(8.6, 4.8))
        for k, c, n in (("sharp", OR, "直角の角"), ("round", BL, "丸い角（半径 3 mm）")): a = d[k]; ax.plot(3 / a[:, 0], a[:, i], "o-", color=c, label=n, ms=9)
        ax.set(ylabel=y, ylim=(0, top), xlim=(0, 33), xlabel="厚さ 3 mm を何個に分けたか", title=title); ax.legend(frameon=False, loc="lower right" if i == 2 else "upper left"); save(fig, p)
def c9():
    fig, ax, p = pic(9, "M1_紙を引く実験", 100, 52, (9, 4.9))
    for x, n in ((17, "切り込み 6 mm"), (50, "丸い穴 6 mm"), (83, "穴なし、幅 10 mm")):
        w = 24 if x != 83 else 15; box(ax, x - w / 2, 10, w, 34, "#fbf7ec", "#777"); T(ax, x, 4, n, fs=18); arrow(ax, (x, 44), (x, 51.5)); 
        if x == 17: ax.plot((x - 4.5, x + 4.5), (27, 27), color="k", lw=3)
        if x == 50: ax.add_patch(Circle((x, 27), 4.5, fc="w", ec="k", lw=2))
    save(fig, p)
def c10():
    d = load(10)["rows"]; fig, ax, p = fg(10, "01_重さと動き", figsize=(8.8, 5.6)); n = ["鋼 3", "アルミ 3", "アルミ 5", "", "PLA 8", "PLA 5＋リブ 4", "PLA 6＋リブ 5", "PLA 8＋リブ 5"]; ax.axhspan(0, .1, color="#e3f1e8"); ax.text(99, .088, "目標 0.1 mm 以下", color=GR, fontsize=18, va="center", ha="right")
    off = {0: (0, -.017, "center"), 1: (2.5, 0, "left"), 2: (2.5, 0, "left"), 4: (2.5, 0, "left"), 5: (-2.5, .012, "right"), 6: (-2.5, 0, "right"), 7: (0, -.016, "center")}
    for i, (a, w) in enumerate(d):
        if i == 3: continue
        ax.plot(w, a, "o", ms=13, color=BL if i < 3 else OR); ax.text(w + off[i][0], a + off[i][1], n[i], fontsize=18, ha=off[i][2], va="center")
    ax.text(99, .247, "橙：PLA　青：金属\nPLA 3 は 5.5 mm（図の外）", fontsize=17, ha="right", va="top"); ax.set(xlabel="金具の重さ [g]", ylabel="50 N で押したときの軸の動き [mm]", xlim=(0, 100), ylim=(0, .26)); save(fig, p)
    fig, ax, p = pic(10, "M1_金具の実験", 100, 62, (9, 5.8)); box(ax, 0, 30, 24, 5, "#e9dcc6", "#8a6d3b"); box(ax, 2, 6, 5, 24, "#e9dcc6", "#8a6d3b"); T(ax, 11, 40, "机", fs=18)
    box(ax, 24, 12, 4, 30, "#d9c7a5", "#8a6d3b"); T(ax, 26, 50, "板を机の端に\nクランプで固定", fs=17); ax.add_patch(Polygon([(28, 38), (28, 18), (30, 18), (30, 36), (50, 36), (50, 38)], fc=LB, ec=BL, lw=2)); T(ax, 47, 43, "金具", BL); ax.plot((22, 32), (27, 27), color="#555", lw=5); T(ax, 38, 26, "ねじ", fs=18)
    ax.plot((42, 42), (36, 14), color="k", lw=2); box(ax, 37.5, 1, 9, 13); T(ax, 42, 7, "水", BL, 18); T(ax, 57, 22, "長いひも", fs=18); ax.plot((43, 50), (21, 22), color=GY, lw=1.5); ax.plot((50, 84), (37, 37), color=GR, lw=5); T(ax, 71, 43, "ストロー 300 mm", GR, 18); box(ax, 87, 14, 3, 42, "#fff", "#555"); [ax.plot((87, 88.6), (y, y), color="#555", lw=1.5) for y in range(16, 56, 2)]; T(ax, 86, 9, "ものさし", fs=18); arrow(ax, (82, 35), (82, 25)); save(fig, p)
for k in sys.argv[1:] or (1, 2, 3, 4, 7, 8, 9, 10): globals()[f"c{k}"]()
