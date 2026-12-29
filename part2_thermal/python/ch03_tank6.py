"""6 区画に分けたときの液温を、OpenModelica と OpenFOAM で比べる図を描く。

  python ch03_tank6.py   → ../fig/ch03/tank6_compare.png、tank6_map.png（入力は tank6_compare.csv）
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parents[1] / "fig/ch03"
d = np.genfromtxt(out/"tank6_compare.csv", delimiter=",", names=True)
plt.rcParams.update({"font.family": ["Meiryo", "Yu Gothic"], "font.size": 17,
                     "axes.spines.right": False, "axes.spines.top": False})
C = ["#8b0000", "#e8590c", "#b08900", "#2e7d32", "#5e35b1", "#00838f"]
NAMES = (("om", "OpenModelica（6 区画）"), ("of", "OpenFOAM（27 万セル）"))
t = d["time_s"]

# 時間変化
fig, axs = plt.subplots(1, 2, figsize=(11.5, 6.4), sharey=True, layout="constrained")
for ax, (s, name) in zip(axs, NAMES):
    for k in range(1, 7):
        ax.plot(t, d[f"{s}_tank{k}_C"], color=C[k-1], lw=3.2)
    ax.set_title(name, weight="bold"); ax.grid(alpha=.22)
    ax.set(xticks=(0, 500, 1000), xlim=(0, 1420), ylim=(24.95, 26.6), xlabel="運転時間 [秒]")
axs[0].set_ylabel("液温 [℃]")
LABEL = ((axs[0], ((26.25, "区画 1〜3", 0), (26.09, "区画 4", 3), (25.76, "区画 5", 4), (25.05, "区画 6", 5))),
         (axs[1], ((26.36, "区画 1・2", 0), (26.21, "区画 3", 2), (26.05, "区画 4", 3), (25.84, "区画 5", 4), (25.65, "区画 6", 5))))
for ax, items in LABEL:
    for y, s, c in items:
        ax.text(1030, y, s, color=C[c], va="center", weight="bold")
fig.savefig(out/"tank6_compare.png", dpi=120)

# 1,000 秒後の温度を、上から見た並びで示す
fig, axs = plt.subplots(1, 2, figsize=(10, 8.2), layout="constrained")
for ax, (s, name) in zip(axs, NAMES):
    v = np.array([d[f"{s}_tank{k}_C"][-1] for k in range(1, 7)]).reshape(3, 2)
    im = ax.imshow(v, origin="lower", cmap="turbo", vmin=25, vmax=26.5, extent=(0, .5, 0, .9))
    for k in range(6):
        x, y = .125 + .25*(k % 2), .15 + .3*(k // 2)
        ax.text(x, y, f"区画 {k+1}\n{v[k//2, k%2]:.2f} ℃", ha="center", va="center", fontsize=22, weight="bold",
                bbox=dict(fc="white", ec="none", alpha=.85, boxstyle="round,pad=.25"))
    ax.set_title(name, weight="bold", fontsize=20)
    ax.set(xticks=(0, .25, .5), yticks=(0, .3, .6, .9), xlabel="幅 [m]")
    ax.axvline(.25, color="white", lw=2); ax.axhline(.3, color="white", lw=2); ax.axhline(.6, color="white", lw=2)
axs[0].set_ylabel("長さ [m]（下が手前）")
fig.colorbar(im, ax=axs, label="液温 [℃]", shrink=.8, ticks=(25, 25.5, 26, 26.5))
fig.savefig(out/"tank6_map.png", dpi=110)
