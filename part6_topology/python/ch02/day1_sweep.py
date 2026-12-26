"""1日目：パラスタ（高さを 1 つだけ変える）"""
import csv
from arm import *

# ==== パラスタの設定 ====
HEIGHTS = [60, 70, 80, 90, 100, 110, 120]    # 変えるもの：アームの高さ [mm]
LIMIT = 0.100                                # 合格の条件：たわみ [mm] 以下

if __name__ == "__main__":
    # 手順5：手計算と比べる（コードを信じてよいか）
    I = T * 80 ** 3 / 12
    print(f"手計算（曲げだけ） 高さ 80 mm のたわみ = {F * L**3 / (3 * E * I):.4f} mm")
    print(f"有限要素法         高さ 80 mm のたわみ = {analyze(straight(80))['defl']:.4f} mm")
    # 手順5：網目を細かくしても答えが変わらないか
    for nx, ny in ((10, 2), (20, 4), (40, 6), (80, 12)):
        print(f"  要素 {nx:2d} x {ny:2d}  たわみ = {analyze(straight(80), nx, ny)['defl']:.4f} mm")
    # 手順6：高さを順に変えて計算し、表に残す
    print("高さ[mm]  質量[kg]  たわみ[mm]  固有振動数[Hz]  判定")
    with open("results/day1.csv", "w", newline="", encoding="utf-8-sig") as fp:
        out = csv.writer(fp); out.writerow(["高さ[mm]", "質量[kg]", "たわみ[mm]", "固有振動数[Hz]"])
        for h in HEIGHTS:
            r = analyze(straight(h)); out.writerow([h, r["mass"], r["defl"], r["freq"]])
            print(f"{h:6d}  {r['mass']:9.2f}  {r['defl']:9.3f}  {r['freq']:11.0f}      {'合格' if r['defl'] <= LIMIT else '不合格'}")
