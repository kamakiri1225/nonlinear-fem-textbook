"""第6章：びびり振動。5 章の機械の先端で、削れる深さの限界を求め、時間で解いて確かめる"""
from vib import *
import sys
c5 = load("ch05"); fn, a = c5["f"], c5["tipx"]; Z = .03; KS = 2000e6                              # 比切削抵抗 2000 N/mm²。x（左右）の向きに削る力がかかり、x に動くとする
res = c5["st"][0] - (a**2 / (2 * np.pi * fn)**2).sum(); f = np.linspace(60, 1500, 144001); g0 = frf(f, fn, Z, a, a) + res; print("機械だけ：安定な幅 mm", -1 / 2 / KS / g0.real.min() * 1e3)
D, Lt, mt = .05, .2, 1.5; It = np.pi * D**4 / 64; kt = 3 * 2.05e11 * It / Lt**3; me = mt + .236 * 7850 * np.pi * D**2 / 4 * Lt; ft = np.sqrt(kt / me) / 2 / np.pi; print("工具 ばね N/µm", kt * 1e-6, "動く質量 kg", me, "Hz", ft, "工具だけの限界 mm", 2 * kt * Z * (1 + Z) / KS * 1e3)
fn, a = np.r_[fn, ft], np.r_[a, 1 / np.sqrt(me)]                                                    # 機械の動きに、工具の軸のたわみを足す
G = lambda f: frf(f, fn, Z, a, a) + res; g = G(f); print("静剛性 N/µm", 1e-6 / G([0.])[0].real, "動剛性", 1e-6 / abs(g).max(), "at", f[abs(g).argmax()]); print("実部の最小 µm/N", g.real.min() * 1e6, "at", f[g.real.argmin()], "どの回転数でも安定な幅 mm", -1 / 2 / KS / g.real.min() * 1e3)
def lobes(g, N):
    """N 枚刃。1 刃ごとの遅れ T で、特性方程式 1 + Ks b (1 - e^{-iωT}) G = 0 の境目。返すのは 回転数 [1/分]、幅 [mm]、振動数"""
    out = []; m = g.real < 0; w, gg = 2 * np.pi * f[m], g[m]; b = -1 / 2 / KS / gg.real * 1e3; psi = np.angle(gg); eps = (3 * np.pi + 2 * psi) % (2 * np.pi)      # 前の波とのずれ
    for k in range(60): out.append((60 * w / (N * (eps + 2 * np.pi * k)), b, w / 2 / np.pi))
    return out
nr = np.arange(600, 8001, 5.); NT = 4
def limit(g, N):
    r = np.full(len(nr), np.inf); fc = np.zeros(len(nr))
    for n, b, w in lobes(g, N):
        cut = np.r_[0, np.where(np.diff(f[g.real < 0]) > .02)[0] + 1, len(n)]
        for s, e in zip(cut[:-1], cut[1:]):
            x, y, z = n[s:e], b[s:e], w[s:e]
            for q in np.split(np.arange(len(x)), np.where(np.diff(np.sign(np.diff(x))))[0] + 1):
                if len(q) < 2: continue
                o = q[np.argsort(x[q])]; v = np.interp(nr, x[o], y[o], np.inf, np.inf); vz = np.interp(nr, x[o], z[o]); m = v < r; r[m], fc[m] = v[m], vz[m]
    return r, fc
bl, fc = limit(g, NT); g2 = frf(f, fn, 2 * Z, a, a) + res; bl2, _ = limit(g2, NT); print("減衰 2 倍の限界の最小 mm", bl2.min())
hi = (nr > 2500) & (nr < 5000); i = np.where(hi)[0][bl[hi].argmax()]; print("限界の最小 mm", bl.min(), "at", nr[bl.argmin()], " 2500〜5000 の最大", bl[i], "at", nr[i])
for n in (1000, 2000, 2590, 3000, 3300, 3900, 5000, 6000, 7700): j = np.argmin(abs(nr - n)); print(n, "回転/分 限界 mm", bl[j].round(2), "びびりの振動数 Hz", fc[j].round(1), "刃の通る振動数", n * NT / 60)
# ---- 時間で解く：モードごとに進め、1 刃前の先端の位置を引く ----
def cut(n, b, rev=60, h0=5e-5, seed=0, loss=True, dtm=2e-5):
    """n [回転/分]、幅 b [mm]。1 刃の厚さ h0 = 0.05 mm。刃が離れたら力は 0"""
    T = 60 / n / NT; m = int(np.ceil(T / dtm)); dt = T / m; N = rev * NT * m; w = 2 * np.pi * fn; q = np.zeros(len(fn)); v = np.zeros(len(fn)); y = np.zeros(N + m + 1); F = np.zeros(N + m + 1); wd = w * np.sqrt(1 - Z * Z); E = np.exp(-Z * w * dt); C, S_ = np.cos(wd * dt), np.sin(wd * dt)
    A11, A12, A21, A22 = E * (C + Z * w / wd * S_), E * S_ / wd, -E * w * w / wd * S_, E * (C - Z * w / wd * S_); k = KS * b * 1e-3
    past = lambda i: y[i - m]
    for i in range(m, N + m):                                 # y[i] から y[i+1] へ。力は 1 刻みの間は一定（厳密解で進める）
        h = h0 + past(i) - y[i]; F[i] = max(k * h, 0.) if loss else k * h; p = a * F[i] / w**2; d = q - p; q, v = A11 * d + A12 * v + p, A21 * d + A22 * v; y[i + 1] = a @ q + res * F[i]
    return np.arange(-m, N + 1) * dt, y, F, m
def grow(n, b, dtm):
    t, y, F, m = cut(n, b, 40, loss=False, dtm=dtm); d = y[m:] - y[:-m]; L = len(d); s = lambda u: np.sqrt((u**2).mean()); return s(d[int(.8 * L):]) / s(d[int(.4 * L):int(.6 * L)])
chk = []
for n in (1500, 2400, 3000, 3900, 4500, 6000, 7500):
    j = np.argmin(abs(nr - n)); lo, hi_ = .3 * bl[j], 2.5 * bl[j]
    for _ in range(10): mid = (lo + hi_) / 2; lo, hi_ = (lo, mid) if grow(n, mid, 5e-6) > 1 else (mid, hi_)
    chk.append((n, lo, bl[j])); print(n, "時間で解いた限界", round(lo, 3), "式", round(bl[j], 3), f"差 {(lo / bl[j] - 1) * 100:.1f} %", flush=True)
j = np.argmin(abs(nr - 4500)); 
for dtm in (4e-5, 2e-5, 1e-5, 5e-6):
    lo, hi_ = .5 * bl[j], 1.5 * bl[j]
    for _ in range(10): mid = (lo + hi_) / 2; lo, hi_ = (lo, mid) if grow(4500, mid, dtm) > 1 else (mid, hi_)
    print("4500 回転/分、刻み µs", dtm * 1e6, "限界", round(lo, 4), f"差 {(lo / bl[j] - 1) * 100:.1f} %", flush=True)
runs = {}
for k, (n, b) in {"A": (5000, 1.2), "B": (3800, 1.2), "C": (5000, .6)}.items():
    t, y, F, m = cut(n, b); s = t > t[-1] - .1; sp_ = abs(np.fft.rfft((y[s] - y[s].mean()) * np.hanning(s.sum()))); fr_ = np.fft.rfftfreq(s.sum(), t[1] - t[0]); runs[k] = (t, y, F); print(k, n, b, "終わりの揺れ µm（片側）", np.ptp(y[s]) / 2 * 1e6, "振動数", fr_[sp_.argmax()], "力の最大 N", F[s].max(), "平均", F[s].mean())
save("ch06", nr=nr, bl=bl, bl2=bl2, fc=fc, chk=np.array(chk), f=f[::20], g=g[::20], **{f"{k}{i}": v[::4] for k, r in runs.items() for i, v in enumerate(r)})
