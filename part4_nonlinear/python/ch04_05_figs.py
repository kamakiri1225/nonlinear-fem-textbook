"""第4章のグラフ"""
import json
from figstyle import *
from ch04_models import *
FIG, RES = ROOT / "fig" / "ch04", ROOT / "results" / "ch04"; FIG.mkdir(exist_ok=True)
z, R_ = np.load(RES / "calc.npz"), json.loads((RES / "calc.json").read_text())

# 01 線形、弾性のまま大変形、ネオフック
l = np.linspace(.35, 3, 400); fig, ax = plt.subplots(figsize=(8, 6.4), layout="constrained"); ax.axhline(0, color=GY, lw=1); ax.axvline(1, color=GY, lw=1)
ax.plot(l, 3 * (l - 1), "--", color=GY, label="線形弾性（微小変形）"); ax.plot(l, 1.5 * l * (l**2 - 1), color=OR, label="線形弾性の式のまま大変形"); ax.plot(l, nominal(l, .5, 0, "uni"), color=BL, label="ネオフック")
ax.set(xlabel="伸び率 λ（1 が元の長さ）", ylabel="公称応力 [MPa]", xlim=(.35, 3), ylim=(-6, 6)); ax.legend(frameon=False, loc="lower right"); save(fig, FIG / "01_伸び率と応力.png")

# 02 1軸と等2軸
lam = 1 + np.arange(1, 41) * .05; l = np.linspace(1, 3, 200); fig, axs = plt.subplots(2, 1, figsize=(8, 11), layout="constrained", sharex=True)
for ax, mode, t in zip(axs, ("uni", "bi"), ("1 方向に引っ張る", "2 方向に同じだけ引っ張る")):
    ax.plot(l, nominal(l, .5, 0, mode), color=BL, label="ネオフック"); ax.plot(l, nominal(l, .4, .1, mode), color=OR, label="ムーニー・リブリン"); ax.set(title=t, ylabel="公称応力 [MPa]", xlim=(1, 3.03), ylim=(0, None))
k = slice(3, None, 4); axs[0].plot(lam[k], z["f_uni_neo"][k], "+", color="k", ms=15, mew=2.2, label="FrontISTR"); axs[0].plot(lam[k], z["f_uni_mr"][k], "+", color="k", ms=15, mew=2.2); axs[1].plot(lam[k], z["f_bi_mr"][k], "+", color="k", ms=15, mew=2.2, label="FrontISTR")
axs[0].legend(frameon=False, loc="upper left"); axs[1].legend(frameon=False, loc="upper left"); axs[1].set_xlabel("伸び率 λ"); save(fig, FIG / "02_引っ張り方の違い.png")

# 03 風船
l = np.linspace(1, 5, 400); fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
for c1, c2, c, n in ((.5, 0, BL, "ネオフック"), (.4, .1, OR, "ムーニー・リブリン")): ax.plot(l, 4 * .02 * (1 / l - l**-7.) * (c1 + c2 * l**2) * 1000, color=c, label=n)
i = 7**(1/6); ax.plot(i, 40 * (1 / i - i**-7.), "o", color=BL, ms=12); ax.annotate("いちばんきつい\n（λ = 1.38）", (i, 40 * (1 / i - i**-7.)), (1.25, 6), color=BL)
ax.set(xlabel="半径の伸び率 λ", ylabel="風船の中の圧力 [kPa]", xlim=(1, 5), ylim=(0, 60)); ax.legend(frameon=False, loc="upper right"); save(fig, FIG / "03_風船の圧力.png")

# 04 ロッキング
d = np.arange(1, 11) * .2; fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
for t, c, n in (("full", OR, "ふつうの要素"), ("fbar", BL, "F-bar 要素")): ax.plot(np.r_[0, d], np.r_[0, z["q_" + t]] / 1000, color=c, label=n + "（Python）"); ax.plot(d, z["qf_" + t] / 1000, "+", color="k", ms=15, mew=2.2, label="FrontISTR" if t == "fbar" else None)
ax.set(xlabel="縮めた量 [mm]（厚さ 20 mm のうち）", ylabel="押す力 [kN]", xlim=(0, 2.05), ylim=(0, None)); ax.legend(frameon=False); save(fig, FIG / "04_体積ロッキング.png")

# 05 穴あき板：力と伸び
fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); x = z["pd"] * 2; ax.plot(x, R_["plate"]["k0"] * x / 2, "--", color=GY, label="はじめの硬さのまま（線形）")
ax.plot(np.r_[0, x], np.r_[0, z["P"]], color=BL, label="Python"); ax.plot(x[4::5], z["Pf"][4::5], "+", color=OR, ms=17, mew=2.5, label="FrontISTR")
ax.set(xlabel="板の伸び [mm]（元の長さ 100 mm）", ylabel="引っ張る力 [N]", xlim=(0, 102), ylim=(0, None)); ax.legend(frameon=False); save(fig, FIG / "05_穴あき板の力.png")

# 06 形状率
s = np.array(R_["shape"]); t = np.linspace(5, 40, 200); fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
ax.plot(t, 3 * (1 + 2 * (12.5 / t)**2), color="#aaaaaa", lw=8, label="目安の式"); ax.plot(s[:, 0], s[:, 2] * s[:, 0] / 2500, "o", color=BL, ms=12, label="Python（F-bar 要素）"); ax.axhline(3, color=GR, ls="--", label="接着していないとき（E = 3 MPa）")
ax.set(xlabel="ゴムの厚さ [mm]（1 辺 50 mm）", ylabel="見かけのヤング率 [MPa]", xlim=(0, 42), ylim=(0, None)); ax.legend(frameon=False); save(fig, FIG / "06_薄いほど硬い.png")

# 07 反復の回数
n = [len(b.split(" iter:")) - 1 for b in (FR / "20261222_052_rubber_plate_hole" / "solver.log").read_text(errors="replace").split("sub_step=")[1:]]; m = [len(b.split(" iter:")) - 1 for b in (FR / "fbar_fixed_iterations.txt").read_text(errors="replace").split("sub_step=")[1:]]
fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained"); ax.plot(range(1, 101), n, color=OR, label="FrontISTR 5.9"); ax.plot(range(1, 101), m, color=BL, label="接線を 1 行直したもの"); ax.set(xlabel="板の伸び [%]", ylabel="反復の回数", xlim=(0, 101), ylim=(0, None)); ax.legend(frameon=False); save(fig, FIG / "07_反復の回数.png"); print(n[-1], max(m), sum(n), sum(m))
