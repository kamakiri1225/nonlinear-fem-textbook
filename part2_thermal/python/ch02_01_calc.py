"""第2章：放熱板（ヒートシンク）の温度。二次元、要素の大きさ、立体での広がり、FrontISTR との比較"""
from common import *
np.set_printoptions(precision=3, suppress=True)
# ---- 2.3 1 要素の行列（一辺 1 の正方形、k = 1）----
print("Kc\n", fem.conduction(np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]), np.array([[0, 1, 2, 3]]), 6.0).toarray(), "/ 6")

# ---- 2.4 二次元：台 60×5 mm、フィン 6 枚（厚さ 2 mm、高さ 25 mm）。左右対称なので右半分だけ ----
W, tb, hf, h, Ta, k, P, dep = .06, .005, .025, 30., 20., 200., 30., .06
fins = [(.0048 + .0112 * i, .0068 + .0112 * i) for i in range(3)]                # 右半分のフィンの x の範囲
bx = np.array([0, *[v for f in fins for v in f], .03]); q = P / (.02 * dep)      # 発熱は幅 20 mm
def lines(b, d):
    """区切り b を必ず通る、間隔 d 以下の座標の列"""
    b = np.unique(np.round(b, 9)); return np.unique(np.concatenate([np.linspace(u, v, int(np.ceil((v - u) / d - 1e-9)) + 1) for u, v in zip(b, b[1:])]))
inside = lambda p: (p[:, 1] < tb) | np.any([(p[:, 0] > a) & (p[:, 0] < b) for a, b in fins], axis=0)
def model(d):
    X, el = grid(lines(np.r_[bx, .01], d), lines([0, tb, tb + hf], d), keep=inside); of = outer_faces(el)
    src = pick(X, of, lambda p: (p[:, 1] < 1e-9) & (p[:, 0] < .01)); air = pick(X, of, lambda p: (p[:, 1] > 1e-9) & (p[:, 0] > 1e-9))
    H, f = fem.film(X, air[2], h, Ta); Kc = fem.conduction(X, el, k); fq = fem.flux(X, src[2], q)
    T = fem.solve(Kc + H, f + fq); return X, el, src, air, T, (H @ T - f).sum(), fq.sum()
conv = []
for d in (.008, .004, .002, .001, .0005):
    X, el, src, air, T, out, inn = model(d); conv.append((d * 1e3, len(X), T.max())); print(f"要素 {d * 1e3} mm 節点 {len(X)} 最高 {T.max():.3f} ℃ 入る {inn * dep * 2:.3f} W 出る {out * dep * 2:.3f} W")
X, el, src, air, T, *_ = model(.001)
A = .5 * (sum(np.linalg.norm(X[f[1]] - X[f[0]]) for f in air[2])) * 4 * dep
print("放熱面積（全体）", A, "m²  全部の面が同じ温度なら", Ta + P / h / A, "℃")
nm = "002_heatsink_2d"; (FR / nm).mkdir(parents=True, exist_ok=True)
write_mesh(FR / nm / "model.msh", X, el, [heat_mat("ALUMI", ALUMI)], kind="plane_strain", sgrp=dict(CHIP=src, AIR=air))
heat_case(nm, "model.msh", f"!SFLUX\nCHIP, {q}\n!SFILM\nAIR, {h}, {Ta}"); Tf = temp(nm, 1)
print("FrontISTR 二次元", Tf.max(), "Python との差", abs(Tf - T).max())

# ---- 2.6 立体：発熱が 20×20 mm の四角だけになると（1/4 モデル、熱の量は同じ 30 W）----
z = lines([0, .01, dep / 2], .002)
X3, e3 = grid(lines(np.r_[bx, .01], .001), lines([0, tb, tb + hf], .00125), z, keep=inside); of = outer_faces(e3)
src = pick(X3, of, lambda p: (p[:, 1] < 1e-9) & (p[:, 0] < .01) & (p[:, 2] < .01)); air = pick(X3, of, lambda p: (p[:, 1] > 1e-9) & (p[:, 0] > 1e-9) & (p[:, 2] > 1e-9))
q3 = P / .02**2; res = {}
for tag, kk in (("003_heatsink_3d", 200.), ("004_heatsink_3d_steel", 50.)):
    m = dict(ALUMI, k=kk); (FR / tag).mkdir(parents=True, exist_ok=True)
    write_mesh(FR / tag / "model.msh", X3, e3, [heat_mat("MAT", m)], sgrp=dict(CHIP=src, AIR=air))
    heat_case(tag, "model.msh", f"!SFLUX\nCHIP, {q3}\n!SFILM\nAIR, {h}, {Ta}"); t = temp(tag, 1)
    H, f = fem.film(X3, air[2], h, Ta); p = fem.solve(fem.conduction(X3, e3, kk) + H, f + fem.flux(X3, src[2], q3))
    print(tag, len(X3), "節点 最高", t.max(), "最低", t.min(), "差", abs(t - p).max(), "熱抵抗", (t.max() - Ta) / P, "K/W"); res[tag[:3]] = t
    write_vtu(ROOT / f"results/ch02/{tag[:3]}.vtu", X3, e3, dict(T=t))
write_vtu(ROOT / "results/ch02/2d.vtu", X, el, dict(T=Tf))
b = np.where(X[:, 1] < 1e-9)[0]; b = b[np.argsort(X[b, 0])]
save("ch02", conv=conv, xb=X[b, 0], Tb=T[b], X=X, el=el, T=T)
