"""第5章 5.6〜5.10節：1要素の引張りを、手計算と同じ順番でたどる"""
import numpy as np
import fem2d as fe

np.set_printoptions(precision=5, suppress=True, linewidth=140)
E, nu, t = 205000.0, 0.3, 1.0
xy = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], float)
elems = np.array([[0, 1, 2, 3]])
D = fe.d_matrix(E, nu)

print("--- 積分点1での計算 ---")
xi, eta, w = fe.gauss_points(2)[0]
N, dN = fe.shape(xi, eta)
B, detJ = fe.b_matrix(xy, xi, eta)
print("ξ, η =", xi, eta)
print("N =", N, " 合計", N.sum())
print("J =\n", dN @ xy, "\ndet J =", detJ)
print("B =\n", B)
print("D =\n", D)

print("--- 手計算と同じ変位を入れる ---")
u_hand = np.array([0, 0, 0.01, 0, 0.01, -0.003, 0, -0.003])
print("ε = B u =", B @ u_hand)
print("σ = D ε =", D @ B @ u_hand)

print("--- 力を与えて解く ---")
K = fe.assemble(xy, elems, D, t)
f = np.zeros(8); f[2] = f[4] = 1025.0
u, r = fe.solve(K, f, {0: 0, 1: 0, 6: 0, 3: 0})
print("u =", u)
_, eps, sig = fe.strain_stress(xy, elems, u, D)
print("積分点ごとの応力 =\n", sig[0])
print("反力 =", r)
fint = fe.internal_force(xy, elems, sig, t)
print("内力 f_int =", fint)

print("--- プログラムの点検 ---")
k = fe.element_stiffness(xy, D, t)
print("対称か:", np.allclose(k, k.T))
print("固有値 (小さい順) / 最大:", np.linalg.eigvalsh(k) / np.linalg.eigvalsh(k)[-1])
k1 = fe.element_stiffness(xy, D, t, n=1)
print("1点積分の固有値 / 最大  :", np.linalg.eigvalsh(k1) / np.linalg.eigvalsh(k1)[-1])
# パッチテスト：ゆがんだ要素の集まりに一様なひずみの変位を与える
nodes = np.array([[0, 0], [10, 0], [10, 10], [0, 10], [2, 2], [8, 3], [8, 7], [4, 7]], float)
els = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]])
exact = lambda p: np.array([1e-3 * p[0] + 5e-4 * p[1], 2e-4 * p[0] - 3e-4 * p[1]])
fixed = {2 * i + c: exact(nodes[i])[c] for i in range(4) for c in range(2)}
u, _ = fe.solve(fe.assemble(nodes, els, D, t), np.zeros(16), fixed)
_, eps, _ = fe.strain_stress(nodes, els, u, D)
print("パッチテスト：ひずみの最大のずれ =", np.abs(eps - [1e-3, -3e-4, 7e-4]).max())
