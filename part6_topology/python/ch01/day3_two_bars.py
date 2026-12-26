"""3日目：直列の棒2本に、決まった量の材料を配る（単位 N, mm）"""
import numpy as np

F, L, E, A = 1000.0, 200.0, 200000.0, 30.0   # 力, 1本の長さ, ヤング率, 断面積の合計

def solve(a1, a2):
    """断面積 a1, a2 のときの変位を剛性行列で解き、C = f^T u を返す"""
    k1, k2 = E * a1 / L, E * a2 / L
    K = np.array([[k1 + k2, -k2], [-k2, k2]])
    f = np.array([F, F])                     # つなぎ目と先端を、それぞれ F で引く
    return f @ np.linalg.solve(K, f)

print("  a1    a2      C[N mm]   ∂C/∂a1   ∂C/∂a2")
for a1 in (10, 15, 18, 20, 22, 25):
    a2 = A - a1; h = 1e-4
    g1 = (solve(a1 + h, a2) - solve(a1 - h, a2)) / (2 * h)   # 棒1だけを少し太くしたときの変化
    g2 = (solve(a1, a2 + h) - solve(a1, a2 - h)) / (2 * h)   # 棒2だけを少し太くしたときの変化
    print(f"{a1:4.0f}  {a2:4.0f}  {solve(a1, a2):10.1f}  {g1:7.2f}  {g2:7.2f}")

a = np.linspace(1, 29, 2801)
C = np.array([solve(x, A - x) for x in a])
print(f"いちばん硬い配り方：a1 = {a[C.argmin()]:.2f} mm2, a2 = {A - a[C.argmin()]:.2f} mm2, C = {C.min():.1f} N mm")
