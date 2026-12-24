"""第1章：壁の熱抵抗、1 次元の有限要素法、あたためた棒（フィン）、FrontISTR との比較"""
from common import *

# ---- 1.3 壁：コンクリート 150 mm ＋ 断熱材 50 mm ----
def wall(L, k, hi=9., ho=23., Ti=20., To=0., n=4):
    """1 次元の有限要素法。L, k は層ごとの厚さと熱伝導率。返すのは位置、温度、熱流束"""
    x = np.concatenate([[0]] + [np.linspace(0, l, n + 1)[1:] + sum(L[:i]) for i, l in enumerate(L)]); ke = np.repeat(k, n)
    K = np.zeros((len(x),) * 2); f = np.zeros(len(x))
    for e, kk in enumerate(ke):
        K[e:e + 2, e:e + 2] += kk / (x[e + 1] - x[e]) * np.array([[1, -1], [-1, 1]])
    K[0, 0] += hi; f[0] += hi * Ti; K[-1, -1] += ho; f[-1] += ho * To          # 空気との熱伝達
    T = np.linalg.solve(K, f); return x, T, hi * (Ti - T[0])
x0, T0, q0 = wall([.15], [1.6]); x1, T1, q1 = wall([.15, .05], [1.6, .04]); x2, T2, q2 = wall([.05, .15], [.04, 1.6])
R = lambda L, k: 1 / 9 + 1 / 23 + sum(a / b for a, b in zip(L, k))
print(f"壁だけ {q0:.2f} W/m²（手計算 {20 / R([.15], [1.6]):.2f}）、断熱材つき {q1:.2f}（{20 / R([.15, .05], [1.6, .04]):.2f}）、内側の表面 {T0[0]:.2f}, {T1[0]:.2f} ℃")
print("外断熱の層の境 ", T1[4], " 内断熱の層の境", T2[4])

# ---- 1.6 棒：根元 100 ℃、まわりは 20 ℃ の空気 ----
L, a, h, Tb, Ta = .3, .01, 10., 100., 20.                                       # 長さ、断面の一辺、熱伝達率
def fin(x, k):
    m = np.sqrt(4 * h / (k * a)); return Ta + (Tb - Ta) * np.cosh(m * (L - x)) / np.cosh(m * L), m
def fin_fem(k, n):
    x = np.linspace(0, L, n + 1); l = L / n; A, P = a * a, 4 * a; K = np.zeros((n + 1,) * 2); f = np.zeros(n + 1)
    for e in range(n):
        K[e:e + 2, e:e + 2] += k * A / l * np.array([[1, -1], [-1, 1]]) + h * P * l / 6 * np.array([[2, 1], [1, 2]])
        f[e:e + 2] += h * P * l * Ta / 2
    T = np.full(n + 1, Tb); T[1:] = np.linalg.solve(K[1:, 1:], f[1:] - K[1:, 0] * Tb); return x, T
out = {}
for nm, m in (("steel", STEEL), ("alumi", ALUMI)):
    x, T = fin_fem(m["k"], 30); th, mm = fin(x, m["k"]); out[nm] = T; out[nm + "_th"] = th
    print(nm, "先端", T[-1], "理論", th[-1], "m =", mm, "根元から入る熱", np.sqrt(4 * a * h * m["k"] * a * a) * 80 * np.tanh(mm * L), "W")
print("分割と先端", [(n, round(fin_fem(50., n)[1][-1], 3)) for n in (2, 3, 6, 30)])

# ---- 1.7 立体で確かめる（FrontISTR と Python）----
X, el = grid(np.linspace(0, L, 61), np.linspace(0, a, 5), np.linspace(0, a, 5)); of = outer_faces(el)
side = pick(X, of, lambda p: (p[:, 0] > 1e-9) & (p[:, 0] < L - 1e-9)); hot = np.where(X[:, 0] < 1e-9)[0]
H, f = fem.film(X, side[2], h, Ta); Kc = fem.conduction(X, el, 50.); T3 = fem.solve(Kc + H, f, {i: Tb for i in hot})
nm = "001_fin_steel"; (FR / nm).mkdir(parents=True, exist_ok=True)
write_mesh(FR / nm / "model.msh", X, el, [heat_mat("STEEL", STEEL)], ngrp=dict(HOT=hot), sgrp=dict(AIR=side))
heat_case(nm, "model.msh", f"!FIXTEMP\nHOT, {Tb}\n!SFILM\nAIR, {h}, {Ta}"); Tf = temp(nm, 1)
e = np.where(np.isclose(X[:, 0], L))[0]
print("立体の先端 Python", T3[e].mean(), "FrontISTR", Tf[e].mean(), "全節点の差", abs(T3 - Tf).max(), "断面の中の温度差", max(np.ptp(T3[np.isclose(X[:, 0], v)]) for v in np.unique(X[:, 0])))
Q = (Kc + H) @ T3 - f; print("熱の収支：根元から入る", Q[hot].sum(), "W 空気へ逃げる", (H @ T3 - f).sum(), "W")
ln = np.where((abs(X[:, 1] - a / 2) < 1e-9) & (abs(X[:, 2] - a / 2) < 1e-9))[0]
write_vtu(ROOT / "results/ch01/fin.vtu", X, el, dict(T=Tf))
save("ch01", x0=x0, T0=T0, x1=x1, T1=T1, x2=x2, T2=T2, xf=x, xl=X[ln, 0], Tl=Tf[ln], **out)
