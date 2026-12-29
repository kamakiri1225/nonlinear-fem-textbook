"""区画ごとに、OpenModelica と OpenFOAM の液温を重ねたグラフを描く。

  python ch03_tank3.py   → ../fig/ch03/tank3_compare.png（入力は同じ場所の tank3_compare.csv）
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OM, OF = "#d84315", "#1565c0"


def compare(n, layout, figsize, places):
    """layout は区画番号の並び。区画ごとに 2 本の線を重ね、1,000 秒後の値と差を書く。"""
    out = Path(__file__).resolve().parents[1] / "fig/ch03"
    d = np.genfromtxt(out/f"tank{n}_compare.csv", delimiter=",", names=True)
    plt.rcParams.update({"font.family": ["Meiryo", "Yu Gothic"], "font.size": 19,
                         "axes.spines.right": False, "axes.spines.top": False, "axes.grid": True, "grid.alpha": .25})
    fig, axs = plt.subplots(*np.shape(layout), figsize=figsize, sharex=True, sharey=True, layout="constrained")
    for ax, k in zip(np.ravel(axs), np.ravel(layout)):
        om, of = d[f"om_tank{k}_C"], d[f"of_tank{k}_C"]
        ax.plot(d["time_s"], of, color=OF, lw=3.2, label="OpenFOAM（区画の平均）")
        ax.plot(d["time_s"], om, color=OM, lw=3.2, ls=(0, (5, 1.6)), label="OpenModelica")
        ax.set_title(f"区画 {k}（{places[k]}）", weight="bold", fontsize=20)
        ax.set(xticks=(0, 500, 1000), xlim=(0, 1040), yticks=(25, 25.5, 26, 26.5), ylim=(24.93, 26.6))
        low = om[-1] < 25.3   # 線が下にある区画では、文字を少し上げる
        y = .14 if low else .06
        for i, (name, v, c) in enumerate((("OpenFOAM", of, OF), ("OpenModelica", om, OM))):
            ax.text(.98, y + .12*(1-i), f"{name}　{v[-1]:.2f} ℃", color=c, transform=ax.transAxes, ha="right", weight="bold", fontsize=18)
    fig.supxlabel("運転時間 [秒]", fontsize=19)
    fig.supylabel("液温 [℃]", fontsize=19)
    fig.legend(*np.ravel(axs)[0].get_legend_handles_labels(), loc="outside upper center", ncols=2, frameon=False, fontsize=20)
    fig.savefig(out/f"tank{n}_compare.png", dpi=110)


if __name__ == "__main__":
    compare(3, [[3], [2], [1]], (10, 11.5), {1: "手前・戻り口", 2: "中央・ポンプ 1 と温調器の吸込", 3: "奥・ポンプ 2 と温調器の戻り"})
