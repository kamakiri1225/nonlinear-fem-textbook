"""6 区画それぞれで、OpenModelica と OpenFOAM の液温を重ねたグラフを描く。

  python ch03_tank6.py   → ../fig/ch03/tank6_compare.png（入力は同じ場所の tank6_compare.csv）
  グラフの並びは、タンクを上から見た区画の並びと同じ（下が手前）。
"""
from ch03_tank3 import compare

compare(6, [[5, 6], [3, 4], [1, 2]], (11.5, 11.5),
        {1: "戻り口", 2: "出入口なし", 3: "温調器の吸込", 4: "ポンプ 1", 5: "ポンプ 2", 6: "温調器の戻り"})
