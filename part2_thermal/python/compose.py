"""ParaView の画像に、題・色の見本・注記を足す。  python3 compose.py"""
from figstyle import *
import numpy as np
PV = ROOT / "results/pv"


def panel(ch, name, items, bar, title=None, size=(12, 7), note=None, ret=False):
    """items = [(画像, 見出し)]、bar = (色の名前, 下限, 上限, ラベル)"""
    fig = plt.figure(figsize=size, layout="constrained"); g = fig.add_gridspec(2, len(items), height_ratios=[14, .75])
    for i, (f, t) in enumerate(items):
        im = plt.imread(PV / f"{f}.png"); m = np.where((im[..., :3] < .985).any(-1)); y0, y1, x0, x1 = m[0].min(), m[0].max(), m[1].min(), m[1].max(); p = 12
        ax = fig.add_subplot(g[0, i]); ax.imshow(im if ret else im[max(y0 - p, 0):y1 + p, max(x0 - p, 0):x1 + p]); ax.axis("off"); ax.set_title(t, fontsize=23)
    cax = fig.add_subplot(g[1, :]); c = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(bar[1], bar[2]), bar[0]), cax=cax, orientation="horizontal"); c.set_label(bar[3], fontsize=22); c.ax.tick_params(labelsize=20)
    cax.set_box_aspect(.045)
    if title: fig.suptitle(title, fontsize=24)
    if note: fig.text(.01, .01, note, fontsize=14, color=GY)
    if ret: return fig_image(fig, 80)
    save(fig, ROOT / f"fig/ch{ch:02d}/{name}.png")


I, C = "turbo", "coolwarm"
panel(1, "P1_棒の温度", [("fin", "鋼の棒（断面 10×10 mm、長さ 300 mm）")], (I, 20, 100, "温度 [℃]"), size=(11, 5.4))
panel(2, "P1_放熱板の温度", [("sink_al", "アルミ（最高 68.9 ℃）"), ("sink_st", "鋼（最高 87.0 ℃）")], (I, 55, 87, "温度 [℃]"), size=(12, 6.2))
panel(5, "P1_バイメタル", [("bimetal", "80 ℃ 温めたバイメタル（変形は 5 倍、線は元の形）")], (I, 0, 3.2, "上への変位 [mm]"), size=(11, 6))
panel(6, "P1_管の温度と応力", [("pipe_peak_T", "8.5 秒：温度"), ("pipe_end_T", "120 秒：温度")], (I, 20, 300, "温度 [℃]"), size=(11, 6.6))
panel(6, "P2_管の応力", [("pipe_peak_hoop", "8.5 秒：周方向の応力"), ("pipe_end_hoop", "120 秒：周方向の応力")], (C, -400, 400, "周方向の応力 [MPa]（− は圧縮）"), size=(11, 6.6))
panel(7, "P1_工作機械の熱変位", [("machine", "定常の温度と変形（変形は 4000 倍、線は元の形）")], (I, 20, 35, "温度 [℃]"), size=(9.5, 10))
panel(7, "P3_影響の地図", [("sens", "どこが温まると、主軸の先が上下に動くか")], (C, -1.5, 1.5, "1000 cm³ を 1 ℃ 温めたときの動き [µm]（赤は上、青は下）"), size=(9.5, 10))
fig = plt.figure(figsize=(15, 8.6), layout="constrained"); g = fig.add_gridspec(2, 3, height_ratios=[14, .75])
for i, (f, t, b) in enumerate((("map_dT", "温度の上がり [℃]", (I, 0, 15)), ("map_Sz", "感度 [µm/℃]", (C, -1.5, 1.5)), ("map_W", "掛け算：寄与 [µm]", (C, -6, 6)))):
    im = plt.imread(PV / f"{f}.png"); m = np.where((im[..., :3] < .985).any(-1)); ax = fig.add_subplot(g[0, i]); ax.imshow(im[m[0].min():m[0].max(), m[1].min():m[1].max()]); ax.axis("off"); ax.set_title(t, fontsize=26)
    c = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(*b[1:]), b[0]), cax=fig.add_subplot(g[1, i]), orientation="horizontal"); c.ax.tick_params(labelsize=22); c.ax.locator_params(nbins=5)
save(fig, ROOT / "fig/ch07/P4_感度と温度の掛け算.png")
save_gif(ROOT / "fig/ch04/P1_鋼の板の冷却.gif", [panel(0, "", [(f"cool_{i}", f"{i} 分後")], (I, 20, 800, "温度 [℃]"), size=(9, 6.6), ret=True) for i in (0, 1, 5, 10, 30)], 1300)
save_gif(ROOT / "fig/ch07/P2_暖機のアニメ.gif", [panel(0, "", [(f"warm_{i}", f"主軸 100 W、{i} 時間後（変形 4000 倍）")], (I, 20, 35, "温度 [℃]"), size=(9, 9.4), ret=True) for i in range(9)], 700, 48)
