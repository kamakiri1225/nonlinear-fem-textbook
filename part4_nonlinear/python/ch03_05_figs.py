"""第3章のグラフ"""
import json
from figstyle import *
from ch03_models import *
FIG, RES = ROOT / "fig" / "ch03", ROOT / "results" / "ch03"; FIG.mkdir(exist_ok=True)
z, R = np.load(RES / "calc.npz"), json.loads((RES / "calc.json").read_text())

# 01 接触の条件：すき間と押す力（説明図）
fig, axs = plt.subplots(1, 2, figsize=(8.6, 5), layout="constrained", sharey=True)
axs[0].plot([0, 0, 1], [1, 0, 0], color=BL, lw=6); axs[0].set(title="押す力", xlabel="すき間", ylabel="面にはたらく力")
axs[0].text(.06, .8, "当たっている", color=BL); axs[0].text(.42, .07, "離れている", color=BL)
axs[1].plot([-1, 0, 0, 1], [-.6, -.6, .6, .6], color=OR, lw=6); axs[1].set(title="摩擦力", xlabel="すべった量")
axs[1].text(.95, .67, "すべる", color=OR, ha="right"); axs[1].text(-.07, .05, "くっつく", color=OR, ha="right"); axs[1].text(-.98, -.52, "すべる", color=OR); axs[1].axhline(0, color=GY, lw=1)
for ax in axs: ax.set(xticks=[0], yticks=[0], ylim=(-.75, 1.05))
axs[0].set_xlim(-.25, 1.05); save(fig, FIG / "01_接触の条件.png")

# 02 壁の手前のばね：ペナルティ
F = np.linspace(0, 300, 301); k, g = 1000.0, .1; fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
ax.plot(np.where(F < 100, F / k, g), F, color="#aaaaaa", lw=8, label="正しい答え（ラグランジュ乗数法）")
for e, c, l in ((1e3, OR, "ペナルティ 1000 N/mm"), (1e4, GR, "ペナルティ 10000 N/mm"), (1e5, BL, "ペナルティ 100000 N/mm")): ax.plot(np.where(F < 100, F / k, (F + e * g) / (k + e)), F, color=c, label=l)
ax.set(xlabel="ばねの先の位置 [mm]（壁は 0.1 mm）", ylabel="引っ張る力 [N]", xlim=(0, .21), ylim=(0, 470), yticks=[0, 100, 200, 300]); ax.legend(frameon=False, loc="upper left"); save(fig, FIG / "02_ペナルティ法.png")

# 03 二重円筒：接触圧
r = np.array(R["rings"]["py"]); t = np.array(R["rings"]["th"]); p = np.linspace(0, 100, 401); fp = R["rings"]["fistr_pc"]
fig, axs = plt.subplots(2, 1, figsize=(8, 9.6), layout="constrained", sharex=True)
axs[0].plot(p, [ring_pc(a) for a in p], color="#aaaaaa", lw=8, label="理論"); axs[0].plot(r[:, 0], r[:, 3], "o", color=BL, ms=10, label="Python"); axs[0].plot(r[:, 0], fp, "+", color=OR, ms=17, mew=2.5, label="FrontISTR")
axs[0].set(ylabel="接触圧力 [MPa]", ylim=(-.6, 15)); axs[0].legend(frameon=False)
axs[1].plot(p, [lame(a, ring_pc(a), RA, RM, RA)[0] * 1000 for a in p], color="#aaaaaa", lw=8); axs[1].plot(p, [lame(ring_pc(a), 0, RM + GAP, RB + GAP, RB + GAP)[0] * 1000 for a in p], color="#aaaaaa", lw=8)
axs[1].plot(r[:, 0], r[:, 1] * 1000, "o", color=BL, ms=10); axs[1].plot(r[:, 0], r[:, 2] * 1000, "o", color=BL, ms=10); axs[1].text(60, 92, "内側の筒の内面", ha="right"); axs[1].text(98, 8, "外側の筒の外面", ha="right")
axs[1].set(xlabel="内圧 [MPa]", ylabel="半径方向の変位 [µm]", xlim=(0, 103), ylim=(-4, 125)); save(fig, FIG / "03_二重円筒.png")

# 04 ヘルツ：格子の細かさ
fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); q = R["hertz"]["0.2"]; x = np.linspace(0, q["a"], 400)
ax.plot(np.r_[x, 3], np.r_[q["p0"] * np.sqrt(np.maximum(1 - (x / q["a"])**2, 0)), 0], color="#aaaaaa", lw=9, label="ヘルツの理論")
for h, c, m in ((.8, OR, "s-"), (.4, GR, "^-"), (.1, BL, "o-")): ax.plot(z[f"hx{h}"], z[f"hp{h}"], m, color=c, ms=8, lw=2, label=f"要素の幅 {h} mm")
ax.set(xlabel="中心からの距離 [mm]", ylabel="接触圧力 [MPa]", xlim=(0, 3), ylim=(0, 2150)); ax.legend(frameon=False); save(fig, FIG / "04_ヘルツの圧力.png")

# 05 ヘルツ：押し込みと力
d = np.r_[0, z["hload"][:, 0]]; P = np.r_[0, z["hload"][:, 1]]; fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained")
ax.plot(d, P / 1000, color=BL, label="Python"); ax.plot(d[1:], np.array(R["hertz"]["fload"]) / 1000, "+", color=OR, ms=17, mew=2.5, label="FrontISTR"); ax.plot(d, P[1] / d[1] * d / 1000, "--", color=GY, label="はじめの硬さのまま")
ax.set(xlabel="押し込んだ量 [mm]", ylabel="奥行き 1 mm あたりの力 [kN]", xlim=(0, .104), ylim=(0, 6)); ax.legend(frameon=False); save(fig, FIG / "05_押し込みと力.png")

# 06 摩擦：横の力
o = z["fout"]; fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.axhline(300, color=GY, ls=":", lw=2); ax.text(.12, 306, "μ × 押す力 = 300 N", color=GY, va="bottom")
ax.plot(o[:, 0] * 1000, -o[:, 1], color=BL, label="Python"); ax.plot(o[::2, 0] * 1000, -z["ff"][::2, 0], "o", color=OR, ms=9, mfc="w", mew=2.2, label="FrontISTR")
ax.set(xlabel="上面を横に動かした量 [µm]", ylabel="横の力 [N]", xlim=(0, 6.1), ylim=(0, 350)); ax.legend(frameon=False, loc="lower right"); save(fig, FIG / "06_摩擦の力.png")

# 07 底面のくっつき・すべりと、摩擦力の分布
S, i = z["fS"], np.argsort(z["fx"]); xs = z["fx"][i][::2]; ss = np.abs(S[:, i][:, ::2]); from matplotlib.colors import ListedColormap
fig, axs = plt.subplots(2, 1, figsize=(8, 10.6), layout="constrained"); c = np.where(ss == 2, 2, ss)
axs[0].pcolormesh(np.r_[xs - .5, xs[-1] + .5], np.r_[o[:, 0] - .0001, o[-1, 0] + .0001] * 1000, c, cmap=ListedColormap(["w", LB, OR]), vmin=0, vmax=2)
axs[0].set(ylabel="横に動かした量 [µm]", ylim=(0, 6), title="くっつき（青）とすべり（橙）", xlim=(9.5, 30.5))
for k, cc in ((10, GR), (25, BL), (30, OR)):
    q, n = -z["fQ"][k][i], z["fP"][k][i]; axs[1].plot(xs, (q[::2] + q[1::2]) / np.r_[.5, np.ones(19), .5], "o-", color=cc, ms=6, label=f"{o[k, 0]*1000:.0f} µm 動かしたとき")
axs[1].set(xlabel="台の上の位置 [mm]", ylabel="摩擦の応力 [MPa]", xlim=(9.5, 30.5)); axs[1].legend(frameon=False); axs[1].set_ylim(-26, 95); axs[1].axhline(0, color=GY, lw=1); save(fig, FIG / "07_くっつきとすべり.png")

# 08 接線方向のペナルティ
fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(o[:, 0] * 1000, -o[:, 1], color="#aaaaaa", lw=9, label="Python（ペナルティなし）")
for t, cc, l in (("1e6", BL, "1000000"), ("1e4", GR, "10000"), ("1e3", OR, "1000"), ("none", "k", "書かない（既定値）")): ax.plot(o[:, 0] * 1000, -z["tp_" + t], color=cc, label=l)
ax.set(xlabel="上面を横に動かした量 [µm]", ylabel="摩擦力の合計 [N]", xlim=(0, 6.1), ylim=(-8, 560), yticks=range(0, 301, 100)); ax.legend(frameon=False, loc="upper left", fontsize=16); save(fig, FIG / "08_接線ペナルティ.png")

print("すべりの割合", [(round(o[k, 0] * 1000, 1), int(o[k, 3]), round(-o[k, 1], 1)) for k in range(31)]); print("端の圧力", (z["fP"][0][i][::2] * 2 / np.r_[.5, np.ones(19), .5]).round(1))
print("ヘルツ荷重", z["hload"].round(3).tolist(), R["rings"]["close"])
