"""第2章：固有振動数とモード。3 階の模型、直交、動吸振器、棒のおもりの数、立体と FrontISTR"""
from vib import *
import scipy.linalg as la
E, rho = STEEL["E"], STEEL["rho"]; W, D, Hf, h, tc, bc = .3, .2, .02, .2, .004, .04            # 床 300×200×20 mm、柱 4×40 mm、高さ 200 mm
mf = rho * W * D * Hf; kc = 12 * E * bc * tc**3 / 12 / h**3; k = 4 * kc; mc = 4 * rho * tc * bc * h; print("床 kg", mf, "柱 1 本 N/m", kc, "1 階分", k, "柱の質量 1 階分", mc, "√(k/m)/2π", np.sqrt(k / mf) / 2 / np.pi)
def chain(ms, ks):
    K = np.diag(ks + np.r_[ks[1:], 0]) - np.diag(ks[1:], 1) - np.diag(ks[1:], -1); return np.diag(ms), K
def eig(M, K): l, v = la.eigh(K, M); return np.sqrt(l) / 2 / np.pi, v.T
M2, K2 = chain(np.full(2, mf), np.full(2, k)); print("2 階", eig(M2, K2)[0], "手計算の倍率", np.sqrt((3 - 5**.5) / 2), np.sqrt((3 + 5**.5) / 2))
M3, K3 = chain(np.full(3, mf), np.full(3, k)); f3, v3 = eig(M3, K3); print("3 階", f3, "\n形（いちばん上を 1）\n", v3 / v3[:, 2:], "\n直交 φMφ\n", (v3 @ M3 @ v3.T).round(12), "\n", (v3 @ v3.T / np.sqrt(np.outer((v3**2).sum(1), (v3**2).sum(1)))).round(3))
mt = np.full(3, mf + mc) - np.array([0, 0, mc / 2]); fm, vm = eig(*chain(mt, np.full(3, k))); print("柱の質量も入れる", mt, fm)
# ---- 2.4 足し算：上の床を 5 mm 引いて離す ----
u0 = np.array([0, 0, .005]); u0 = la.solve(K3, np.array([0, 0, 1.])); u0 *= .005 / u0[2]; q0 = v3 @ M3 @ u0; print("引いた形 mm", u0 * 1e3, "上の床での各モードの分 mm", q0 * v3[:, 2] * 1e3); tt = np.linspace(0, .5, 1001); parts = np.array([q0[i] * v3[i, 2] * np.cos(2 * np.pi * f3[i] * tt) for i in range(3)])
# ---- 2.5 動吸振器：上の床に小さいおもり ----
z = .005; phi = v3[0]; Mm = 1 / phi[2]**2; mu = .05; ma = mu * Mm; fa = f3[0] / (1 + mu); za = np.sqrt(3 * mu / 8 / (1 + mu)); print("1 次のモード質量（上の床で見た）", Mm, "吸振器 kg", ma, "振動数", fa, "ばね N/m", ma * (2 * np.pi * fa)**2, "減衰比", za, "理論の山", np.sqrt(1 + 2 / mu))
C3 = la.inv(v3) @ np.diag(2 * z * 2 * np.pi * f3) @ la.inv(v3).T; fq = np.linspace(5, 60, 11001)
def resp(add, zz=za, ff=fa):
    M, K, C = M3.copy(), K3.copy(), C3.copy()
    if add:
        M, K, C = (np.pad(a, (0, 1)) for a in (M, K, C)); ka, ca = ma * (2 * np.pi * ff)**2, 2 * zz * ma * 2 * np.pi * ff; M[3, 3] = ma
        for A, v in ((K, ka), (C, ca)): A[2, 2] += v; A[3, 3] += v; A[2, 3] -= v; A[3, 2] -= v
    F = np.zeros(len(M)); F[2] = 1; w = 2 * np.pi * fq; return np.linalg.solve(K - w[:, None, None]**2 * M + 1j * w[:, None, None] * C, np.broadcast_to(F[:, None], (len(w), len(F), 1)))[:, 2, 0]
R = {"なし": resp(0), "あり": resp(1), "減衰なし": resp(1, .002), "ずれ": resp(1, za, fa * 1.2)}
for n, v in R.items(): j = fq < 20; print(n, "1 次の山 µm/N", abs(v[j]).max() * 1e6, "at", fq[j][abs(v[j]).argmax()], "全体の最大", abs(v).max() * 1e6)
# ---- 2.6 棒をおもりに分ける ----
Lr = 1.; th = np.array([(2 * i - 1) * np.sqrt(E / rho) / 4 / Lr for i in (1, 2, 3)]); conv = []
for n in (1, 2, 3, 5, 10, 20, 50):
    ms = np.full(n, rho * Lr / n); ms[-1] /= 2; f = eig(*chain(ms, np.full(n, E * n / Lr)))[0]; conv.append([n] + [f[i] if i < n else np.nan for i in range(3)]); print("おもり", n, f[:3].round(1))
print("理論", th)
# ---- 2.7 立体 ----
def model(nz=8):
    xc = [0, tc, W - tc, W]; xs = np.r_[0, tc, np.linspace(tc, W - tc, 11)[1:-1], W - tc, W]; ys = np.r_[np.linspace(0, bc, 3), np.linspace(bc, D - bc, 5)[1:-1], np.linspace(D - bc, D, 3)]; zs = [0.]
    for i in range(3): z0 = zs[-1]; zs += list(z0 + np.linspace(0, h, nz + 1)[1:]); zs += [zs[-1] + Hf / 2, zs[-1] + Hf]
    zf = [(i + 1) * h + i * Hf for i in range(3)]
    return grid(xs, ys, np.array(zs), keep=lambda p: np.any([(p[:, 2] > z) & (p[:, 2] < z + Hf) for z in zf], axis=0) | (((p[:, 0] < tc) | (p[:, 0] > W - tc)) & ((p[:, 1] < bc) | (p[:, 1] > D - bc)))), zf
(X, el), zf = model(); fix = np.where(X[:, 2] < 1e-9)[0]; f, ph, M, K = modes(X, el, STEEL, 8, fix); ff, pf = fistr_eigen("032_three_floors", X, el, STEEL, 8, fix); print("節点", len(X), "質量", M.sum() / 3, "\nPython", f, "\nFrontISTR", ff, "比", abs(ff / f - 1).max())
(X2, el2), _ = model(16); print("柱を 16 分割", modes(X2, el2, STEEL, 8, np.where(X2[:, 2] < 1e-9)[0])[0])
top = [at(X, W / 2, D / 2, z + Hf) for z in zf]
for i in range(8): u = pf[i][top]; print(i + 1, round(ff[i], 2), "床の動き x", (u[:, 0]).round(3), "y", u[:, 1].round(3), "z", u[:, 2].round(3))
# ---- 固定を忘れると ----
fr, _, _, _ = modes(X, el, STEEL, 8, (), shift=-100.); print("固定なし", fr)
sh = pf / abs(pf).max((1, 2))[:, None, None]; write_vtu(ROOT / "results/ch02/floors.vtu", X, el, {f"m{i + 1}": sh[i] for i in range(8)} | {f"a{i + 1}": np.linalg.norm(sh[i], axis=1) for i in range(8)})
save("ch02", tt=tt, parts=parts, fq=fq, **{f"R{i}": v for i, v in enumerate(R.values())}, conv=np.array(conv), th=th, v3=v3 / v3[:, 2:], f3=f3)
