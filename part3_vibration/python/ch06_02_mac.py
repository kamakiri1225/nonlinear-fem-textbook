"""第6章 6.7：びびっている最中の揺れの形を、MAC で各モードと比べる。先に ch05_01_calc.py と ch06_01_calc.py を流す"""
from vib import *
from machine import TIP, machine
from figstyle import BL, OR, GR, GY, plt, save as savefig
KS, NT, D, LT, MT = 2000e6, 4, .05, .2, 1.5                     # 6.4 節と同じ：比切削抵抗、刃の数、工具の太さ・長さ、刃物の重さ
X, el, _, _, bot = machine(); fm, ph, _, K = modes(X, el, IRON, 20, bot); tip = at(X, *TIP)
assert abs(fm - load("ch05")["f"]).max() < 1e-3
P = [(.5, .8, z) for z in (.3, .6, .9, 1.2, 1.5)] + [(.5, .15, 1.1), TIP]; ids = [at(X, *p) for p in P]   # 測る点：コラムの背面 5、主軸頭 1、主軸の先 1
assert all(np.allclose(X[i], p) for i, p in zip(ids, P))
name = [f"コラム {int(p[2] * 1000)}" for p in P[:5]] + ["主軸頭", "主軸の先", "工具の中ほど", "刃先"]
# 各モードの形（測る点 9 × 左右・前後）。工具の軸は主軸の先と一緒に動き、工具のモードでは軸だけがたわむ
kt = 3 * 2.05e11 * np.pi * D**4 / 64 / LT**3; me = MT + .236 * 7850 * np.pi * D**2 / 4 * LT; ft = np.sqrt(kt / me) / 2 / np.pi
S = ph[:, ids, :2]; S = np.concatenate([S, S[:, -1:], S[:, -1:]], 1); tool = np.zeros((1, 9, 2)); tool[0, 7:, 0] = np.array([.3125, 1]) / np.sqrt(me)
S = np.concatenate([S, tool]).reshape(21, 18); fn = np.r_[fm, ft]; a = S[:, 16]                      # a：刃先の左右
fr = np.setdiff1d(np.arange(X.size), [3 * n + i for n in bot for i in range(3)]); e = np.zeros(X.size); e[3 * tip] = 1; st = np.zeros(X.size)
st[fr] = spl.spsolve(K[fr][:, fr].tocsc(), e[fr]); st = st.reshape(-1, 3)[ids, :2]; st = np.concatenate([st, st[-1:], st[-1:]]); st[7:, 0] += np.array([.3125, 1]) / kt
rs = st.ravel() - (S * (a / (2 * np.pi * fn)**2)[:, None]).sum(0)                                    # 使わなかった高いモードの分


def chatter(n, b, Z, rev=60, h0=5e-5):
    """6.5 節と同じ時間を追う計算。終わりの 0.1 秒の、いちばん強い振動数と、そのときの全部の点の揺れ（複素数）"""
    T = 60 / n / NT; m = int(np.ceil(T / 2e-5)); dt = T / m; N = rev * NT * m; w = 2 * np.pi * fn; wd = w * np.sqrt(1 - Z * Z); E = np.exp(-Z * w * dt); C, s = np.cos(wd * dt), np.sin(wd * dt)
    A = E * (C + Z * w / wd * s), E * s / wd, -E * w * w / wd * s, E * (C - Z * w / wd * s); q = np.zeros(21); v = np.zeros(21); y = np.zeros(N + m + 1); L = int(.1 / dt); U = np.zeros((L, 18))
    for i in range(m, N + m):
        F = max(KS * b * 1e-3 * (h0 + y[i - m] - y[i]), 0.); p = a * F / w**2; d = q - p; q, v = A[0] * d + A[1] * v + p, A[2] * d + A[3] * v; u = q @ S + rs * F; y[i + 1] = u[16]
        if i >= N + m - L: U[i - N - m + L] = u
    H = np.fft.rfft((U - U.mean(0)) * np.hanning(L)[:, None], axis=0) / L * 4; k = abs(H[:, 16]).argmax(); return k / L / dt, H[k]


def width(Z):
    f = np.linspace(60, 1500, 144001); return -.5 / KS / (frf(f, fn, Z, a, a) + rs[16]).real.min() * 1e3


f0, u0 = chatter(5000, 1.2, .03); print("びびりの振動数 Hz", f0, "刃先の片側 µm", abs(u0[16]) * 1e6)
M = mac(u0[None], S)[0]; k = [0, 1, 2, 3, 4, 20]; lab = [f"{i + 1} 次" for i in range(5)] + ["工具"]
for i in range(21): print(i + 1, round(fn[i], 1), "MAC", M[i].round(4))
print("工具と3次の MAC", mac(S[20:], S[2:3])[0, 0]); b3, b6 = width(.03), width(.06); print("必ず安定な幅 3 % と 6 %", b3, b6)
g = np.array([sum(S[r] * a[r] / ((2 * np.pi * fn[r])**2 - w * w + 2j * z * 2 * np.pi * fn[r] * w) for r in range(21)) + rs for z, w in ((.03, 2 * np.pi * f0), (.06, 2 * np.pi * f0))]); print("減衰 3 % と 6 % の、550 Hz で揺れる形の MAC", mac(g[:1], g[1:])[0, 0], " 時間で解いた形と式の形", mac(u0[None], g[:1])[0, 0])

# ---- 図1：形を並べる（左右の動き。高さは床から）
zz = np.array([p[2] for p in P] + [.6, .5]) * 1000; col = [0, 1, 2, 3, 4]; hd = [5, 6, 7, 8]
sh = [((u0 / u0[16]).real, f"びびり中（{f0:.0f} Hz）", OR), (S[20] / S[20, 16], f"工具のモード（{ft:.0f} Hz）", BL), (S[2] / S[2, 16], f"3 次のモード（{fm[2]:.0f} Hz）", GY)]
fig, ax = plt.subplots(1, 3, figsize=(13, 7.6), sharey=True, layout="constrained")
for x, (u, t, c), mv in zip(ax, sh, (None, M[20], M[2])):
    u = u.reshape(9, 2)[:, 0]; x.axvline(0, color="#bbbbbb", lw=1.5)
    x.plot(u[col], zz[col], "s--", color=c, ms=10, lw=2, mfc="w", mew=2.5); x.plot(u[hd], zz[hd], "o-", color=c, ms=12, lw=4)
    x.set_title(t, color=c, fontsize=21, weight="bold"); x.set(xlim=(-1.3, 1.3), ylim=(200, 1750), xticks=(-1, 0, 1)); x.set_xlabel("左右の動き（刃先を 1）")
    if mv is not None: x.text(0, 1640, f"MAC = {mv:.2f}", ha="center", va="center", fontsize=25, weight="bold", color=c, bbox=dict(fc="w", ec="none", pad=3))
    else: x.text(0, 1640, "この形を調べる", ha="center", va="center", fontsize=21, color=c, bbox=dict(fc="w", ec="none", pad=3))
ax[0].set_ylabel("床からの高さ [mm]"); ax[0].text(.93, 560, "刃先", ha="center", fontsize=19); ax[0].text(-.12, 700, "主軸の先", ha="right", va="center", fontsize=19); ax[0].text(-.12, 1500, "コラム", ha="right", va="center", fontsize=19)
savefig(fig, ROOT / "fig/ch06/04_びびりの形.png")
# ---- 図2：MAC の棒
fig, x = plt.subplots(figsize=(11, 5.6), layout="constrained"); x.bar(range(6), M[k], color=[GY] * 5 + [BL], width=.6)
for i, r in enumerate(k): x.text(i, M[r] + .03, f"{M[r]:.2f}", ha="center", fontsize=22, weight="bold")
x.set(ylim=(0, 1.15), ylabel="びびりの形との MAC", yticks=(0, .5, 1)); x.set_xticks(range(6), [f"{l}\n{fn[r]:.0f} Hz" for l, r in zip(lab, k)], fontsize=20); savefig(fig, ROOT / "fig/ch06/04_2_MACの棒.png")
# ---- 図3：形が同じでも、限界は違う
fig, ax = plt.subplots(1, 2, figsize=(11.5, 5.4), layout="constrained"); mm = mac(g[:1], g[1:])[0, 0]
for x, v, t, fm_ in ((ax[0], (1, mm), "減衰比 3 % の形との MAC", "{:.2f}"), (ax[1], (b3, b6), "必ず安定な幅 [mm]", "{:.2f}")):
    x.bar((0, 1), v, color=(OR, GR), width=.55); x.set_title(t, fontsize=21); x.set_xticks((0, 1), ("減衰比\n3 %", "減衰比\n6 %"), fontsize=20); x.set(ylim=(0, max(v) * 1.2), yticks=(0, .5, 1) if v[0] == 1 else (0, .5, 1, 1.5))
    for i, q in enumerate(v): x.text(i, q + max(v) * .03, fm_.format(q), ha="center", fontsize=24, weight="bold")
savefig(fig, ROOT / "fig/ch06/04_3_形と限界.png")
