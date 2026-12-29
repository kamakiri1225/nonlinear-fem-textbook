"""1 つの温度・3 区画（OpenModelica）・OpenFOAM の液温を比べるグラフを描く。

  python ch03_tank3.py   → ../fig/ch03/tank3_compare.png（入力は同じ場所の tank3_compare.csv）
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parents[1] / "fig/ch03"
d = np.genfromtxt(out/"tank3_compare.csv", delimiter=",", names=True)
plt.rcParams.update({"font.family": ["Meiryo", "Yu Gothic"], "font.size": 17,
                     "axes.spines.right": False, "axes.spines.top": False, "axes.grid": True, "grid.alpha": .22})
C = ["#d84315", "#2e7d32", "#0277bd"]
t = d["time_s"]
fig, axs = plt.subplots(1, 2, figsize=(11.5, 6), sharey=True, layout="constrained")
for ax, s, name in zip(axs, ("om", "of"), ("OpenModelica（3 区画）", "OpenFOAM（27 万セル）")):
    for k in (1, 2, 3):
        y = d[f"{s}_tank{k}_C"]
        ax.plot(t, y, color=C[k-1], lw=3.5, ls="--" if k == 1 and s == "om" else "-", zorder=4-k if k > 1 else 5)
    ax.set_title(name, weight="bold"); ax.set(xticks=(0, 500, 1000), xlim=(0, 1040), ylim=(24.95, 26.6), xlabel="運転時間 [秒]")
axs[0].set_ylabel("液温 [℃]")
for ax, items in ((axs[0], ((26.34, "区画 1・2（ほぼ重なる）", C[0]), (25.56, "区画 3", C[2]))),
                  (axs[1], ((26.45, "区画 1", C[0]), (26.0, "区画 2", C[1]), (25.55, "区画 3", C[2])))):
    for y, s, c in items: ax.text(985, y, s, color=c, ha="right", weight="bold")
fig.savefig(out/"tank3_compare.png", dpi=120)
