"""第5部の図。python3 figs.py [章の番号]。棒の絵は、Python の 1 次元の計算の温度に色を付けたもの（ParaView ではない）"""
import sys
from figstyle import *
import numpy as np
from matplotlib.colors import Normalize
F = lambda c, n: ROOT / f"fig/ch0{c}/{n}"; Z = lambda c: np.load(ROOT / f"results/ch0{c}/calc.npz", allow_pickle=True); CM = plt.get_cmap("turbo")
def rods(ax, x, rows, lo, hi, s=None, unit=1e3):
    """rows = [(名前, 温度)]。丸棒を虹色で上から並べる。s は温度計の番号"""
    r = np.linspace(-1, 1, 41); sh = .62 + .38 * np.sqrt(1 - (r * .92)**2); L = x[-1] * unit; n = len(rows)
    for i, (nm, u) in enumerate(rows):
        y = (n - 1 - i) * 1.; c = CM(Normalize(lo, hi)(np.interp(np.linspace(0, x[-1], 400), x, u)))[None, :, :3] * sh[:, None, None]; ax.imshow(c.clip(0, 1), extent=(0, L, y - .23, y + .23), aspect="auto", interpolation="bilinear"); ax.text(0, y + .28, nm, fontsize=18, va="bottom")
    if s is not None:
        for j in s: ax.plot([x[j] * unit] * 2, [-.23, -.42], color="k", lw=3); ax.plot(x[j] * unit, -.47, "o", color=GR, ms=11, mec="k")
    ax.set(xlim=(-.01 * L, 1.01 * L), ylim=(-.6, n - .3), yticks=[]); ax.spines["left"].set_visible(False)
def cbar(fig, ax, lo, hi, label="温度 [℃]"): b = fig.colorbar(plt.cm.ScalarMappable(Normalize(lo, hi), CM), ax=ax, orientation="horizontal", pad=.03, aspect=35, shrink=.9); b.set_label(label)
def two(h=10., r=(1.25, 1)): return plt.subplots(2, 1, figsize=(8, h), layout="constrained", height_ratios=r)

def c1():
    q = Z(1); x = q["x"]; X = x * 1e3
    fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); k = np.linspace(0, 1, 101); ax.plot(k, np.sqrt((1 - k)**2 * 16 + k**2 * 4), color=BL); ax.plot([0, 1], [4, 2], "o", color=GY, ms=12); ax.plot(.8, 1.789, "o", color=OR, ms=15); ax.text(.02, 4.05, "計算だけ", va="bottom"); ax.text(.99, 2.12, "測定だけ", ha="right", va="bottom"); ax.text(.78, 1.35, "K = 0.8 でいちばん小さい", ha="center", color=OR); ax.set(xlabel="重み K（測定をどれだけ信じるか）", ylabel="直した値のばらつき [℃]", ylim=(1, 4.5)); save(fig, F(1, "01_重みとばらつき.png"))
    fig, (a, b) = two(10.5); rods(a, x, [("本当の温度", q["ut"]), ("計算（40 ℃ 一様と思っている）", q["ub"]), ("OI で直した温度", q["ua"])], 20, 75, q["s"]); a.set_xticks([]); cbar(fig, a, 20, 75)
    b.fill_between(X, q["ua"] - q["sa"], q["ua"] + q["sa"], color=LB, label="ばらつきの幅"); b.plot(X, q["ut"], "k", label="本当"); b.plot(X, q["ub"], "--", color=GY, label="計算"); b.plot(X, q["ua"], color=OR, label="OI"); b.plot(X[q["s"]], q["y"], "o", color=GR, ms=12, mec="k", label="測定", zorder=5); b.set(xlabel="棒の左端からの位置 [mm]", ylabel="温度 [℃]"); b.legend(frameon=False, ncols=2, loc="upper left"); b.set_ylim(15, 100); save(fig, F(1, "02_棒をOIで直す.png"))
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(X, q["ut"], "k", label="本当")
    for u, c, l in ((q["u05"], GY, "5 mm：短すぎる"), (q["ua"], OR, "40 mm"), (q["u80"], "#8a4fb0", "80 mm"), (q["u20"], BL, "200 mm：長すぎる")): ax.plot(X, u, color=c, label=l)
    ax.plot(X[q["s"]], q["y"], "o", color=GR, ms=12, mec="k", zorder=5); ax.set(xlabel="棒の左端からの位置 [mm]", ylabel="温度 [℃]", ylim=(0, 100)); ax.legend(frameon=False, ncols=2, loc="upper left"); save(fig, F(1, "03_相関の長さ.png"))
def c2():
    q = Z(2); x, t = q["x"], q["t"]; X = x * 1e3; pf, pa = [13.96, 3.52, 2.52], [3.11, 1.87, 1.54]
    fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); xs, ys = [0], [16.]
    for k in range(3): ax.plot([k, k + 1], [ys[-1], pf[k]], color=BL, label="予報" if k == 0 else None); arrow(ax, (k + 1, pf[k]), (k + 1, pa[k])); xs.append(k + 1); ys.append(pa[k]); ax.text(k + 1.06, pf[k] + .2, f"{pf[k]}", color=BL); ax.text(k + 1.06, pa[k] - .9, f"{pa[k]}", color=OR)
    ax.plot([], [], color=OR, label="解析（測定で直す）"); ax.plot(0, 16, "o", color=BL, ms=11); ax.set(xlabel="刻み", ylabel="分散 [℃²]", xticks=range(4), xlim=(-.1, 3.5), ylim=(0, 17)); ax.legend(frameon=False); save(fig, F(2, "01_分散の上がり下がり.png"))
    s = [10]
    def dr(fig, k): ax = fig.subplots(); rods(ax, x, [("本当の温度", q["U"][k]), ("測定なしの計算", q["free"][k]), ("カルマンフィルタ（温度計 1 本）", q["one"][k])], 20, 80, s); ax.set_xlabel("位置 [mm]"); ax.set_title(f"{int(t[k])} 秒", fontsize=22); cbar(fig, ax, 20, 80)
    gif(F(2, "02_棒の温度.gif"), dr, [0, 3, 6, 12, 18, 24, 30, 45, 60, 90, 120], (8, 6.6), 900, 160)
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
    for v, nm, c in zip(q["av"], q["avn"], (GY, GR, OR, BL)): ax.plot(t, v, color=c, label=str(nm).replace("KF", "カルマン"))
    ax.set(xlabel="時間 [s]", ylabel="棒全体の温度の誤差 [℃]", xlim=(0, 1200), ylim=(0, 21)); ax.legend(frameon=False); save(fig, F(2, "03_誤差の減り方.png"))
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained")
    for k, c in ((0, GY), (12, BL), (30, OR)): ax.plot(X, q["s1"][k], color=c, label=f"{int(t[k])} 秒")
    ax.plot([100, 100], [0, 22], ":", color=GR); ax.text(104, 17, "温度計の位置", color=GR); ax.set(xlabel="位置 [mm]", ylabel="フィルタが言うばらつき [℃]", ylim=(0, 25)); ax.legend(frameon=False, ncols=3, loc="upper center"); save(fig, F(2, "04_ばらつきの分布.png"))
def c3():
    q = Z(3); x, t = q["x"], q["t"]; T = np.linspace(20, 1100, 200); f = lambda T: .8 * 5.670374e-8 * ((T + 273.15)**4 - 293.15**4) / 1e3; g = 4 * .8 * 5.670374e-8 * 1073.15**3 / 1e3
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(T, f(T), color=BL, label="本当の放射"); ax.plot(T, f(800) + g * (T - 800), "--", color=OR, label="800 ℃ で引いた接線"); ax.plot(800, f(800), "o", color=OR, ms=14); ax.set(xlabel="温度 [℃]", ylabel="出ていく熱 [kW/m²]", ylim=(0, 160)); ax.legend(frameon=False); save(fig, F(3, "01_放射と接線.png"))
    def dr(fig, k): ax = fig.subplots(); rods(ax, x, [("本当の温度", q["U"][k]), ("放射を無視したカルマンフィルタ", q["k0"][k]), ("拡張カルマンフィルタ", q["e2"][k])], 20, 700, q["s"]); ax.set_xlabel("位置 [mm]"); ax.set_title(f"{int(t[k])} 秒", fontsize=22); cbar(fig, ax, 20, 700)
    gif(F(3, "02_熱い棒.gif"), dr, [0, 3, 6, 9, 12, 18, 24, 30, 45, 60, 90, 120], (8, 6.6), 900, 160)
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
    for v, nm, c in ((q["fr"], "測定なし", GY), (q["k0"], "放射を無視したカルマン", BL), (q["k1"], "放射を一定の熱伝達率に直す", GR), (q["e2"], "拡張カルマン", OR)): ax.plot(t, np.sqrt(((v - q["U"][:len(v)])**2).mean(1)), color=c, label=nm)
    ax.set(xlabel="時間 [s]", ylabel="棒全体の温度の誤差 [℃]", xlim=(0, 600), ylim=(0, 280)); ax.legend(frameon=False); save(fig, F(3, "03_誤差.png"))
    fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); h = np.exp(q["jo"][:, -1]); s = h * q["js"][:, -1]; tt = np.arange(len(h)) * 5.; ax.fill_between(tt, h - s, h + s, color=LB, label="ばらつきの幅"); ax.plot(tt, h, color=OR, label="推定した値"); ax.axhline(20, color="k", ls="--", label="本当の値 20"); ax.set(xlabel="時間 [s]", ylabel="熱伝達率 [W/(m²K)]", xlim=(0, 1800), ylim=(0, 30)); ax.legend(frameon=False, loc="lower right"); save(fig, F(3, "04_熱伝達率の推定.png"))
def c4():
    q = Z(4); x = q["x"]; X = x * 1e3; r = np.random.default_rng(0)
    fig, axs = plt.subplots(2, 1, figsize=(8, 10), layout="constrained", sharex=True, sharey=True); 
    for ax, E, tt in zip(axs, (q["E0"], q["E1"]), ("はじめ（0 秒）", "測定なしで 300 秒後")): ax.plot(X, E, color=BL, lw=1.2, alpha=.6); ax.plot(X, E.mean(1), color=OR, lw=4, label="30 本の平均"); ax.set(title=tt, ylabel="温度 [℃]"); ax.legend(frameon=False, loc="upper right")
    axs[1].set_xlabel("位置 [mm]"); save(fig, F(4, "01_30本の計算.png"))
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); tb = q["tab"]; k = tb[:, 0] <= 300; ax.plot(tb[k, 0], tb[k, 4], "o-", color=OR, ms=10, label="カルマンフィルタとの差"); ax.set(xlabel="計算の本数", ylabel="300 秒後の温度の差 [℃]", ylim=(0, 7), xlim=(0, 310)); ax.legend(frameon=False); save(fig, F(4, "02_本数と差.png"))
    fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); h = q["h"]; tt = np.arange(len(h)) * 10.; ax.plot(tt, h, color=LB, lw=1); ax.plot(tt, h.mean(1), color=OR, lw=4, label="100 本の平均"); ax.axhline(12, color="k", ls="--", label="本当の値 12"); ax.set(xlabel="時間 [s]", ylabel="熱伝達率 [W/(m²K)]", ylim=(0, 22), xlim=(0, 3600)); ax.legend(frameon=False); save(fig, F(4, "03_熱伝達率の推定.png"))
def c5():
    q = Z(5); x = q["x"]; X = x * 1e3
    fig, axs = plt.subplots(2, 1, figsize=(8, 10), layout="constrained", sharex=True); a, b = axs; a.plot(X, q["ct"], "k", label="本当の相関"); a.plot(X, q["cs"], color=OR, label="10 本から計算した相関"); a.axhline(0, color=GY, lw=1); a.set(ylabel="420 mm の点との相関", ylim=(-1.05, 1.7)); a.legend(frameon=False, loc="upper right"); b.plot(X, q["w"], color=GR, label="局所化の重み（200 mm で 0）"); b.plot(X, q["cs"] * q["w"], color=OR, label="重みを掛けた相関"); b.plot(X, q["ct"], "k--", label="本当の相関"); b.axhline(0, color=GY, lw=1); b.set(xlabel="位置 [mm]", ylabel="相関", ylim=(-1.05, 1.9)); b.legend(frameon=False, loc="upper right"); save(fig, F(5, "01_うその相関と局所化.png"))
    def dr(fig, k): ax = fig.subplots(); rods(ax, x, [("本当の温度", q["U"][k]), ("10 本、局所化なし", q["no"][k]), ("10 本、局所化あり（200 mm）", q["lo"][k])], 20, 80, q["s"]); ax.set_xlabel("位置 [mm]"); ax.set_title(f"{int(q['t'][k])} 秒", fontsize=22); cbar(fig, ax, 20, 80)
    gif(F(5, "02_長い棒.gif"), dr, [0, 3, 6, 12, 18, 30, 60], (8, 6.6), 1100, 160)
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); t = q["t"]
    for k, nm, c in (("fr", "測定なし", GY), ("e_10", "10 本、局所化なし", BL), ("e_c0.2", "10 本、局所化 200 mm", OR), ("e_KF", "カルマンフィルタ", "k")): ax.plot(t, q[k], color=c, label=nm)
    ax.set(xlabel="時間 [s]", ylabel="棒全体の温度の誤差 [℃]", xlim=(0, 600), ylim=(0, 22)); ax.legend(frameon=False); save(fig, F(5, "03_誤差.png"))
    fig, ax = plt.subplots(figsize=(8, 5.6), layout="constrained"); cs = [.05, .1, .2, .3, .5, .8]; ax.plot(np.array(cs) * 1e3, [q[f"e_c{c}"][30] for c in cs], "o-", color=OR, ms=11, label="10 本、局所化あり"); ax.axhline(q["e_10"][30], color=BL, ls="--", label="10 本、局所化なし"); ax.axhline(q["e_KF"][30], color="k", ls=":", label="カルマンフィルタ"); ax.set(xlabel="影響を 0 にする距離 [mm]", ylabel="300 秒の誤差 [℃]", ylim=(0, 5.4), xlim=(0, 850)); ax.legend(frameon=False, loc="upper right"); save(fig, F(5, "04_局所化の距離.png"))
def c6():
    q = Z(6); u = np.linspace(55, 70, 200); J = lambda u: (u - 60)**2 / 32 + (66 - u)**2 / 8; h = [60, 63, 64.125, 64.547, 64.705]
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); ax.plot(u, (u - 60)**2 / 32, "--", color=BL, label="計算から離れた罰"); ax.plot(u, (66 - u)**2 / 8, "--", color=GR, label="測定から離れた罰"); ax.plot(u, J(u), color="k", label="合計 J"); ax.plot(h, [J(v) for v in h], "o-", color=OR, ms=11, label="傾きを下る"); ax.set(xlabel="温度 [℃]", ylabel="評価関数 J", ylim=(0, 9), xlim=(56, 70)); ax.legend(frameon=False, loc="upper center"); save(fig, F(6, "01_評価関数を下る.png"))
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(np.arange(len(q["e1"]))[:31], q["e1"][:31], "o-", color=BL, label="温度をそのまま動かす"); ax.plot(np.arange(len(q["e2"])), q["e2"], "o-", color=OR, label="変数を置きかえる"); ax.set(xlabel="くり返しの回数", ylabel="OI の答えとの差 [℃]", ylim=(0, 10.5), xlim=(-.5, 30)); ax.legend(frameon=False, loc="center right"); save(fig, F(6, "02_くり返しの速さ.png"))
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); T = q["T"]; ax.plot(T, q["J"], "k", label="本当の評価関数"); ax.plot(T, q["J1"], "--", color=BL, label="400 ℃ で直線に直したもの"); ax.plot(q["a1"], np.interp(q["a1"], T, q["J1"]), "s", color=BL, ms=13, label="その最小の点"); ax.plot(697.5, np.interp(697.5, T, q["J"]), "o", color=OR, ms=14, label="本当の最小の点"); ax.set(xlabel="温度 [℃]", ylabel="評価関数 J", ylim=(0, 100), xlim=(350, 1150)); fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncols=1, frameon=False); save(fig, F(6, "03_放射温度計.png"))
def c7():
    q = Z(7); x = q["x"]; X = x * 1e3; s = q["s"]; h = q["h"]; ub, ut, ua = q["ub"], q["ut"], q["ua"]
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); t = np.arange(3); a = .8
    ax.plot(t, 20 + 40 * a**t, "o--", color=GY, ms=10, label="はじめの予想から計算"); ax.plot(t, 20 + 55.95 * a**t, "o-", color=OR, ms=10, label="4DVar の答え"); ax.plot([1, 2], [64, 57], "D", color=GR, ms=14, mec="k", label="測定", zorder=5)
    for k, y in ((1, 64), (2, 57)): ax.plot([k + .03] * 2, [20 + 40 * a**k, y], ":", color=BL)
    ax.text(1.07, 57, "ずれ 12", color=BL); ax.text(1.72, 50, "ずれ 11.4", color=BL); ax.set(xlabel="刻み", ylabel="温度 [℃]", xticks=[0, 1, 2], xlim=(-.1, 2.2), ylim=(40, 88)); ax.legend(frameon=False, loc="upper right"); save(fig, F(7, "01_手計算の例.png"))
    def dr(fig, k): u, J = (ub, float(q["J0"])) if k < 0 else (h[k], float(q["Ja"][k])); ax = fig.subplots(); rods(ax, x, [("本当の、はじめの温度", ut), (f"4DVar：{k + 1} 回直した、はじめの温度", u)], 20, 100, s); ax.set_xlabel("位置 [mm]"); ax.set_title(f"評価関数 J = {J:.0f}", fontsize=22); cbar(fig, ax, 20, 100)
    gif(F(7, "02_くり返しで近づく.gif"), dr, [-1, 0, 1, 2, 4, 9, 19, len(h) - 1], (8, 5.4), 1200, 160)
    fig, ax = plt.subplots(figsize=(8, 6), layout="constrained"); ax.fill_between(X, ua - q["sa"], ua + q["sa"], color=LB, label="ばらつきの幅（±1 倍）"); ax.plot(X, ut, "k", label="本当"); ax.plot(X, ub, "--", color=GY, label="はじめの予想"); ax.plot(X, ua, color=OR, label="4DVar"); [ax.plot([X[j]] * 2, [-15, 100], ":", color=GR, lw=2, label="温度計の位置" if j == s[0] else None) for j in s]; ax.set(xlabel="位置 [mm]", ylabel="0 秒の温度 [℃]", ylim=(-15, 130)); ax.legend(frameon=False, ncols=2, loc="upper left"); save(fig, F(7, "03_はじめの温度.png"))
    fig, ax = plt.subplots(figsize=(8, 5.8), layout="constrained"); ax.plot(q["lt"], q["av"], "o-", color=OR, ms=11, label="4DVar"); ax.axhline(20, color=GY, ls="--", label="測定なし"); ax.set(xlabel="測定を始めた時刻 [s]", ylabel="0 秒の温度の誤差 [℃]", ylim=(0, 24), xlim=(0, 1250)); ax.legend(frameon=False, loc="lower right"); save(fig, F(7, "04_測定が遅いと戻れない.png"))
    fig, (a, b) = two(10.5); rods(a, x, [("本当の、はじめの温度", q["utr"]), ("4DVar（放射あり）", q["uar"]), ("4DVar（放射を忘れたモデル）", q["ul"])], 20, 800, s); a.set_xticks([]); cbar(fig, a, 20, 800); b.plot(X, q["utr"], "k", label="本当"); b.plot(X, q["ubr"], "--", color=GY, label="はじめの予想"); b.plot(X, q["uar"], color=OR, label="放射あり"); b.plot(X, q["ul"], color=BL, label="放射なし"); b.set(xlabel="位置 [mm]", ylabel="0 秒の温度 [℃]", ylim=(-400, 1300)); b.legend(frameon=False, ncols=2, loc="upper left"); save(fig, F(7, "05_放射のある棒.png"))
def c8():
    q = Z(8); fig, axs = plt.subplots(2, 1, figsize=(8, 11), layout="constrained"); nm = [str(n).replace("KF", "KF") for n in q["names"]]; y = np.arange(len(nm))[::-1]
    for ax, i, tt in zip(axs, (0, 30), ("0 秒（はじめ）の温度の誤差", "300 秒の温度の誤差")):
        v = q["e"][:, i]; ax.barh(y, v, color=[GY] + [BL] * (len(nm) - 2) + [OR]); [ax.text(a + .15, b, f"{a:.1f}", va="center") for a, b in zip(v, y)]; ax.set(title=tt, yticks=y, yticklabels=nm, xlim=(0, max(v) * 1.18), xlabel="誤差 [℃]")
    save(fig, F(8, "01_方法の比較.png"))
for c in (sys.argv[1:] or "12345678"): globals()[f"c{c}"](); print("章", c)
