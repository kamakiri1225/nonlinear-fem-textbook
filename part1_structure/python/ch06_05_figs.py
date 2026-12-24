"""第6章の説明図とグラフ（matplotlib。ParaView の図ではない）"""
import json
import numpy as np
from figstyle import *
import fem2d as fe
from ch06_01_plane import lame

FIG, RES = ROOT / "fig" / "ch06", ROOT / "results" / "ch06"
P, S, C = (json.loads((RES / f).read_text(encoding="utf8")) for f in ("plane.json", "shell.json", "compare.json"))

# 01 次元の減らし方
fig = plt.figure(figsize=(8, 7.4)); axs = [fig.add_subplot(2, 2, i + 1, projection="3d") for i in range(4)]
fig.subplots_adjust(0, .02, 1, .93, 0, .18)


def box(ax, a, b, c, col=LB):
    from itertools import product
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    q = np.array(list(product((0, a), (0, b), (0, c))))
    f = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    ax.add_collection3d(Poly3DCollection([q[i] for i in f], fc=col, ec=BL, lw=1.8, alpha=.95))


def ring(ax, r0, r1, h, t0, t1):
    t = np.linspace(t0, t1, 50); z = np.array([0, h])
    for r in (r0, r1):
        T, Z = np.meshgrid(t, z); ax.plot_surface(r*np.cos(T), r*np.sin(T), Z, color=LB, shade=True, lw=0)
    T, R = np.meshgrid(t, [r0, r1]); ax.plot_surface(R*np.cos(T), R*np.sin(T), 0*R + h, color="#a9c8ea", lw=0)


from mpl_toolkits.mplot3d.art3d import Poly3DCollection
box(axs[0], 3, .18, 2.4); axs[0].set_title("平面応力（薄い板）")
box(axs[1], 1.5, 4, 1.5)
axs[1].add_collection3d(Poly3DCollection([[(0, 0, 0), (1.5, 0, 0), (1.5, 0, 1.5), (0, 0, 1.5)]], fc=OR, ec="k", alpha=.9))
axs[1].set_title("平面ひずみ（長い物の断面）")
ring(axs[2], .9, 1.7, 1.8, np.radians(-20), np.radians(250))
q = np.radians(-20); e = np.array([np.cos(q), np.sin(q)])
axs[2].add_collection3d(Poly3DCollection([[(*e*.9, 0), (*e*1.7, 0), (*e*1.7, 1.8), (*e*.9, 1.8)]], fc=OR, ec="k"))
axs[2].set_title("軸対称（回転した形）")
U, V = np.meshgrid(np.linspace(0, 3.4, 9), np.linspace(-1, 1, 11))
axs[3].plot_surface(U, 1.7*np.sin(V), 2.6*np.cos(V), color=LB, edgecolor=BL, lw=1); axs[3].set_title("シェル（曲がった薄い板）")
for ax, (a, b, c) in zip(axs, ((3, 3, 2.5), (2.6, 4, 2), (3.4, 3.4, 2), (3.4, 3, 2.4))):
    ax.set_box_aspect((a, b, c), zoom=1.25); ax.axis("off"); ax.view_init(24, -58)
axs[0].set(xlim=(0, 3), ylim=(-1.4, 1.6), zlim=(0, 2.5)); axs[1].set(xlim=(-.5, 2.1), ylim=(0, 4), zlim=(0, 2))
axs[2].set(xlim=(-1.7, 1.7), ylim=(-1.7, 1.7), zlim=(0, 2)); axs[3].set(xlim=(0, 3.4), ylim=(-1.5, 1.5), zlim=(1, 3.4))
save(fig, FIG / "01_次元の減らし方.png")

# 02 穴のまわりの応力
a = np.load(RES / "hole16.npz"); pos, sig = a["pos"].reshape(-1, 2), a["sig"].reshape(-1, 3)
m = np.arctan2(pos[:, 0], pos[:, 1]) < np.radians(1.0)
y = np.linspace(5, 50, 300); r = 5 / y
fig, ax = plt.subplots(figsize=(8, 5.2), layout="constrained")
o = np.argsort(pos[m, 1])[::3]
ax.plot(pos[m, 1][o], sig[m, 0][o], "o", ms=13, color=OR, label="有限要素法（積分点）")
ax.plot(y, 100*(1 + .5*r**2 + 1.5*r**4), color="k", lw=2, label="理論（無限に広い板）")
ax.axhline(100, color=BL, lw=2, ls="--"); ax.text(49, 108, "遠くの応力 100 MPa", color=BL, ha="right")
ax.set(xlabel="穴の中心からの距離 y [mm]", ylabel=r"$\sigma_x$ [MPa]", ylim=(80, 320), xlim=(3, 51)); ax.legend()
save(fig, FIG / "02_穴のまわりの応力.png")

# 03 円筒の応力
r = np.linspace(50, 100, 100); u, sr, st = lame(r)
A, B = np.load(RES / "cyl_axi.npz"), np.load(RES / "cyl_pe.npz")
fig, ax = plt.subplots(figsize=(8, 5.2), layout="constrained")
ax.plot(r, st, color=GY, label="理論"); ax.plot(r, sr, color=GY); ax.axhline(0, color="k", lw=1)
ax.plot(B["r"].ravel()[::9], B["hoop"].ravel()[::9], "s", ms=11, mfc="none", mew=2.5, color=BL, label="平面ひずみ（1/4 断面）")
ax.plot(A["r"].ravel()[::2], A["hoop"].ravel()[::2], "o", ms=7, color=OR, label="軸対称")
ax.text(75, 113, r"周方向 $\sigma_\theta$（引張り）", color="k"); ax.text(72, -62, r"半径方向 $\sigma_r$（圧縮）", color="k")
ax.set(xlabel="半径 r [mm]", ylabel="応力 [MPa]", ylim=(-115, 235)); ax.legend(loc="upper right", ncols=1)
save(fig, FIG / "03_円筒の応力.png")

# 04 体積ロッキング
L = P["lock"]; x = range(len(L))
fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
ax.axhline(100, color=GY, ls="--", lw=2)
ax.plot(x, [q["bbar"]*100 for q in L], "o-", ms=12, color=BL); ax.plot(x, [q["full"]*100 for q in L], "s-", ms=12, color=OR)
ax.text(2.6, 86, "B-bar 要素", color=BL); ax.text(3.25, 40, "ふつうの\n2×2 点積分", color=OR)
ax.set_xticks(x, [f"{q['nu']:g}" for q in L], fontsize=16); ax.set(xlabel=r"ポアソン比 $\nu$", ylabel="内側の変位 / 理論 [%]", ylim=(0, 115))
save(fig, FIG / "04_体積ロッキング.png")

# 05 シェルの断面
fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
s = np.linspace(0, 10, 60); w = -.028*s**2; th = -.056*s
for z, l in ((-.7, 3), (.7, 3)):
    ax.plot(s, 0*s + z + 3.2, color=GY, lw=2, ls="--"); ax.plot(s - z*np.sin(th), w + z*np.cos(th), color=BL, lw=l)
ax.plot(s, 0*s + 3.2, color=GY, lw=1.5, ls=":"); ax.plot(s, w, color=BL, ls=":", lw=2.5)
for i in (0, 20, 40, 59):
    t = th[i]; g = t + (.0 if i == 0 else .10)
    ax.plot([s[i]]*2, [2.5, 3.9], color=GY, lw=2)
    ax.plot([s[i] + .7*np.sin(g), s[i] - .7*np.sin(g)], [w[i] - .7*np.cos(g), w[i] + .7*np.cos(g)], color=OR, lw=5)
    ax.plot(s[i], w[i], "o", ms=11, color="k")
ax.text(.2, 4.15, "変形前", color=GY); ax.text(5.6, 1.15, "法線は曲がらず、\n傾くだけ", color=OR)
ax.text(-.2, -3.9, "節点（●）は中央の面に置く\n移動 3 つと回転 3 つを持つ", color="k")
ax.set(xlim=(-.4, 11.6), ylim=(-4.1, 4.8), aspect="equal"); ax.axis("off")
save(fig, FIG / "05_シェルの断面と回転.png")

# 06 厚さ方向の応力
fig, axs = plt.subplots(1, 3, figsize=(8, 4.2), layout="constrained", sharey=True)
z = np.array([-1, 1])
for ax, (a0, b0, t) in zip(axs, ((60, 0, "膜（引張り）"), (0, 60, "曲げ"), (60, 60, "合計"))):
    v = a0 + b0*z; zz = np.linspace(-1, 1, 50); vv = a0 + b0*zz
    ax.fill_betweenx(zz, 0, vv, where=vv >= 0, color="#fbd5bf"); ax.fill_betweenx(zz, 0, vv, where=vv <= 0, color=LB)
    ax.plot(v, z, color=OR); ax.axvline(0, color="k", lw=2)
    g = z / 3**.5; ax.plot(a0 + b0*g, g, "o", ms=12, color=BL)
    ax.set(title=t, xlim=(-75, 135), xticks=[-60, 0, 60, 120], yticks=[-1, 0, 1]); ax.set_yticklabels(["裏", "中央", "表"])
axs[1].set_xlabel("応力 [MPa]（● は厚さ方向の積分点）")
save(fig, FIG / "06_厚さ方向の応力.png")

# 07 MITC4 のサンプル点
fig, axs = plt.subplots(1, 2, figsize=(8, 4.6), layout="constrained")
ax = axs[0]; ax.add_patch(plt.Rectangle((-1, -1), 2, 2, fc="#eef4fb", ec=BL, lw=3))
for x0, y0 in ((-1, 0), (1, 0)): ax.plot(x0, y0, "s", ms=17, color=GR)
for x0, y0 in ((0, -1), (0, 1)): ax.plot(x0, y0, "o", ms=17, color=OR)
for a0, b0, _ in fe.gauss_points(2): ax.plot(a0, b0, "x", ms=14, mew=4, color="k")
ax.text(0, .72, r"$\gamma_{\xi\zeta}$", ha="center", va="center", color=OR, fontsize=26); ax.text(.72, 0, r"$\gamma_{\eta\zeta}$", ha="center", va="center", color=GR, fontsize=26)
ax.set(xlim=(-1.2, 1.2), ylim=(-1.2, 1.2), aspect="equal", title="せん断を測る場所"); ax.axis("off")
ax = axs[1]; x = np.linspace(-1, 1, 50)
ax.plot(x, x, color=GY, label="そのまま計算"); ax.plot(x, 0*x, color=OR, label="MITC4")
ax.plot([-3**-.5, 3**-.5], [-3**-.5, 3**-.5], "x", ms=14, mew=4, color="k"); ax.plot(0, 0, "o", ms=15, color=OR)
ax.set(xlabel=r"$\xi$", title="曲げたときの余分なせん断", xticks=[-1, 0, 1], yticks=[0], ylim=(-1.2, 1.9)); ax.legend(loc="upper left")
save(fig, FIG / "07_MITC4.png")

# 08 薄くするとロッキング
fig, ax = plt.subplots(figsize=(8, 5), layout="constrained"); T = S["thin"]; x = [q["L_t"] for q in T]
ax.axhline(100, color=GY, ls="--", lw=2)
ax.plot(x, [q["mitc"]*100 for q in T], "o-", ms=12, color=BL); ax.plot(x, [q["full"]*100 for q in T], "s-", ms=12, color=OR)
ax.text(300, 84, "MITC4", color=BL); ax.text(75, 30, "そのまま積分", color=OR)
ax.set_xscale("log"); ax.set(xlabel="辺の長さ / 厚さ", ylabel="中央のたわみ / 薄板の理論 [%]", ylim=(0, 128))
save(fig, FIG / "08_薄い板のロッキング.png")

# 09 屋根の収束
fig, ax = plt.subplots(figsize=(8, 5), layout="constrained"); T = S["roof"]; x = [q["n"] for q in T]
ax.axhline(.3024, color=GY, ls="--", lw=2); ax.text(4, .312, "基準 0.3024", color=GY)
ax.plot(x, [q["mitc"] for q in T], "o-", ms=12, color=BL); ax.plot(x, [q["full"] for q in T], "s-", ms=12, color=OR)
ax.text(12, .255, "MITC4", color=BL); ax.text(8.4, .105, "そのまま積分", color=OR)
ax.set_xscale("log", base=2); ax.set_xticks(x, [f"{n}×{n}" for n in x]); ax.minorticks_off()
ax.set(xlabel="分割", ylabel="へり中央のたわみ", ylim=(0, .34))
save(fig, FIG / "09_屋根の収束.png")
