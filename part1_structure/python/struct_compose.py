"""ParaView の画像に題と色の見本を足す。  python3 struct_compose.py [章]"""
import sys
from figstyle import *
PV = ROOT / "results/pv"
def sheet(rows, bar, size, k=0, fs=22, asp=.045):
    """rows = [[(画像, 題), ...], ...]"""
    fig = plt.figure(figsize=size, layout="constrained"); g = fig.add_gridspec(len(rows) + 1, len(rows[0]), height_ratios=[14] * len(rows) + [.8]); fig.get_layout_engine().set(h_pad=.14)
    for r, row in enumerate(rows):
        for c, (f, t) in enumerate(row): ax = fig.add_subplot(g[r, c]); ax.imshow(plt.imread(PV / f"{f}_{k}.png")); ax.axis("off"); ax.set_title(t, fontsize=fs)
    cax = fig.add_subplot(g[-1, :]); b = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(bar[1], bar[2]), bar[0]), cax=cax, orientation="horizontal"); b.set_label(bar[3], fontsize=20); b.ax.tick_params(labelsize=18); cax.set_box_aspect(asp); return fig
def anim(ch, name, rows, bar, size, colors=48, **k): F = [fig_image(sheet(rows, bar, size, i, **k), 72) for i in range(5)]; (ROOT / f"fig/ch{ch:02d}").mkdir(parents=True, exist_ok=True); save_gif(ROOT / f"fig/ch{ch:02d}/{name}.gif", [F[i] for i in (0, 1, 2, 3, 4, 4, 4, 3, 2, 1)], 160, colors)
def out(ch, name, *a, **k): (ROOT / f"fig/ch{ch:02d}").mkdir(parents=True, exist_ok=True); fig = sheet(*a, **k); fig.savefig(ROOT / f"fig/ch{ch:02d}/{name}.png", dpi=115, facecolor="w"); plt.close(fig)
def c1(): anim(1, "P1_棚板のたわみ", [[("shelf", "本 15 kg を載せた棚板（動きは 32 倍に拡大）")]], ("turbo", 0, 2.8, "下がった量 [mm]"), (10, 5.4))
def c2(): out(2, "P1_支え方と応力", [[("simple", "両端に載せる（中央を 1000 N で押す）")], [("clamped", "両端を固定（中央を 1000 N で押す）")], [("cantilever", "左だけを固定（先を 1000 N で押す）")]], ("coolwarm", -40, 40, "長さ方向の応力 [MPa]（赤は引張、青は圧縮。±40 を超えると同じ色）"), (11, 9.6))
def c3(): out(3, "P1_段のある棒", [[("step", "左は 10 mm 角、右は 5 mm 角。2500 N で引っ張る")]], ("turbo", 0, 120, "長さ方向の応力 [MPa]"), (11, 5.8))
def c4(): anim(4, "P1_管のねじり", [[("closed", "閉じた管\n0.003° ねじれる"), ("slit", "切れ目のある管\n3.5° ねじれる")]], ("turbo", 0, 25, "せん断応力 [MPa]（どちらも 1 N·m。ねじれは 10 倍に描く）"), (9, 7.6), 40)
def c7():
    bar = ("coolwarm", -75, 75, "左右の動き [µm]（赤は右、青は左。形の動きは 100 倍）")      # 7.3 節と 7.4 節で別々に見せる
    out(7, "P1_支え方のちがい", [[("sup_a", "ア　底の面を全部固定\n28 µm"), ("sup_c", "イ　座金の所だけ固定、床なし\n70 µm")]], bar, (11, 6.6))
    out(7, "P2_押すと引く", [[("sup_dp", "ウ　床あり、右へ押す\n70 µm"), ("sup_dm", "エ　床あり、左へ引く\n37 µm")]], bar, (11, 6.6))
def c8():
    out(8, "P1_角の応力", [[(f"sharp{m}", f"直角の角\n要素 {t} mm") for m, t in ((4, "0.75"), (8, "0.38"), (16, "0.19"))], [(f"round{m}", f"丸い角\n要素 {t} mm") for m, t in ((4, "0.75"), (8, "0.38"), (16, "0.19"))]], ("turbo", 0, 45, "最大主応力 [MPa]（45 を超えると同じ色）"), (12, 9.6))
def c9():
    out(9, "P1_ミーゼス応力", [[("mises", "左へ 50 N で引いたときのミーゼス応力")]], ("turbo", 0, 35, "ミーゼス応力 [MPa]"), (8, 8.2)); out(9, "P2_主応力", [[("worst", "内側から見る"), ("back", "外側から見る")]], ("coolwarm", -35, 35, "大きさが最大の主応力 [MPa]（赤は引張、青は圧縮）"), (11, 6.6))
def c9b(): out(9, "P3_色の範囲", [[("mises", "赤が 35 MPa"), ("wide", "赤が 350 MPa")]], ("turbo", 0, 1, "青は 0、赤は範囲の上の端"), (11, 6.6))
def c10(): out(10, "P1_案の比較", [[("101", "鋼 3 mm\n0.07 mm（形は 40 倍）"), ("104", "PLA 3 mm\n5.5 mm（形は 2 倍）")], [("105", "PLA 8 mm\n0.22 mm（形は 40 倍）"), ("106", "PLA 5 mm＋リブ 4 mm\n0.08 mm（形は 40 倍）")]], ("turbo", 0, .25, "軸の方向の動き [mm]（0.25 を超えると同じ色）"), (11, 11.6))
for k in sys.argv[1:] or (1, 2, 3, 4, 7, 8, 9, "9b", 10): globals()[f"c{k}"]()
