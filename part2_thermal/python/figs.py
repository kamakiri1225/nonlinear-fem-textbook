"""グラフを描く。先に chNN_01_calc.py を流しておく。  python3 figs.py [章の番号 ...]"""
import sys
from figstyle import *
import numpy as np
from common import load
R_ = "#b3261e"


def out(fig, ch, name):
    save(fig, ROOT / f"fig/ch{ch:02d}/{name}.png")


def one(w=9, h=5.4):
    return plt.subplots(figsize=(w, h), layout="constrained")


def ch1():
    d = load("ch01"); fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), layout="constrained", sharey=True)
    for ax, x, T, L, cs, ls, tt in ((axs[0], d["x1"], d["T1"], (150, 50), ("#e3e3e3", "#fff0b8"), ("コンクリート", "断熱材"), "外側に断熱材"), (axs[1], d["x2"], d["T2"], (50, 150), ("#fff0b8", "#e3e3e3"), ("断熱材", "コンクリート"), "内側に断熱材")):
        a = 0
        for l, c, s in zip(L, cs, ls):
            ax.axvspan(a, a + l, color=c, lw=0); ax.text(a + l / 2, 22.2, s, ha="center", fontsize=17); a += l
        ax.plot([-40, -8], [20, 20], color=GY); ax.plot([208, 240], [0, 0], color=GY); ax.plot([-8, *x * 1e3, 208], [20, *T, 0], "-", color=OR, lw=4)
        i = L[0]; v = np.interp(i, x * 1e3, T); ax.plot(i, v, "o", ms=11, color=BL); ax.annotate(f"境目 {v:.1f} ℃", (i, v), (i + (-105 if L[0] > 100 else 25), v - 5 if L[0] > 100 else v + 5), color=BL, arrowprops=dict(arrowstyle="-", color=BL))
        ax.set(title=tt, xlabel="室内側の面からの位置 [mm]", xlim=(-40, 240), ylim=(-2, 24.5))
    axs[0].set_ylabel("温度 [℃]"); out(fig, 1, "01_壁の温度")
    fig, ax = one(); x = d["xf"] * 1e3
    for k, c, s in (("alumi", BL, "アルミ"), ("steel", OR, "鋼")):
        ax.plot(x, d[k + "_th"], color=c, label=s + "（理論）"); ax.plot(x[::3], d[k][::3], "o", ms=9, color=c, mfc="w", mew=2.5, label=s + "（有限要素 1 次元）")
    ax.plot(d["xl"][::6] * 1e3, d["Tl"][::6], "x", ms=10, mew=3, color="k", label="鋼（FrontISTR 立体）"); ax.axhline(20, color=GY, lw=1.5, ls="--"); ax.text(4, 21.5, "空気 20 ℃", fontsize=16, color=GY)
    ax.set(xlabel="根元からの距離 [mm]", ylabel="温度 [℃]", ylim=(15, 102)); ax.legend(frameon=False); out(fig, 1, "02_棒の温度")


def ch2():
    d = load("ch02"); fig, ax = one(); c = d["conv"]; ax.plot(c[:, 0], c[:, 2], "o-", color=BL, ms=11)
    for h, n, T in c: ax.annotate(f"{T:.2f}", (h, T), (0, -26) if h == 1 else (0, 12), textcoords="offset points", ha="center", fontsize=16)
    ax.set(xlabel="要素の大きさの上限 [mm]", ylabel="いちばん高い温度 [℃]", xlim=(-.4, 8.8), ylim=(68.2, 68.5)); out(fig, 2, "02_要素の大きさ")
    fig, ax = one(); x = d["xb"] * 1e3; ax.axvspan(-10, 10, color="#f9d8bf", lw=0); ax.text(0, 64.8, "発熱する部品", ha="center", fontsize=17, color=OR); ax.plot(np.r_[-x[::-1], x], np.r_[d["Tb"][::-1], d["Tb"]], color=BL, lw=4); ax.set(xlabel="中央からの位置 [mm]", ylabel="裏面の温度 [℃]", ylim=(64.5, 68.7)); out(fig, 2, "03_裏面の温度")


def ch3():
    d = load("ch03"); fig, axs = plt.subplots(1, 2, figsize=(12, 5.8), layout="constrained", sharey=True); xs = np.r_[-d["xs"][::-1], d["xs"]] * 1e3; cm = plt.cm.viridis(np.linspace(0, .85, len(d["ts"])))
    for ax, k, tt, f in ((axs[0], "p50", "空気で冷やす（h = 50）", 100), (axs[1], "p5000", "水で冷やす（h = 5000）", 1)):
        for j, t in enumerate(d["ts"]):
            v = d[k][:, j] if t else np.full(len(d["xs"]), 100.); ax.plot(xs, np.r_[v[::-1], v], color=cm[j]); ax.text(20.6, v[-1], f"{t * f:.0f} s", color=cm[j], va="center", fontsize=16)
        ax.set(title=tt, xlabel="中心からの位置 [mm]", xlim=(-20, 27), xticks=(-20, -10, 0, 10, 20), ylim=(15, 104))
    axs[0].set_ylabel("温度 [℃]"); out(fig, 3, "01_温度の分布")
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), layout="constrained")
    for ax, k, tt, y in ((axs[0], "ex_ok", "刻みが限界の 0.95 倍", (15, 104)), (axs[1], "ex_ng", "刻みが限界の 1.03 倍", (-300, 400))):
        v = d[k]; ax.plot(v[:, 0], v[:, 2], color=OR, lw=2.5 if k == "ex_ok" else 1.5, label="表面"); ax.plot(d["tt"], d["e5000"][1], "--", color="k", lw=2, label="表面の理論"); ax.set(title=tt, xlabel="時間 [s]", ylabel="表面の温度 [℃]", ylim=y, xlim=(0, 10)); ax.legend(frameon=False, loc="upper right" if k == "ex_ok" else "upper left")
    out(fig, 3, "02_陽解法の限界")
    fig, ax = one(); ax.plot(d["tt"], d["e5000"][1], color="k", lw=2.5, label="理論")
    for k, c, s in (("cn2", OR, "クランク・ニコルソン"), ("be2", BL, "後退オイラー")): ax.plot(d[k][:, 0], d[k][:, 2], "o-", color=c, ms=8, lw=2, label=s)
    ax.set(xlabel="時間 [s]", ylabel="表面の温度 [℃]", xlim=(0, 20), ylim=(35, 102)); ax.legend(frameon=False, title="時間刻み 2 s"); out(fig, 3, "03_時間刻み2秒")
    fig, ax = one(); e = d["err"][1:]
    for j, c, s in ((1, BL, "後退オイラー"), (2, OR, "クランク・ニコルソン")): ax.plot(e[:, 0], e[:, j], "o-", ms=10, color=c, label=s)
    ax.set(xlabel="時間刻み [s]", ylabel="10 s の中心の誤差 [℃]", xlim=(0, 2.1), ylim=(0, .37)); ax.legend(frameon=False); out(fig, 3, "04_刻みと誤差")


def ch4():
    d = load("ch04"); fig, ax = one(); ax.plot(d["hrT"], d["hr"], color=R_, lw=4, label="放射（ε = 0.8）"); ax.axhline(10, color=BL, lw=4, label="自然対流の目安 10"); ax.set(xlabel="表面の温度 [℃]", ylabel="熱伝達率 [W/(m²·K)]", xlim=(0, 800), ylim=(0, 80)); ax.legend(frameon=False); out(fig, 4, "01_放射の熱伝達率")
    fig, ax = one(); n = d["newton"][:7]; ax.plot(range(len(n)), n, "o-", color=BL, ms=11)
    for i, v in enumerate(n): ax.annotate(f"{v:.1f}", (i, v), (14, -6) if i == 0 else (12, 12), textcoords="offset points", ha="left" if i in (0, 1, 2) else "center", fontsize=16)
    ax.set(xlabel="くり返しの回数", ylabel="板の温度 [℃]", ylim=(0, 780)); out(fig, 4, "02_ニュートン法")
    fig, ax = one(); t = d["tt"] / 60
    for k, c, s in (("conv", BL, "対流だけ"), ("rad", R_, "放射だけ"), ("both", "k", "両方")): ax.plot(t, d[k], color=c, label=s)
    ax.plot(d["t3"][::24] / 60, d["mean"][::24], "o", ms=9, mfc="w", mew=2.5, color=OR, label="立体の有限要素（平均）"); ax.axhline(100, color=GY, lw=1.5, ls="--"); ax.set(xlabel="時間 [分]", ylabel="板の温度 [℃]", xlim=(0, 70), ylim=(0, 820)); ax.legend(frameon=False); out(fig, 4, "03_冷え方")


def ch5():
    d = load("ch05"); fig, axs = plt.subplots(1, 2, figsize=(12, 5.8), layout="constrained", sharey=True)
    for ax, k, tt, f in ((axs[0], "lin", "まっすぐな勾配", lambda y: 100 * y), (axs[1], "quad", "曲がった勾配（2 乗）", lambda y: 100 * y**2)):
        y, s, th = d[k]; ys = np.linspace(0, .02, 60); ax.plot(-2.05 * 12 * (100 * ((ys / .02)**2 - ys / .02 + 1 / 6)) / 10 if k == "quad" else 0 * ys, ys * 1e3, color=BL, label="理論"); ax.plot(s / 1e6, y * 1e3, "o", ms=11, mfc="w", mew=2.5, color=OR, label="有限要素"); ax.axvline(0, color=GY, lw=1); ax.set(title=tt, xlabel="長手方向の応力 [MPa]", xlim=(-48, 28), ylim=(0, 20))
    axs[0].set_ylabel("下の面からの高さ [mm]"); axs[0].legend(frameon=False, loc="center left"); out(fig, 5, "01_温度勾配と応力")
    fig, ax = one(); ax.axhspan(0, 1, color="#fbe3d3", lw=0); ax.axhspan(1, 2, color="#dbe9f6", lw=0); z, s, h = d["bz"] * 1e3, d["bs"] / 1e6, d["bt"] / 1e6
    for a, c in ((z < 1, OR), (z > 1, BL)): e = np.polyfit(z[a], h[a], 1); zz = np.array([0, 1]) + (z[a][0] > 1); ax.plot(np.polyval(e, zz), zz, color=c); ax.plot(s[a], z[a], "o", color=c, ms=11, mfc="w", mew=2.5)
    ax.plot([], [], color="k", label="板の式"); ax.plot([], [], "o", color="k", mfc="w", mew=2.5, ms=11, label="有限要素"); ax.legend(frameon=False, loc="lower right")
    ax.axvline(0, color=GY, lw=1); ax.text(-68, .12, "アルミ", color=OR); ax.text(60, 1.8, "鋼", color=BL); ax.set(xlabel="長手方向の応力 [MPa]", ylabel="下の面からの高さ [mm]", ylim=(0, 2)); out(fig, 5, "02_バイメタルの応力")


def ch6():
    d = load("ch06"); t = d["t"]; fig, axs = plt.subplots(2, 1, figsize=(9, 9), layout="constrained", sharex=True)
    axs[0].plot(t, d["Tin"], color=R_, label="内面"); axs[0].plot(t, d["Tout"], color=BL, label="外面"); axs[0].set(ylabel="温度 [℃]", ylim=(0, 310)); axs[0].legend(frameon=False)
    axs[1].plot(t, d["H"][:, 0], color=R_, label="内面"); axs[1].plot(t, d["H"][:, 1], color=BL, label="外面"); axs[1].axhline(0, color=GY, lw=1); i = int(d["ip"]); axs[1].plot(t[i], d["H"][i, 0], "o", ms=12, color=R_); axs[1].annotate(f"{t[i]:.1f} s で {d['H'][i, 0]:.0f} MPa", (t[i], d["H"][i, 0]), (22, -375), color=R_)
    axs[1].set(xlabel="熱い流体を流してからの時間 [s]", ylabel="周方向の応力 [MPa]", xlim=(0, 120), ylim=(-430, 200)); axs[1].legend(frameon=False, loc="lower right"); out(fig, 6, "01_温度と応力の時間変化")
    fig, axs = plt.subplots(1, 2, figsize=(12, 6.2), layout="constrained"); cm = plt.cm.viridis(np.linspace(0, .85, 5))
    for k, c in zip((2, 6, i, 60, 240), cm):
        r, T, s = d[f"p{k}"]; axs[0].plot(r * 1e3, T, color=c, label=f"{k * .5:.1f} s"); axs[1].plot(r * 1e3, s, color=c)
    axs[1].axhline(0, color=GY, lw=1); axs[0].set(xlabel="半径 [mm]", ylabel="温度 [℃]", xlim=(50, 80)); axs[1].set(xlabel="半径 [mm]", ylabel="周方向の応力 [MPa]", xlim=(50, 80)); fig.legend(loc="outside upper center", ncols=5, frameon=False); out(fig, 6, "02_半径方向の分布")
    fig, ax = one(); r = d["ramp"]; ax.plot(r[:, 0], -r[:, 1], "o-", ms=11, color=BL); ax.set(xlabel="300 ℃ まで上げるのにかける時間 [s]", ylabel="内面の圧縮応力の最大 [MPa]", xlim=(0, 310), ylim=(0, 420)); out(fig, 6, "03_昇温時間と応力")


def ch7():
    d = load("ch07"); t = d["tw"]; fig, axs = plt.subplots(1, 2, figsize=(12, 5.8), layout="constrained", sharey=True)
    for ax, k, tt in ((axs[0], "dw", "主軸 100 W を 8 時間"), (axs[1], "dr", "室温を 20→28→20 ℃")):
        ax.axvspan(0, 8 if k == "dw" else 7, color="#f6efe6", lw=0); ax.plot(t, d[k][:, 0], color=BL, label="前後（− が前）"); ax.plot(t, d[k][:, 1], color=OR, label="上下（− が下）"); ax.axhline(0, color=GY, lw=1); ax.set(title=tt, xlabel="時間 [h]", xlim=(0, 16), xticks=range(0, 17, 4))
    axs[0].set_ylabel("主軸の先の動き [µm]"); axs[1].legend(frameon=False, loc="lower right"); out(fig, 7, "01_暖機と室温")
    fig, axs = plt.subplots(3, 1, figsize=(9, 11.5), layout="constrained", sharex=True)
    for ax, k, tt, o in ((axs[0], "warm", "暖機（橙も青も係数に使用）", "dw"), (axs[1], "room", "室温の変化（青だけ係数に使用）", "dr"), (axs[2], "mix", "発熱と室温が混ざる（使っていない条件）", "dm")):
        ax.plot(t, d[o][:, 1], color=GY, lw=2, label="補正なし"); ax.plot(t, d["c0_" + k], color=OR, label="センサー 1 点・暖機だけ"); ax.plot(t, d["c2_" + k], color=BL, label="センサー 5 点・暖機と室温"); ax.axhline(0, color="k", lw=.8); ax.set(title=tt, ylabel="上下の誤差 [µm]", xlim=(0, 16), ylim=(-25, 18))
    axs[2].set_xlabel("時間 [h]"); fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncols=2, frameon=False); out(fig, 7, "02_温度センサーで補正")
    e = np.load(ROOT / "results/ch07/calc_02.npz"); Zm, cc = e["Zmix"], e["coef"][2]; co = (OR, "#8a5ab5", GR, "#00838f", GY); nm = ("主軸", "主軸頭", "コラム前", "コラム後ろ", "ベッド"); fig, axs = plt.subplots(3, 1, figsize=(9.6, 13), layout="constrained", sharex=True)
    for i in range(5): axs[0].plot(t, Zm[:, i], color=co[i], label=nm[i]); axs[1].plot(t, Zm[:, i] * cc[i], color=co[i])
    axs[1].plot(t, Zm @ cc, color="k", lw=4, label="5 つの合計 ＝ 予想"); axs[2].plot(t, e["D_mix"], color=GY, label="本当の動き"); axs[2].plot(t, Zm @ cc, "--", color="k", label="予想"); axs[2].plot(t, e["D_mix"] - Zm @ cc, color=BL, label="補正のあとに残る動き")
    axs[0].set(title="① センサーの温度の上がり", ylabel="[℃]", ylim=(-1, 21)); axs[1].set(title="② 係数を掛けて、足す", ylabel="[µm]", ylim=(-29, 15)); axs[2].set(title="③ 予想の分だけ、逆に動かす", ylabel="[µm]", ylim=(-21, 15), xlabel="時間 [h]", xlim=(0, 16), xticks=range(0, 17, 4))
    axs[0].legend(frameon=False, ncols=3, loc="upper center"); axs[1].legend(frameon=False, loc="upper right"); axs[2].legend(frameon=False, ncols=2, loc="upper center"); [a.axhline(0, color="k", lw=.8) for a in axs]; out(fig, 7, "06_補正の計算過程")
    fig, ax = one(9, 5.6); n = ["ベッド", "コラム", "主軸頭", "主軸"]; y = np.arange(4); a, b = [.2, -4.2, -13.7, -2.8], [.6, 16.6, -4.9, -31.6]
    ax.barh(y + .2, a, .38, color=BL, label="前後（− が前）"); ax.barh(y - .2, b, .38, color=OR, label="上下（− が下）"); ax.axvline(0, color="k", lw=1)
    for i in range(4):
        for v, o in ((a[i], .2), (b[i], -.2)): ax.text(v + (.6 if v >= 0 else -.6), y[i] + o, f"{v:+.1f}", va="center", ha="left" if v >= 0 else "right", fontsize=16)
    ax.set(yticks=y, yticklabels=n, xlabel="主軸の先を動かす量 [µm]", xlim=(-39, 24)); ax.legend(frameon=False, loc="lower left"); out(fig, 7, "03_部品ごとの寄与")
    fig, ax = one(11, 6.4); w = d["where"][::-1]; n = [s.replace("（", "\n（") for s in d["wname"][::-1]]; y = np.arange(len(w)); ax.barh(y + .2, w[:, 0], .38, color=BL, label="前後（− が前）"); ax.barh(y - .2, w[:, 1], .38, color=OR, label="上下（− が下）"); ax.axvline(0, color="k", lw=1)
    for i in range(len(w)):
        for v, o in ((w[i, 0], .2), (w[i, 1], -.2)): ax.text(v + (.3 if v >= 0 else -.3), y[i] + o, f"{v:+.1f}", va="center", ha="left" if v >= 0 else "right", fontsize=16)
    ax.set(yticks=y, xlabel="50 W で主軸の先が動く量 [µm]", xlim=(w.min() * 1.2 - 1, w.max() * 1.2 + 1)); ax.set_yticklabels(n, fontsize=15); ax.legend(frameon=False, loc="best"); out(fig, 7, "05_発熱の場所と動き")


for c in sys.argv[1:] or "1234567":
    globals()["ch" + c]()
