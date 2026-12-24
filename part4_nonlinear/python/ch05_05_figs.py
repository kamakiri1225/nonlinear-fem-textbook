"""第5章のグラフ"""
import json
import numpy as np
from figstyle import *
from ch05_models import PCR
FIG, RES = ROOT / "fig" / "ch05", ROOT / "results" / "ch05"; FIG.mkdir(exist_ok=True); z = np.load(RES / "calc.npz")

# 01 大たわみ
T, F = z["big"], z["bigf"]; q = np.r_[0, T[:, 0]]; fig, ax = plt.subplots(figsize=(8, 6.4), layout="constrained")
ax.plot([0, 3], [0, 1], "--", color=GY, label="線形（微小変形）")
for k, c, n in ((4, BL, "下がった量"), (3, OR, "先端が根元に近づいた量")): ax.plot(q, np.r_[0, T[:, k]], color=c, label=n + "（理論）"); ax.plot(T[1::2, 0], F[1::2, k == 4 and 1 or 0], "+", color="k", ms=15, mew=2.2, label="FrontISTR" if k == 3 else None)
ax.set(xlabel="荷重（P L² / EI）", ylabel="はりの長さに対する割合", xlim=(0, 10.2), ylim=(0, 1.42), yticks=[0, .2, .4, .6, .8, 1]); ax.legend(frameon=False, loc="upper right", fontsize=16); save(fig, FIG / "01_大たわみ.png")

# 02 軸の力と横の硬さ
s = z["stiff"]; fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.axhline(0, color=GY, lw=1); ax.axvline(0, color=GY, lw=1)
ax.plot(s[:, 0], s[:, 2], color="#aaaaaa", lw=8, label="理論"); ax.plot(s[:, 0], s[:, 1], "o", color=BL, ms=9, label="Python"); ax.text(-2.9, .25, "← 引っ張る", color=GR); ax.text(1.05, 3.2, "押す →", color=OR, ha="right"); ax.annotate("座屈", (1, 0), (.3, -.55), color=OR)
ax.set(xlabel="軸の力 ÷ 座屈荷重", ylabel="横の硬さ（力がないとき 1）", xlim=(-3.1, 1.15), ylim=(-.7, 4.2)); ax.legend(frameon=False); save(fig, FIG / "02_軸の力と硬さ.png")

# 03 座屈の形
fig, axs = plt.subplots(1, 3, figsize=(8, 6.6), layout="constrained", sharey=True); R = json.loads((RES / "calc.json").read_text())["buck"]
for i, ax in enumerate(axs):
    m = z["modes"][i][:, 1]; m = m / m[np.argmax(np.abs(m))]; ax.plot(0 * z["mx"], z["mx"], "--", color=GY, lw=2); ax.plot(m, z["mx"], color=(BL, OR, GR)[i], lw=6); ax.set(xlim=(-1.35, 1.35), ylim=(-3, 106), xticks=[], title=f"{i+1} 番目\n{R[0][i]*PCR:.0f} N")
axs[0].set_ylabel("根元からの高さ [mm]"); save(fig, FIG / "03_座屈の形.png")

# 04 柱
fig, ax = plt.subplots(figsize=(8, 6.2), layout="constrained"); t = z["colth"]; ax.axhline(1, color=GY, ls=":", lw=2); ax.plot(np.r_[0, 0, t[:, 1]], np.r_[0, 1, t[:, 0]], color="#aaaaaa", lw=8, label="理論（横の力なし）")
a, b = z["col0.002"], z["col0.02"]; ax.plot(np.r_[0, a[:, 1]], np.r_[0, a[:, 0]], color=BL, label="横の力 0.2 %"); ax.plot(np.r_[0, b[:, 1]], np.r_[0, b[:, 0]], color=OR, label="横の力 2 %"); ax.plot(z["colf"][1::2], a[1::2, 0], "+", color="k", ms=15, mew=2.2, label="FrontISTR（0.2 %）")
ax.set(xlabel="先端が横に動いた量 ÷ 柱の長さ", ylabel="押す力 ÷ 座屈荷重", xlim=(-.01, .8), ylim=(0, 1.4)); ax.legend(frameon=False, loc="lower right"); save(fig, FIG / "04_柱の座屈.png")

# 05 アーチ
d, l = z["arch"], z["load"]; fig, ax = plt.subplots(figsize=(8, 6.2), layout="constrained"); ax.plot(np.r_[0, d[:, 0]], np.r_[0, d[:, 1]], color=BL, label="変位を決める（Python）"); ax.plot(d[1::3, 0], z["archf"][1::3], "+", color="k", ms=15, mew=2.2, label="変位を決める（FrontISTR）")
k = l[:, 0] <= 360; ax.plot(l[k, 1], l[k, 0], "o", color=OR, ms=9, label="力を増やす（Python）"); ax.plot(l[~k, 1], l[~k, 0], "o", color=OR, ms=9); arrow(ax, (l[k, 1][-1] + .3, 372), (l[~k, 1][0] - .4, 380)); ax.text(9.2, 392, "飛び移る", color=OR, ha="center")
ax.set(xlabel="頂点が下がった量 [mm]", ylabel="押す力 [N]", xlim=(0, 18), ylim=(0, 860), yticks=range(0, 601, 100)); ax.legend(frameon=False, loc="upper left"); save(fig, FIG / "05_アーチの飛び移り.png")

# 06 やわらかいばねを通して押す
o = z["arc"]; o = o[o[:, 0] < 18]; k = 25.0; fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(np.r_[0, o[:, 0]], np.r_[0, o[:, 1]], color=BL, label="アーチの頂点"); ax.plot(np.r_[0, o[:, 0] + o[:, 1] / k], np.r_[0, o[:, 1]], color=OR, label="ばねの端")
ax.set(xlabel="動いた量 [mm]", ylabel="押す力 [N]", xlim=(0, 40), ylim=(0, 700)); ax.legend(frameon=False, loc="upper left"); save(fig, FIG / "06_跳ね返り.png")
x = o[:, 0] + o[:, 1] / k; i = np.argmax(x[:np.argmin(o[8:, 1]) + 8]); print("ばねの端の最大、最小", x[i], x[i:i+40].min(), o[:, 1].max())
