"""第5章 5.4節：棒を1次元の有限要素で解く（剛性行列の組み立てを見る）"""
import numpy as np

E = 205000.0            # ヤング率 MPa
L = 100.0               # 長さ mm
areas = [20.0, 10.0]    # 要素ごとの断面積 mm^2（太い棒と細い棒）
P = 1000.0              # 右端の力 N

n_el = len(areas)
le = L / n_el
K = np.zeros((n_el + 1, n_el + 1))
for e, A in enumerate(areas):
    k = E * A / le * np.array([[1, -1], [-1, 1]])
    K[e:e + 2, e:e + 2] += k                 # 重なる節点は足し算になる
    print(f"要素{e + 1}: EA/L = {E * A / le:.0f} N/mm")
print("全体剛性行列 K =\n", K)

f = np.zeros(n_el + 1); f[-1] = P
u = np.zeros(n_el + 1)
u[1:] = np.linalg.solve(K[1:, 1:], f[1:])    # 左端 u1 = 0 の行と列を外して解く
print("変位 u [mm] =", u)
for e, A in enumerate(areas):
    B = np.array([-1, 1]) / le               # 1次元の B 行列
    eps = B @ u[e:e + 2]
    print(f"要素{e + 1}: ひずみ {eps:.6e}, 応力 {E * eps:.3f} MPa, P/A = {P / A:.3f} MPa")
print("反力 [N] =", (K @ u - f)[0])
