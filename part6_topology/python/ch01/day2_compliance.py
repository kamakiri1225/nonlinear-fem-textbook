"""2日目：コンプライアンス C = f^T u = u^T K u を、直列のばね2本で確かめる（単位 N, mm）"""
import numpy as np

k1, k2 = 100.0, 50.0             # ばね定数 [N/mm]
f = np.array([0.0, 100.0])       # 節点1と節点2にかける力 [N]（先端だけを引く）

K = np.array([[k1 + k2, -k2],    # 全体の剛性行列（壁につながる節点0は固定なので除いてある）
              [-k2,      k2]])
u = np.linalg.solve(K, f)        # 式(4) K u = f

C_load = f @ u                   # 式(5) 力 × 変位
C_quad = u @ K @ u               # 式(6)
c1 = k1 * u[0] ** 2              # ばね1の分（伸び = u1）
c2 = k2 * (u[1] - u[0]) ** 2     # ばね2の分（伸び = u2 - u1）

print(f"変位 u1 = {u[0]:.3f} mm, u2 = {u[1]:.3f} mm")
print(f"f^T u = {C_load:.1f} N mm,  u^T K u = {C_quad:.1f} N mm")
print(f"ばね1の分 = {c1:.1f},  ばね2の分 = {c2:.1f},  合計 = {c1 + c2:.1f} N mm")
