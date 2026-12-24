"""第8章：機械の共振とノッチフィルター。ねじれの共振は、立体（Python と FrontISTR）でも確かめる"""
from servo import *
from vib import *
from vib import modes as solid_modes
from servo import modes
out = {}; f = np.arange(1, 1999, .05); ax = Axis(); P = ax.plant(f); w, _ = modes(); fr = w / 2 / np.pi
print("固有振動数 Hz", fr, " テーブルだけ", np.sqrt(KA / MT) / 2 / np.pi, " カップリングの 2 慣性", np.sqrt(KC * (1 / JM + 1 / JS)) / 2 / np.pi, "反共振", np.sqrt(KC / JS) / 2 / np.pi)
lam = eigh(np.array([[KC + KA * R * R, -KA * R], [-KA * R, KA]]), np.diag([JS, MT]), eigvals_only=True); print("反共振（モーターを止めたとき）", np.sqrt(lam) / 2 / np.pi)
for mt in (100, 400): print("テーブル", mt, "kg →", modes(mt=mt)[0] / 2 / np.pi)
# ---- 8.3 限界のゲイン ----
k0 = limit(lambda k: Servo(ax, k), .01, 60); print("ノッチなしの限界 kv", k0, "Hz", Servo(ax, k0 * 1.001).radius()[1], " 開ループから", margins(P, f))
i = abs(f - fr[2]).argmin(); print("共振での |P|", abs(P[i]), "共振がないとき", 1 / J / 2 / np.pi / fr[2], "位相", np.degrees(np.angle(P[i])))
# ---- 8.4 ノッチ ----
FN = fr[2]
for z, d in ((.1, .1), (.3, .1), (.5, .1), (.7, .1), (.5, .3), (.5, .03)):
    nf = notch(FN, z, d); k = limit(lambda k: Servo(ax, k, filt=[nf]), .001, 60); kk = np.arange(.7, 1.3001, .0125); m = [limit(lambda k: Servo(ax, k, filt=[notch(FN * q, z, d)]), .001, 60, 22) for q in kk]; out[f"rob{z}_{d}"] = np.array(m); out["kk"] = kk
    g = lambda F: np.degrees(np.angle(resp(nf, [F])[0])); ok = kk[np.array(m) > 2 * 2.]; print("幅", z, "深さ", d, "限界", k, Servo(ax, k * 1.001, filt=[nf]).radius()[1], "Hz  100 Hz での遅れ", g(100.), "限界 4 以上の範囲", (ok.min(), ok.max()) if len(ok) else None, flush=True)
Z, DP = .5, .1; nf = notch(FN, Z, DP); out["nb"], out["na"] = nf; print("係数", nf)
KV = 2.
for kv, fl in ((.8, []), (KV, []), (KV, [nf])): print("kv", kv, "ノッチ", len(fl), "余裕", margins(kv * P * (resp(nf, f) if fl else 1), f), "半径", Servo(ax, kv, filt=fl).radius())
out.update(f=f, P=P, N=resp(nf, f), N1=resp(notch(FN, .1, .1), f), N3=resp(notch(FN, .5, .3), f), fr=fr, k0=k0)
# ---- 8.6 効果 ----
for ti in (None, .02, .01, .005):
    for kp in (40, 75, 100, 150, 200): print("kv 2 ノッチ Ti", ti, "Kp", kp, "半径", Servo(ax, KV, kp, ti, [nf]).radius(), "行きすぎ %", (Servo(ax, KV, kp, ti, [nf]).run(.3, lambda t: (1., 0))[1].max() - 1) * 100)
F = 1000.
for n, kv, kp, fl in (("Fa", .8, 40, []), ("Fb", KV, 100, [nf])):
    s = Servo(ax, kv, kp, .02, fl); r = s.run(.3, force=lambda t: -F * (t > .02)); out[n] = r; bad = np.where(abs(r[1] * R * 1e6) > 1)[0]; print(n, "モーター側の最大 µm", abs(r[1]).max() * R * 1e6, "テーブルの最大 µm", abs(r[3]).max() * 1e6, "モーター側が ±1 µm に戻るまで ms", r[0][bad[-1]] * 1e3 - 20, "余裕", s.radius())
for n, kv, kp, fl in (("G0", .8, 40, []), ("Ga", KV, 100, []), ("Gb", KV, 100, [nf])): s = Servo(ax, kv, kp, .02, fl); out[n] = s.run(.2, noise=20.); print(n, s.radius(), "モーターの速さの最大 rad/s", abs(out[n][2]).max(), "トルク", abs(out[n][4]).max())
# ---- 8.7 テーブルの揺れは残る：指令をなめらかに ----
from servo_cmd import trap, smooth
Tm = 1 / lam_t if (lam_t := np.sqrt(lam[0]) / 2 / np.pi) else 0; print("モーターを止めたときのテーブルの振動数", lam_t, "周期 ms", Tm * 1e3)
for n, kv, kp, fl, cm in (("Ma", .8, 40, [], trap), ("Mb", KV, 100, [nf], trap), ("Mc", KV, 100, [nf], smooth(Tm))):
    s = Servo(ax, kv, kp, None, fl, 1., 1.); r = s.run(.25, cm); out[n] = r; te = .09 + (Tm if n == "Mc" else 0); e = r[3] * 1e3 - 10; q = r[0] > te; bad = np.where(abs(e) > .01)[0]; rel = r[3] - r[1] * R
    print(n, "指令が終わったあとの、ねじの伸び縮みの最大 µm（終わりの時刻の値, 反対側への振れ, その後の戻り）", rel[q][0] * 1e6, rel[q].min() * 1e6, rel[q].max() * 1e6, "許す幅ごとの時刻 ms", {w: r[0][np.where(abs(e) > w / 1e3)[0][-1]] * 1e3 for w in (5, 10, 20)}, "行きすぎ µm", e.max() * 1e3)
# ---- 校正で足した確認：位置と積分も入れた余裕、軸継手を硬くしたとき ----
def loop(kv, kp, ti, fl):
    """トルクの指令の所で切った、全部のループのひと回り"""
    z = np.exp(2j * np.pi * f * TS); pos = P * TS / 2 * (z + 1) / (z - 1); c = kv * (1 + (TS / ti * z / (z - 1) if ti else 0)); return c * (P + kp * pos) * (resp(fl, f) if fl else 1)
print("位置と積分も入れた余裕", margins(loop(KV, 100, .02, nf), f), "限界", limit(lambda k: Servo(ax, k, 100, .02, [nf]), .5, 20), " 0.8 のとき", margins(loop(.8, 40, .02, None), f), limit(lambda k: Servo(ax, k, 40, .02), .5, 20))
for q in (1, 1.5, 2, 4): a2 = Axis(kc=q * KC); print("k_c", q, "倍、限界", limit(lambda k: Servo(a2, k), .01, 60), {z: round(limit(lambda k: Servo(a2, k, filt=[notch(FN, z, DP)]), .001, 60), 2) for z in (.1, .5)})
a2 = Axis(kc=.81 * KC); print("共振が 1 割下がる：限界", limit(lambda k: Servo(a2, k), .01, 60), {z: round(limit(lambda k: Servo(a2, k, filt=[notch(FN, z, DP)]), .001, 60), 2) for z in (.1, .5)}, " 減衰比 4 %", limit(lambda k: Servo(Axis(zeta=.04), k), .01, 60))
for kv, kp, fl in ((.8, 40, []), (KV, 100, [nf]), (KV, 100, [nf, notch(113, .5, .1)])):
    s = Servo(ax, kv, kp, None, fl); G = np.array([s.step(e) for e in np.eye(s.size)]).T; w, v = np.linalg.eig(G); sg = np.log(w + 0j) / TS; k = [i for i in range(len(w)) if 80 < sg[i].imag / 2 / np.pi < 135]
    for i in k: y = ax.C @ v[:7, i]; print(kv, len(fl), "テーブルの揺れ Hz", abs(sg[i]) / 2 / np.pi, "減衰比", -sg[i].real / abs(sg[i]), "モーター側÷テーブル", abs(y[0] * R / y[2]))
# ---- 8.2 立体で確かめる：回転子 φ80×48、カップリング（細い軸）、ねじ φ32×800 ----
def shaft(n, segs):
    """segs = [(長さ, 半径, 分割)]。四角の格子を円に写し、細い所は内側の輪だけを使う"""
    a = np.linspace(-1, 1, n + 1); X2, e2 = grid(a, a); m = abs(X2).max(1); rr = np.sqrt((X2**2).sum(1)); u = X2 / np.maximum(rr, 1e-12)[:, None]       # m は輪の番号（0〜1）、u は向き
    rad = sorted({s[1] for s in segs}); radii = np.interp(np.linspace(0, 1, n // 2 + 1), np.linspace(0, 1, len(rad) + 1), [0] + rad); ring = np.rint(m * (n // 2)).astype(int); xy = u * radii[ring][:, None]
    z, own = [0.], []
    for L, r, q in segs: z += list(z[-1] + L * np.arange(1, q + 1) / q); own += [r] * q
    nl = len(X2); E = np.vstack([[i * nl + np.r_[c, c + nl] for c in e2 if radii[ring[c].max()] <= r * (1 + 1e-9)] for i, r in enumerate(own)])
    X = np.column_stack([np.tile(xy, (len(z), 1)), np.repeat(z, nl)]); us, inv = np.unique(E, return_inverse=True); return X[us], inv.reshape(E.shape)
G = STEEL["E"] / 2.6; ks = G * np.pi * .032**4 / 32 / .8; kn = 1 / (1 / KC - 1 / ks / 3); print("ねじ全体のねじりばね", ks, "カップリングのばね", kn); dn = (kn * .04 * 32 / np.pi / G)**.25; print("カップリングの代わりの軸の直径 mm", dn * 1e3); jr = np.pi * 7850 * .08**4 / 32 * .048; js = np.pi * 7850 * .032**4 / 32 * .8; print("J 回転子", jr, "ねじ", js, "手計算 Hz", np.sqrt(KC * (1 / jr + 1 / js)) / 2 / np.pi)
for tag, n, q in (("粗い", 12, 1), ("細かい", 18, 2), ("もっと細かい", 24, 3)):
    X, el = shaft(n, [(.048, .04, 5 * q), (.04, dn / 2, 6 * q), (.8, .016, 40 * q)])
    fq, ph, M, _ = solid_modes(X, el, STEEL, 26, shift=-1e4)
    tw = ((X[:, 0] * ph[:, :, 1] - X[:, 1] * ph[:, :, 0])**2 / np.maximum((X[:, :2]**2).sum(1), 1e-12) * M.reshape(-1, 3)[:, 0]).sum(1); print(tag, "節点", len(X), "ねじれの割合", [(round(a, 1), round(b, 2)) for a, b in zip(fq, tw) if b > .5 and a > 50], flush=True)
    if tag == "粗い": keepX = X, el, fq, ph, tw
X, el, fq, ph, tw = keepX; j = [k for k in range(26) if tw[k] > .5 and fq[k] > 50][0]; ff, pf = fistr_eigen("071_shaft_eigen", X, el, STEEL, 26); jf = np.array([mac(pf[k].reshape(1, -1), ph[j].reshape(1, -1))[0, 0] for k in range(26)]).argmax(); print("Python", fq[j], "FrontISTR", ff[jf], "MAC", mac(pf[jf].reshape(1, -1), ph[j].reshape(1, -1)))
p = pf[jf]; rr = np.sqrt((X[:, :2]**2).sum(1)); ang = (X[:, 0] * p[:, 1] - X[:, 1] * p[:, 0]) / np.maximum(rr, 1e-9)**2; ang[rr < 1e-6] = np.interp(X[rr < 1e-6, 2], *(lambda o: (X[rr > 1e-6, 2][o], ang[rr > 1e-6][o]))(np.argsort(X[rr > 1e-6, 2]))); ang /= ang[abs(ang).argmax()]
write_vtu(ROOT / "results/ch08/shaft.vtu", X, el, dict(angle=ang, **{f"m{i}": np.column_stack([X[:, 0] * (np.cos(t) - 1) - X[:, 1] * np.sin(t), X[:, 0] * np.sin(t) + X[:, 1] * (np.cos(t) - 1), 0 * t]) for i in range(9) for t in [.8 * np.cos(np.pi * i / 8) * ang]}, **{f"a{i}": ang * np.cos(np.pi * i / 8) for i in range(9)})); out.update(sx=X, sang=ang, f3=fq[j], ff3=ff[jf]); save("ch08", **out)
