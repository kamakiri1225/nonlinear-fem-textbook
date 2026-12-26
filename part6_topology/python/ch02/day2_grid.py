"""2日目：パラスタ（根元と先端の高さを、総当たりで変える）"""
import csv
from arm import *

# ==== パラスタの設定 ====
H1 = [60, 80, 100, 120, 140]     # 根元の高さ [mm]
H2 = [20, 40, 60, 80, 100]       # 先端の高さ [mm]
LIMIT = 0.100                    # たわみの上限 [mm]

if __name__ == "__main__":
    R = {(a, b): analyze(taper(a, b)) for a in H1 for b in H2}      # 5 x 5 = 25 通り
    with open("results/day2.csv", "w", newline="", encoding="utf-8-sig") as fp:
        out = csv.writer(fp); out.writerow(["根元[mm]", "先端[mm]", "質量[kg]", "たわみ[mm]", "固有振動数[Hz]"])
        for (a, b), r in R.items(): out.writerow([a, b, r["mass"], r["defl"], r["freq"]])
    for name, key, digit in (("質量 [kg]", "mass", 2), ("たわみ [mm]", "defl", 3)):
        print(name + "\n  根元＼先端" + "".join(f"{b:8d}" for b in H2))
        for a in H1: print(f"  {a:8d}  " + "".join(f"{R[a, b][key]:8.{digit}f}" for b in H2))
    ok = sorted([(round(r["mass"], 3), a, b, r["defl"]) for (a, b), r in R.items() if r["defl"] <= LIMIT])
    print(f"合格は 25 通りのうち {len(ok)} 通り。軽い順に 4 つ：")
    for m, a, b, d in ok[:4]: print(f"  根元 {a:3d}  先端 {b:3d}  質量 {m:.2f} kg  たわみ {d:.3f} mm")
