"""第2章のグラフ"""
import json
from figstyle import *
from ch02_models import *
FIG, RES = ROOT / "fig" / "ch02", ROOT / "results" / "ch02"; FIG.mkdir(exist_ok=True)
z, R = np.load(RES / "calc.npz"), json.loads((RES / "calc.json").read_text())

# 01 材料ごとの反応（説明図）：力をかけて、保ち、抜く
t = np.linspace(0, 10, 1001); on = (t >= 2) & (t < 7)
st = on.astype(float); pl = np.where(on, 1.6, np.where(t >= 7, .6, 0))
c = lambda q: np.where(q > 0, 1 - np.exp(-np.maximum(q, 0) / 1.2), 0); ve = .5 * (st + 1.2 * c(t - 2) - 1.2 * c(t - 7))
cr = st * .6 + .22 * np.clip(t - 2, 0, 5)
fig, axs = plt.subplots(2, 2, figsize=(8.4, 7.4), layout="constrained", sharex=True, sharey=True)
for ax, y, n, col in zip(axs.flat, (st * .8, pl, ve, cr), ("弾性", "弾塑性", "粘弾性", "クリープ"), (GY, BL, GR, OR)):
    ax.axvspan(2, 7, color="#eeeeee"); ax.plot(t, y, color=col); ax.set(title=n, ylim=(-.1, 2.3), xticks=[], yticks=[]); ax.text(4.5, 2.2, "力をかける間", ha="center", va="top", fontsize=16, color=GY)
for ax in axs[1]: ax.set_xlabel("時間")
for ax in axs[:, 0]: ax.set_ylabel("伸び")
save(fig, FIG / "01_材料ごとの反応.png")

# 02 公称応力と真応力
sig, eps, p = true_curve(); fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
ax.plot(TEST[:, 0], TEST[:, 1], "o-", color=GY, label="引張試験（公称応力と公称ひずみ）"); ax.plot(eps * 100, sig, "s-", color=BL, label="真応力と対数ひずみ")
ax.set(xlabel="ひずみ [%]", ylabel="応力 [MPa]", ylim=(0, 620), xlim=(0, 16)); ax.legend(frameon=False, loc="lower right"); save(fig, FIG / "02_公称応力と真応力.png")

# 03 入力の間違い
fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
ax.plot(TEST[:, 0], TEST[:, 1], "o", color="k", ms=11, mfc="w", mew=2.5, label="引張試験"); ax.plot(z["e"] * 100, z["tr"], color=BL, label="真応力に直して入力"); ax.plot(z["e"] * 100, z["nm"], "--", color=OR, label="公称のまま入力（間違い）")
ax.set(xlabel="公称ひずみ [%]", ylabel="公称応力 [MPa]", ylim=(250, 520), xlim=(0, 16)); ax.legend(frameon=False, loc="lower right"); save(fig, FIG / "03_入力の間違い.png")

# 04 くり返し荷重
e = np.r_[0, z["cyc"]] * 100; g = lambda k: np.r_[0, z[k]]
fig, axs = plt.subplots(2, 1, figsize=(8, 11), layout="constrained", sharex=True)
for ax, py, fk, n, tt in ((axs[0], "iso", "f_iso", "等方硬化", 640), (axs[1], "kin", "f_fix", "移動硬化", 640)):
    ax.plot(e, g(py), color=BL, label="Python"); ax.plot(e[::12], g(fk)[::12], "o", color="k", mfc="w", ms=9, mew=2, label="FrontISTR" if py == "iso" else "FrontISTR（1 行直した版）")
    ax.axhline(0, color=GY, lw=1); ax.axvline(0, color=GY, lw=1); ax.set(title=n, ylabel="応力 [MPa]", ylim=(-700, 900)); 
axs[1].plot(e, g("f_kin"), "--", color=OR, label="FrontISTR 5.9 のまま")
for ax in axs: ax.legend(frameon=False, loc="upper left")
axs[1].set_xlabel("ひずみ [%]"); save(fig, FIG / "04_くり返し荷重.png")

# 05 曲げモーメントと曲率
b = R["bend"]; fac, kf = np.array(b["fac"]), np.array(b["kf"]); m = np.linspace(0, 1.4, 300)
fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
ax.plot([kappa(v) for v in m], m, color="#aaaaaa", lw=8, label="理論"); ax.plot([kappa(1.4), kappa(1.4) - 1.4], [1.4, 0], color="#aaaaaa", lw=8)
ax.plot(np.r_[0, kf[:28]], np.r_[0, fac[:28]], "o-", color=BL, ms=7, label="曲げる"); ax.plot(kf[27:], fac[27:], "s-", color=OR, ms=7, label="力を抜く")
ax.axhline(1.5, color=GY, ls=":", lw=2); ax.text(.02, 1.52, "限界 1.5", color=GY, va="bottom")
ax.set(xlabel="曲率（降伏の始まり = 1）", ylabel="曲げモーメント（降伏の始まり = 1）", xlim=(0, 2.5), ylim=(0, 1.7)); ax.legend(frameon=False, loc="lower right"); save(fig, FIG / "05_曲げと戻り.png")

# 06 断面の応力
y = np.linspace(-5, 5, 801); s1 = -np.sign(np.mean(z["bs1"] * z["by"])) * bend_stress(y, 1.4); s1 = s1 if np.mean(z["bs1"] * z["by"]) * np.mean(s1 * y) > 0 else -s1
s2 = s1 - np.sign(s1[-1]) * 1.4 * 250 * y / 5
fig, axs = plt.subplots(1, 2, figsize=(8.6, 6.2), layout="constrained", sharey=True)
for ax, s, k, tt in zip(axs, (s1, s2), ("bs1", "bs2"), ("曲げているとき", "力を抜いたあと")):
    ax.plot(s, y, color="#aaaaaa", lw=7, label="理論"); ax.plot(z[k], z["by"], "o", color=BL, ms=6, mfc="w", mew=1.8, label="計算"); ax.axvline(0, color=GY, lw=1); ax.axhline(0, color=GY, lw=1); ax.set(title=tt, xlabel="曲げ応力 [MPa]", xlim=(-300, 300), xticks=[-250, 0, 250])
axs[0].set_ylabel("断面の高さ [mm]"); axs[1].legend(frameon=False, loc="lower right", fontsize=15, borderaxespad=0); save(fig, FIG / "06_断面の応力.png")

# 07 応力緩和
G0 = VIS["E"] / 2 / (1 + VIS["nu"]); tt = np.linspace(0, 60, 600); th = G0 * .01 * (.3 + sum(g_ * np.exp(-tt / q) for g_, q in VIS["terms"])) * 1000
fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); ax.plot(tt, th, color="#aaaaaa", lw=8, label="理論"); i = [1, 2, 3, 5, 8, 12, 20, 30, 45, 60, 80, 100, 120]
ax.plot(z["vt"][i], z["vs"][i] * 1000, "o", color=BL, ms=9, label="Python"); ax.plot(z["vt"][i], z["vf"][i] * 1000, "+", color=OR, ms=15, mew=2.5, label="FrontISTR")
ax.axhline(G0 * 3, color=GY, ls=":", lw=2); ax.text(59, G0 * 3 - .6, "最後に残る 30 %", ha="right", va="top", color=GY); ax.set(xlabel="時間 [秒]", ylabel="せん断応力 [kPa]", xlim=(0, 61), ylim=(0, 38)); ax.legend(frameon=False); save(fig, FIG / "07_応力緩和.png")

# 08 引っ張る速さ
fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); x = np.arange(0, 101) / 100
for k, c_, l in (("ratea", OR, "0.1 秒"), ("rateb", BL, "3 秒"), ("ratec", GR, "300 秒")): ax.plot(x, np.r_[0, z[k]] * 1000, color=c_, label=l)
ax.set(xlabel="ひずみ [%]", ylabel="応力 [kPa]", xlim=(0, 1.02), ylim=(0, 110)); ax.legend(title="1 % まで引く時間", frameon=False); save(fig, FIG / "08_引っ張る速さ.png")

# 09 クリープ：応力一定と、ひずみ一定
A_, n_, Ey = CRP["A"], CRP["n"], CRP["E"]; f40 = np.array([fres("20261222_040_creep_constant_stress", k)[0]["DISPLACEMENT"][6, 0] for k in range(1, 102)])
fig, axs = plt.subplots(2, 1, figsize=(8, 10.4), layout="constrained"); T = np.linspace(0, 1000, 500)
axs[0].plot(T, (100 / Ey + A_ * 100**n_ * T) * 100, color="#aaaaaa", lw=8, label="理論（微小ひずみ）"); axs[0].plot(np.arange(101)[::10] * 10, f40[::10] * 100, "o", color=OR, ms=9, label="FrontISTR（大変形）")
axs[0].set(title="応力を 100 MPa に保つ", ylabel="ひずみ [%]", xlim=(0, 1010), ylim=(0, 1.25)); axs[0].legend(frameon=False)
axs[1].plot(T, (150.0**(1 - n_) + (n_ - 1) * Ey * A_ * T)**(1 / (1 - n_)), color="#aaaaaa", lw=8, label="理論")
for k, c_, m_ in ((2, BL, "-"), (20, GR, "--"), (100, OR, "o-")): axs[1].plot(np.arange(len(z[f"r{k}"])) * k, z[f"r{k}"], m_, color=c_, ms=8, lw=2.5, label=f"刻み {k} 時間")
axs[1].set(title="ひずみを 0.1 % に保つ", xlabel="時間 [時間]", ylabel="応力 [MPa]", xlim=(0, 1010), ylim=(0, 160)); axs[1].legend(frameon=False); save(fig, FIG / "09_クリープ.png")

# 10 円筒
fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); r = np.linspace(RA, RB, 200); q = PC / (4 - 1); cT = z["cT"]
ax.plot(r, q * (1 + RB**2 / r**2), color="#bbbbbb", lw=7); ax.plot(r, creep_cyl(r)[1], color="#bbbbbb", lw=7, label="理論（はじめと、最後）")
for h, c_ in ((0, OR), (25, GR), (100, "#8a5fb0"), (4000, BL)):
    k = int(np.argmin(abs(cT - h))); o = np.argsort(z["cr"].ravel()); ax.plot(z["cr"].ravel()[o], z["cst"][k].ravel()[o], "o", color=c_, ms=6, label=f"{h} 時間")
ax.set(xlabel="半径 [mm]", ylabel="周方向の応力 [MPa]", ylim=(0, 90)); ax.legend(frameon=False, loc="lower left", ncols=2); save(fig, FIG / "10_円筒の応力の移り変わり.png")
