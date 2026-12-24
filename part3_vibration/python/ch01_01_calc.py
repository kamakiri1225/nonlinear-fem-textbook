"""第1章：おもり 1 つの振動。手計算、自由振動、減衰、床の揺れの伝わり方、立体の板ばねと FrontISTR"""
from vib import *
E, rho = STEEL["E"], STEEL["rho"]; L, b, t, B = .2, .04, .005, .06; H = 2 / (rho * B * B)            # 板ばね 200×40×5 mm、おもり 2 kg（60×60×H）
I = b * t**3 / 12; m = 2.; hz = lambda k, m: np.sqrt(k / m) / 2 / np.pi
k0 = 3 * E * I / L**3; a = B / 2; k1 = E * I / (L**3 / 3 + L**2 * a + L * a**2); mb = rho * b * t * L
print("k [N/m]", k0, "f", hz(k0, m), "Hz 周期", 1 / hz(k0, m), "s"); print("重心で押すばね", k1, "f", hz(k1, m), "板の質量", mb, "入れると", hz(k1, m + 33 / 140 * mb), "重さのたわみ mm", m * 9.81 / k1 * 1e3, "から", np.sqrt(k1 / m) / 2 / np.pi, "15.76/√δ", 15.76 / np.sqrt(m * 9.81 / k1 * 1e3))
# ---- 1.3 時間で解く ----
w = 2 * np.pi * hz(k1, m); u0 = .005; T = 2 * np.pi / w
def euler(dt, n):
    u, v, o = u0, 0., [u0]
    for _ in range(n): u, v = u + dt * v, v - dt * w * w * u; o.append(u)
    return np.array(o)
def newmark(dt, n, z=0., acc=lambda t: 0., u=u0):
    v, q, o = 0., acc(0.) - w * w * u, [u]
    for i in range(1, n + 1):
        up, vp = u + dt * v + dt**2 / 4 * q, v + dt / 2 * q; q = (acc(i * dt) - 2 * z * w * vp - w * w * up) / (1 + z * w * dt + (w * dt)**2 / 4); u, v = up + dt**2 / 4 * q, vp + dt / 2 * q; o.append(u)
    return np.array(o)
dt = T / 40; n = 200; eu, nm = euler(dt, n), newmark(dt, n); tt = np.arange(n + 1) * dt; ex = u0 * np.cos(w * tt); print("5 周期後の振幅 mm：オイラー", abs(eu[-40:]).max() * 1e3, "ニューマーク", abs(nm[-41:]).max() * 1e3, "周期の誤差 %", (w * dt)**2 / 12 * 100, "実測の最大の差 mm", abs(nm - ex).max() * 1e3)
# ---- 1.4 減衰：波形から減衰比を読む ----
z = .02; n2 = 800; d = newmark(T / 200, 200 * 25, z); td = np.arange(len(d)) * T / 200; pk = np.r_[0, [i for i in range(1, len(d) - 1) if d[i] > d[i - 1] and d[i] >= d[i + 1]]]
for N in (1, 5, 10): print(f"{N} 回あとの山 {d[pk[N]] * 1e3:.3f} mm  減衰比 {np.log(d[pk[0]] / d[pk[N]]) / (2 * np.pi * N):.5f}")
print("半分になる回数", np.log(2) / (2 * np.pi * z), "1/10", np.log(10) / (2 * np.pi * z))
# ---- 1.5 床の揺れの伝わり方 ----
r = np.linspace(0, 5, 2001); tr = lambda r, z: np.sqrt((1 + (2 * z * r)**2) / ((1 - r * r)**2 + (2 * z * r)**2)); Z = (.02, .1, .3); print("伝わる割合 r=√2", [tr(np.sqrt(2), z) for z in Z], "r=3", [round(tr(3., z), 3) for z in Z], "r=1", [round(tr(1., z), 2) for z in Z])
fp = 25.; mp = 20.  # 1500 回転/分のポンプ 20 kg
for c in (.2, .1): r_ = np.sqrt(1 + 1 / c); print(f"伝わる割合 {c}（減衰なし） r = {r_:.3f} 固有振動数 {fp / r_:.2f} Hz ばね 4 個の 1 個 {(2 * np.pi * fp / r_)**2 * mp / 4 / 1e3:.2f} kN/m 沈み {9.81 / (2 * np.pi * fp / r_)**2 * 1e3:.2f} mm ζ=0.1 なら {tr(r_, .1):.3f}")
# ---- 1.6 立体：板ばね＋おもり ----
def model(q):
    xs = np.r_[np.linspace(0, L, 20 * q + 1), L + np.linspace(0, B, 3 * q + 1)[1:]]; ys = np.linspace(-B / 2, B / 2, 6 * q + 1); zs = np.r_[np.linspace(-H / 2, -t / 2, 3 * q + 1), np.linspace(-t / 2, t / 2, q + 1)[1:], np.linspace(t / 2, H / 2, 3 * q + 1)[1:]]
    return grid(xs, ys, zs, keep=lambda p: (p[:, 0] > L) | ((abs(p[:, 1]) < b / 2) & (abs(p[:, 2]) < t / 2)))
for q in (1, 2):
    X, el = model(q); fix = np.where(X[:, 0] < 1e-9)[0]; f, ph, M, K = modes(X, el, STEEL, 4, fix); print("分割", q, "節点", len(X), "質量", M.sum() / 3, "固有振動数", f)
    if q == 1: keep = X, el, fix, f, ph
X, el, fix, f, ph = keep; ff, pf = fistr_eigen("031_leaf_spring", X, el, STEEL, 4, fix); print("FrontISTR", ff, "比", ff / f, "MAC", np.diag(mac(ph.reshape(4, -1), pf.reshape(4, -1))))
pf = pf / abs(pf).max((1, 2))[:, None, None]; write_vtu(ROOT / "results/ch01/leaf.vtu", X, el, {f"m{i + 1}": pf[i] for i in range(4)} | {f"a{i + 1}": np.linalg.norm(pf[i], axis=1) for i in range(4)})
save("ch01", tt=tt, eu=eu, nm=nm, ex=ex, td=td, d=d, pk=pk[:26], r=r, tr=np.array([tr(r, z) for z in Z]), T=T)
