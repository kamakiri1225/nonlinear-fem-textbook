"""第4章：打撃試験とモードの比較。試験のデータは計算で作った模擬データ（実際に測ったものではない）"""
from vib import *
from scipy.optimize import least_squares
A, B, t = .3, .2, .01; E0, rho = STEEL["E"], STEEL["rho"]; rng = np.random.default_rng(7)
X, el = grid(np.linspace(0, A, 25), np.linspace(0, B, 17), np.linspace(0, t, 3)); W = rho * A * B * t; NM = 8
def plate(E=E0, mb=0., n=NM):
    """自由な板のモード（剛体の 6 個は除く）。mb は角の近くに付いた金具の質量"""
    e = fem.Elastic(X, el, [(E, STEEL["nu"], 0.)], ic=True); M = np.repeat(fem.capacity(X, el, rho), 3); c = near(.2625, .1625); M[3 * c:3 * c + 3] += mb
    l, v = spl.eigsh(e.K.tocsc(), n + 6, sp.diags(M).tocsc(), sigma=-1e6); o = np.argsort(l)[6:]; ph = v[:, o].T; ph /= np.sqrt(ph**2 @ M)[:, None]; return np.sqrt(l[o]) / 2 / np.pi, ph.reshape(n, -1, 3)
near = lambda x, y: at(X, x, y, t)
gx, gy = np.linspace(0, A, 5), np.linspace(0, B, 4); P = np.array([near(x, y) for y in gy for x in gx]); ref = 0       # たたく点 5×4、加速度計は角
f, ph = plate(); print("板 kg", W, "計算の固有振動数", f.round(1))
for nm, k in (("033_free_plate_14", 14), ("036_free_plate_24", 24)):                              # 求める個数を変える（はじめの 6 個は剛体の動き）
    ff, pf = fistr_eigen(nm, X, el, STEEL, k, ()); print("FrontISTR", nm, ff[6:14].round(1), "\n 差 %", ((ff[6:14] / f - 1) * 100).round(3), "MAC", np.diag(mac(ph.reshape(NM, -1), pf[6:14].reshape(NM, -1))).round(3))
print("加速度計の位置（角）と真ん中での各モードの動き", (ph[:, P[0], 2] / abs(ph).max((1, 2))).round(2), [(int(k), round(float(ph[k, near(A / 2, 0), 2] / abs(ph[k]).max()), 2)) for k in range(NM)])
# ---- 模擬の試験：本物の板は E が 4 % 低く、金具 0.15 kg が付き、減衰は 0.2〜0.5 % ----
Et, mb = .96 * E0, .15; ft, pt = plate(Et, mb, 14); zt = rng.uniform(.002, .005, 14); fs, N = 12800, 12800; fr = np.fft.rfftfreq(N, 1 / fs); T = np.arange(N) / fs; dur = 1.8e-4
def hit(i, amp):
    t0 = .01; F = np.where((T > t0) & (T < t0 + dur), amp * np.sin(np.pi * (T - t0) / dur), 0); Fw = np.fft.rfft(F)
    H = -(2 * np.pi * fr)**2 * frf(fr, ft, zt, pt[:, P[ref], 2], pt[:, P[i], 2]); a = np.fft.irfft(H * Fw, N)
    return F + rng.normal(0, .15, N), a + rng.normal(0, .6, N)
H1, Co = [], []; keep = None
for i in range(len(P)):
    Sff = Saa = 0.; Sfa = 0j
    for r in range(5):
        F, a = hit(i, rng.uniform(80, 160)); Fw, Aw = np.fft.rfft(F), np.fft.rfft(a); Sff = Sff + abs(Fw)**2; Saa = Saa + abs(Aw)**2; Sfa = Sfa + Fw.conj() * Aw
        if keep is None: keep = F, a, abs(Fw)
    H1.append(Sfa / Sff); Co.append(abs(Sfa)**2 / Sff / Saa)
H1, Co = np.array(H1), np.array(Co); S = np.sqrt((abs(H1)**2).mean(0)); band = (fr > 300) & (fr < 3200)
pk = [i for i in np.where(band)[0] if S[i] == S[max(i - 25, 0):i + 26].max() and S[i] > 6 * np.median(S[max(i - 150, 0):i + 150])]; print("山", fr[pk], "1506 Hz のまわりの高さと中央値", S[1490:1525].max(), np.median(S[1360:1660]))
def fit(i0):
    """山のまわりで H (p - ω² + iωq) = c0 + c1 ω² を最小二乗で解く。全部の点で p, q は共通"""
    j = np.arange(i0 - 12, i0 + 13); w = 2 * np.pi * fr[j]; n = len(P); R = -H1[:, j] / w**2; Q = np.zeros((n * len(j), 2 + 2 * n), complex); y = np.zeros(n * len(j), complex); s = w.mean()
    for a in range(n):
        r = slice(a * len(j), (a + 1) * len(j)); Q[r, 0] = R[a]; Q[r, 1] = 1j * w / s * R[a]; Q[r, 2 + a] = -1; Q[r, 2 + n + a] = -(w / s)**2 + 1; y[r] = w**2 * R[a]
    
    # p, q は実数、c は複素数なので、実部と虚部に分けて解く
    Ar = np.hstack([np.vstack([Q[:, :2].real, Q[:, :2].imag]), np.vstack([Q[:, 2:].real, Q[:, 2:].imag]), np.vstack([-Q[:, 2:].imag, Q[:, 2:].real])]); sc = abs(Ar).max(0); x = np.linalg.lstsq(Ar / sc, np.r_[y.real, y.imag], rcond=None)[0] / sc
    wr = np.sqrt(x[0]); c = x[2:2 + 2 * n] + 1j * x[2 + 2 * n:]; res = c[:n] + c[n:] * ((wr / s)**2 - 1); return wr / 2 / np.pi, x[1] / s / 2 / wr, res
fit_ = [fit(i) for i in pk]; fm = np.array([a[0] for a in fit_]); zm = np.array([a[1] for a in fit_]); sm = np.array([a[2] for a in fit_]); print("測った固有振動数", fm.round(1), "\n減衰比 %", (zm * 100).round(3)); print("作るときに使った値", ft[:8].round(1), (zt[:8] * 100).round(3))
half = []
for i0 in pk:                                                  # 半値幅でも読む
    h = abs(H1[ref]); w = h[i0] / np.sqrt(2); a = i0 - np.argmax(h[i0::-1] < w); b = i0 + np.argmax(h[i0:] < w); fa = np.interp(w, [h[a], h[a + 1]], [fr[a], fr[a + 1]]); fb = np.interp(w, [h[b], h[b - 1]], [fr[b], fr[b - 1]]); half.append((fb - fa) / 2 / fr[i0])
print("半値幅の減衰比 %", (np.array(half) * 100).round(3)); print("コヒーレンス 山で", Co[:, pk].min(1).min().round(4))
sm = np.array([(s * np.exp(-1j * np.angle(s[abs(s).argmax()]))).real for s in sm]); n = len(pk)
pc = ph[:, P, 2]; Mc = mac(sm, pc); print("MAC 20 点\n", Mc.round(2)); four = [0, 4, 15, 19]; print("MAC 角の 4 点\n", mac(sm[:, four], pc[:, four]).round(2)); print("計算どうし 20 点\n", mac(pc, pc).round(2))
pair = Mc.argmax(1); print("対応", pair + 1, "差 %（計算 − 試験）", ((f[pair] / fm - 1) * 100).round(2))
# ---- 合わせ込み：E と金具の質量 ----
g = lambda x: plate(x[0] * E0, x[1])[0][pair] / fm - 1
only = least_squares(lambda x: plate(x[0] * E0, 0.)[0][pair] / fm - 1, [1.], diff_step=1e-3); print("E だけ", only.x, (only.fun * 100).round(2)); s = least_squares(g, [1., .05], diff_step=1e-3, bounds=([.5, 0], [1.5, 1])); print("E と金具", s.x, (s.fun * 100).round(3)); fu, pu = plate(s.x[0] * E0, s.x[1]); print("直したあとの MAC", np.diag(mac(sm, pu[pair][:, P, 2])).round(4))
pf = pf[6:14] / abs(pf[6:14]).max((1, 2))[:, None, None]; write_vtu(ROOT / "results/ch04/plate.vtu", X, el, {f"m{i + 1}": pf[i] for i in range(NM)} | {f"z{i + 1}": pf[i][:, 2] for i in range(NM)})
save("ch04", T=T, F=keep[0], a=keep[1], Fw=keep[2], fr=fr, H=H1, Co=Co, fm=fm, zm=zm, f=f, fu=fu, fo=(only.fun + 1) * fm, pair=pair, mac=Mc, mac4=mac(sm[:, four], pc[:, four]), sm=sm, xy=X[P][:, :2], pc=pc)
