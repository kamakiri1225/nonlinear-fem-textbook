"""第1章の説明図とグラフ、説明アニメ"""
import json
import numpy as np
from figstyle import *
from ch01_models import *
FIG, RES = ROOT / "fig" / "ch01", ROOT / "results" / "ch01"
b, bj, sj, cj = np.load(RES / "basic.npz"), *(json.loads((RES / n).read_text()) for n in ("basic.json", "solid.json", "compare.json"))

# 01 ニュートン法と修正ニュートン法
fi = lambda u: 300 * u / (1 + u); x = np.linspace(0, 2.7, 200)
fig, axs = plt.subplots(2, 1, figsize=(8, 10), layout="constrained")
for ax, k, t in zip(axs, ("newton", "modified"), ("ニュートン・ラフソン法（毎回、傾きを作り直す）", "修正ニュートン法（最初の傾きを使い続ける）")):
    ax.plot(x, fi(x), color="k"); ax.axhline(200, color=GY, ls=":", lw=2); ax.text(.03, 205, "外の力 200 N", color=GY, va="bottom")
    u = bj[k][:6]
    for p, q in zip(u, u[1:]):
        ax.plot([p, q], [fi(p), 200], color=OR, lw=2.5); ax.plot([q, q], [200, fi(q)], color=BL, lw=2, ls="--")
    ax.plot(u, fi(np.array(u)), "o", color=BL, ms=9); ax.set(title=t, xlim=(0, 2.7), ylim=(0, 240), ylabel="力 [N]")
axs[1].set_xlabel("伸び u [mm]"); save(fig, FIG / "01_ニュートン法.png")

# 02 飛び移り
fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
ax.plot(b["w"], b["P"], color="k", label="つり合いの曲線"); p = np.array(bj["truss"]["path"])
ax.plot(p[:-1, 1], p[:-1, 0], "o", color=BL, ms=10, label="荷重を 5 N ずつ増やした計算"); ax.plot(p[-1:, 1], p[-1:, 0], "o", color=OR, ms=12)
arrow(ax, (p[-2, 1], p[-2, 0]), (p[-1, 1] - .4, p[-1, 0])); ax.text(12, 43, "一気に飛ぶ", ha="center", color=OR)
ax.axhline(0, color=GY, lw=1); ax.set(xlabel="頂点の沈み w [mm]", ylabel="荷重 P [N]", ylim=(-45, 80), xlim=(0, 23)); ax.legend(loc="upper left", frameon=False)
save(fig, FIG / "02_飛び移り.png")

# 03 等方硬化と移動硬化
fig, ax = plt.subplots(figsize=(8, 6.2), layout="constrained")
ax.plot(b["eps"] * 100, b["iso"][:, 0], color=BL, label="等方硬化"); ax.plot(b["eps"] * 100, b["kin"][:, 0], "--", color=OR, label="移動硬化")
ax.axhline(0, color=GY, lw=1); ax.axvline(0, color=GY, lw=1)
ax.set(xlabel="ひずみ [%]", ylabel="応力 [MPa]", ylim=(-520, 640)); ax.legend(loc="upper left", frameon=False, ncols=2); save(fig, FIG / "03_等方硬化と移動硬化.png")

# 04 ラジアルリターン
fig, ax = plt.subplots(figsize=(8, 6.6), layout="constrained"); t = np.linspace(0, 2 * np.pi, 200)
ax.fill(np.cos(t), np.sin(t), color=LB, alpha=.6); ax.plot(np.cos(t), np.sin(t), color=BL); ax.plot(1.15*np.cos(t), 1.15*np.sin(t), "--", color=BL, lw=2)
a, tr = np.array([.55, .35]), np.array([1.45, 1.1]); ret = tr / np.linalg.norm(tr) * 1.15
arrow(ax, a, tr, GY); arrow(ax, tr, ret, OR, 4.5); ax.plot([0, tr[0]], [0, tr[1]], ":", color=GY, lw=2)
for q, c in ((a, "k"), (tr, GY), (ret, OR), (np.zeros(2), "k")): ax.plot(*q, "o", color=c, ms=9)
ax.text(a[0] - .06, a[1] + .06, "前の応力", ha="right"); ax.text(tr[0] + .06, tr[1] + .03, "試しの応力\n（弾性と仮定）", va="center"); ax.annotate("戻した応力", ret, (1.42, .42), arrowprops=dict(arrowstyle="-", color=OR), color=OR, va="center")
ax.text(0, -.55, "弾性の範囲", ha="center"); ax.text(0, -1.3, "破線：硬化して広がった降伏面", ha="center", color=BL)
ax.set(xlim=(-1.3, 2.35), ylim=(-1.4, 1.4), aspect="equal"); ax.axis("off"); save(fig, FIG / "04_ラジアルリターン.png")

# 05 接線の違いと収束
fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); i = 6
for k, c, l in (("bbar", BL, "アルゴリズムに合った接線"), ("bbar_continuum", OR, "連続体の接線")):
    h = sj[k]["hist"][i]; ax.semilogy(range(1, len(h) + 1), h, "o-", color=c, label=l, ms=9)
ax.axhline(1e-9, color=GY, ls=":", lw=2); ax.set(xlabel="反復の回数", ylabel="残差 / 外の力", ylim=(1e-16, 10)); ax.legend(loc="upper right", frameon=False); ax.set_yticks([1e-15, 1e-10, 1e-5, 1]); ax.minorticks_off()
save(fig, FIG / "05_接線と収束.png")

# 06 円筒：内圧と外側の変位
N, E, bc, f = cylinder(); outer = np.where(np.isclose(np.hypot(N[:, 0], N[:, 1]), Bo))[0]; fr = free_dofs(N, bc)
fig, axs = plt.subplots(2, 1, figsize=(8, 10), layout="constrained"); pp = np.linspace(0, P_LIM - .02, 300)
[ax.plot([u_out(p) for p in pp], pp, color="#aaaaaa", lw=8, label="理論") for ax in axs]
for bb, c, m, l in ((True, BL, "o", "B-bar"), (False, OR, "s", "ふつうの積分")):
    mo, u, out = ep.Solid(N, E, ep.J2(**CYL), bb), np.zeros(N.size), [(0, 0)]
    for p in np.r_[20:180:20, 180:191:5, 192, *(() if bb else np.arange(195, 231, 5))]:
        u, *_ = ep.newton(mo, u, p * f.ravel(), fr, tol=1e-8); out.append((np.hypot(*(N + u.reshape(-1, 3))[outer, :2].T).mean() - Bo, p))
    [ax.plot(*np.array(out).T, m + "-", color=c, lw=2, ms=8, label=l) for ax in axs]
for ax, t, x in zip(axs, ("限界まで", "限界を超えたところまで（横軸を縮めた図）"), (.35, 15)):
    ax.axhline(P_LIM, color=GY, ls=":", lw=2); ax.set(title=t, ylabel="内圧 [MPa]", xlim=(-.01 * x, x), ylim=(0, 250))
axs[0].text(.005, P_LIM + 6, "限界の圧力 192 MPa", color=GY); axs[1].set_xlabel("外側の半径方向の変位 [mm]"); axs[0].legend(loc="lower right", frameon=False); save(fig, FIG / "06_円筒の内圧と変位.png")

# 07 円筒の応力
d = np.load(RES / "cylinder.npz"); fig, axs = plt.subplots(2, 1, figsize=(8, 9.4), layout="constrained", sharex=True); r = np.linspace(A, Bo, 300)
for ax, k, t in zip(axs, (1, 0), ("周方向の応力", "半径方向の応力")):
    for p, c in ((100, GR), (160, BL), (185, OR)):
        ax.plot(r, cyl_stress(r, p)[k], color=c, label=f"{p} MPa"); ax.plot(d["r"][:, ::1].ravel(), d[("r", "t")[k] + str(p)].ravel(), "o", color=c, ms=5, mfc="w")
    ax.set(title=t, ylabel="応力 [MPa]")
axs[0].legend(title="内圧", loc="lower right", frameon=False, ncols=3); axs[0].set_ylim(-60, 270); axs[1].set_xlabel("半径 [mm]"); save(fig, FIG / "07_円筒の応力.png")

# 08 穴あき板
q = np.load(RES / "plate_fistr.npz"); L, ux, sx = (np.r_[0, q[k]] for k in ("load", "ux", "sx"))
fig, axs = plt.subplots(2, 1, figsize=(8, 9.8), layout="constrained")
for ax, y, xl, yl in ((axs[0], ux, "端の伸び [mm]", "引張り応力 [MPa]"), (axs[1], sx, "穴のふちの応力 σx [MPa]", "引張り応力 [MPa]")):
    ax.plot(y[:16], L[:16], "o-", color=BL, label="引っ張る"); ax.plot(y[15:], L[15:], "s-", color=OR, label="力を抜く"); ax.set(xlabel=xl, ylabel=yl, ylim=(0, 165)); ax.axvline(0, color=GY, lw=1)
axs[0].legend(loc="lower right", frameon=False); save(fig, FIG / "08_穴あき板.png")


# A1 1 次元の戻し
def draw(fig, k):
    ax = fig.add_subplot(); H = 20000.; ee, s, epz, p = 0, 0, 0, 0; path = [(0, 0)]
    for n in range(k // 2 + 1):
        ee += .0005; t = 205000 * (ee - epz); g = max(t - 250 - H * p, 0) / (205000 + H); s = t - 205000 * g; old = path[-1]
        if n < k // 2 or k % 2: epz += g; p += g; path.append((ee * 100, s))
    ax.plot([0, 25/205, .45], [0, 250, 250 + 205000*H/(205000+H)*(.0045 - 250/205000)], color="#cccccc", lw=8)
    ax.plot(*np.array(path).T, "o-", color=BL, ms=7)
    ax.plot([old[0], ee * 100], [old[1], t], "--", color=GY, lw=2.5); ax.plot(ee * 100, t, "o", color=GY, ms=10)
    if k % 2 and g > 0: arrow(ax, (ee * 100, t), (ee * 100, s))
    ax.set(xlim=(0, .45), ylim=(0, 420), xlabel="ひずみ [%]", ylabel="応力 [MPa]", title="② 降伏線まで戻す" if k % 2 and g > 0 else "① 弾性と仮定して進む")


gif(FIG / "A1_試しの応力と戻し.gif", draw, range(16), (8, 5.4), 550, 32)
