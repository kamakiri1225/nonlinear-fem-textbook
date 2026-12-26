"""4日目：並列の棒2本で、べき乗 p が「ある・なし」を選ばせることを確かめる"""
from math import lgamma, log

n, m = 60 * 20, 60 * 20 * 4 // 10            # 1200 要素のうち 480 要素に材料を置く
print(f"置き方の数は約 10^{(lgamma(n+1) - lgamma(m+1) - lgamma(n-m+1)) / log(10):.0f} 通り")

print("rho1  rho2    C(p=1)   C(p=3)")
for r1 in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
    r2 = 1 - r1                              # 材料の合計は 1 で一定
    C = [1 / (r1 ** p + r2 ** p) for p in (1, 3)]   # 式(13) C = F^2 / (k1 + k2)、F = k0 = 1
    print(f"{r1:.1f}   {r2:.1f}   {C[0]:7.3f}  {C[1]:7.3f}")
