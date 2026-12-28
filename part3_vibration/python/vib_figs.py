"""1・2・4・5・6 章のグラフ。先に chNN_01_calc.py を流す。  python3 vib_figs.py [章]"""
import sys
from figstyle import *
import numpy as np
RD = "#b5271d"; load = lambda ch: np.load(ROOT / f"results/ch{ch:02d}/calc.npz", allow_pickle=True)
def fg(ch, name, *a, **k):
    fig, ax = plt.subplots(*a, layout="constrained", **k); return fig, ax, ROOT / f"fig/ch{ch:02d}/{name}.png"
def c1():
    d = load(1); fig, ax, p = fg(1, "01_時間で解く", figsize=(8.6, 5)); s = d["tt"] * 1e3
    ax.plot(s, d["eu"] * 1e3, color=OR, label="前へ進むだけの方法（オイラー法）"); ax.plot(s, d["ex"] * 1e3, color="k", label="理論"); ax.plot(s[::4], d["nm"][::4] * 1e3, "o", color=BL, ms=7, mfc="w", mew=2.2, label="ニューマーク β 法")
    ax.set(xlabel="時間 [ms]", ylabel="おもりの変位 [mm]", ylim=(-62, 105), xlim=(0, s[-1])); ax.legend(loc="upper left", frameon=False); ax.annotate("約 55 mm", (s[-1], d["eu"][-1] * 1e3), xytext=(s[-1] * .72, 51), fontsize=19, color=OR); save(fig, p)
    fig, ax, p = fg(1, "02_減衰を読む", figsize=(8.6, 5)); s = d["td"]; k = d["pk"][:16]; ax.plot(s, d["d"] * 1e3, color=BL, lw=2); ax.plot(s, 5 * np.exp(-.02 * 2 * np.pi / d["T"] * s), "--", color=GY, lw=2, label="山を結ぶ曲線"); ax.plot(s[k], d["d"][k] * 1e3, "o", color=OR, ms=8)
    ax.set(xlabel="時間 [s]", ylabel="おもりの変位 [mm]", xlim=(0, s[k[-1]] * 1.02), ylim=(-5.5, 6.6))
    for n in (0, 5, 10): ax.annotate(f"{n} 回目 {d['d'][k[n]] * 1e3:.2f}", (s[k[n]], d["d"][k[n]] * 1e3), (s[k[n]] + .03, d["d"][k[n]] * 1e3 + .7), fontsize=17, color=OR)
    save(fig, p)
    fig, ax, p = fg(1, "03_床の揺れの伝わり方", figsize=(8.6, 5.2)); r = d["r"]
    ax.axvspan(np.sqrt(2), 5, color="#e3f1e8"); ax.axhline(1, color=GY, lw=1.5)
    for z, t, c in zip((.02, .1, .3), d["tr"], (BL, OR, GR)): ax.plot(r, t, color=c, label=f"減衰比 {z * 100:.0f} %")
    ax.set(xlabel="床の振動数 ÷ 固有振動数", ylabel="機械の揺れ ÷ 床の揺れ", xlim=(0, 5), ylim=(0, 6)); ax.text(3.2, 1.5, "床より小さく揺れる", fontsize=19, color=GR, ha="center"); ax.legend(frameon=False, loc="upper right"); save(fig, p)
def c2():
    d = load(2); fig, ax, p = fg(2, "01_モードの足し算", 4, 1, figsize=(8.6, 9), sharex=True); t = d["tt"] * 1e3
    for a, y, n, c in zip(ax, [*d["parts"], d["parts"].sum(0)], ("1 次の分", "2 次の分", "3 次の分", "足したもの（上の床の動き）"), (BL, OR, GR, "k")): a.plot(t, y * 1e3, color=c, lw=2.4); a.set(ylim=(-6.5, 9.5), xlim=(0, 400)); a.text(8, 6.6, n, fontsize=19, color=c)
    ax[-1].set_xlabel("時間 [ms]"); fig.supylabel("変位 [mm]", fontsize=19); save(fig, p)
    fig, ax, p = fg(2, "02_動吸振器", figsize=(8.6, 5.4))
    for i, n, c, l in ((0, "なし", GY, "-"), (2, "付けたが、減衰がほとんどない", OR, "-"), (1, "付けて、減衰も合わせた", BL, "-")): ax.plot(d["fq"], abs(d[f"R{i}"]) * 1e6, l, color=c, label=n)
    ax.set(xlim=(8, 16), ylim=(0, 1130), xlabel="力の振動数 [Hz]", ylabel="上の床の揺れ [µm/N]"); ax.text(12, 1035, "最大 1045", fontsize=18, color=GY); ax.text(9, 90, "最大 65", fontsize=18, color=BL, ha="center"); fig.legend(frameon=False, loc="outside upper center", title="動吸振器", title_fontsize=17); save(fig, p)
    fig, ax, p = fg(2, "03_おもりの数", figsize=(8.6, 5)); c = d["conv"]
    for i, k in enumerate((BL, OR, GR)): ax.axhline(d["th"][i], color=k, lw=1.5, ls="--"); ax.plot(c[:, 0], c[:, i + 1], "o-", color=k, label=f"{i + 1} 次")
    ax.set(xlabel="おもりの数", ylabel="固有振動数 [Hz]", xlim=(0, 51), ylim=(0, 7600)); ax.text(33, 6700, "点線は理論", fontsize=17, color=GY); ax.legend(frameon=False, ncols=3, loc="upper left"); save(fig, p)
def c4():
    d = load(4); fig, ax, p = fg(4, "01_たたいた波形", 2, 1, figsize=(8.6, 6.6)); t = (d["T"] - .01) * 1e3
    ax[0].plot(t, d["F"], "o-", color=OR, lw=2.4, ms=8); ax[0].set(xlim=(-.3, 1), ylabel="力 [N]", xlabel="時間 [ms]", title="ハンマーの力（0.2 ms ほどの短い力）"); ax[1].plot(t, d["a"], color=BL, lw=1); ax[1].set(xlim=(-10, 400), ylabel="加速度 [m/s²]", xlabel="時間 [ms]", title="角に付けた加速度計"); save(fig, p)
    fig, ax, p = fg(4, "02_周波数応答とコヒーレンス", 2, 1, figsize=(8.6, 7), sharex=True, gridspec_kw=dict(height_ratios=[2, 1])); m = (d["fr"] > 300) & (d["fr"] < 3000); i = 0
    ax[0].plot(d["fr"][m], abs(d["H"][i][m]), color=BL, lw=1.8); ax[0].set(ylabel="加速度 ÷ 力 [m/s²/N]", ylim=(0, None)); ax[1].plot(d["fr"][m], d["Co"][i][m], color=GR, lw=1.2); ax[1].set(ylim=(0, 1.08), xlabel="振動数 [Hz]", ylabel="コヒーレンス", xlim=(300, 3000)); save(fig, p)
    lab = [f"{v:.0f}" for v in d["fm"]]
    for name, M, n in (("03_MAC", d["mac"], "20 点で比べる"), ("03_2_MAC_角の4点", d["mac4"], "角の 4 点だけで比べる")):
        fig, a, p = fg(4, name, figsize=(8.6, 5.8)); a.imshow(M, cmap="Blues", vmin=0, vmax=1.15, aspect="auto"); a.set(title=n, xticks=range(8), xticklabels=range(1, 9), yticks=range(len(lab)), yticklabels=lab, xlabel="計算のモードの番号"); a.spines[:].set_visible(False)
        for (r, c), v in np.ndenumerate(M):
            if v >= .1: a.text(c, r, f"{v:.2f}", ha="center", va="center", fontsize=14.5, color="w" if v > .6 else "k")
        a.set_ylabel("試験で見つけた山 [Hz]"); save(fig, p)
    x = np.arange(len(lab)); fc = d["f"][d["pair"]]; bars = ((fc, GY, "直す前"), (d["fo"], OR, "ヤング率だけ直す"), (d["fu"][d["pair"]], BL, "取り付け金具も入れる（ほぼ 0）"))
    for name, m in (("04_モデルを直す", 2), ("04_2_金具も入れる", 3)):                                  # 1 枚目は、金具を入れた結果を見せない
        fig, ax, p = fg(4, name, figsize=(8.6, 5))
        for k, (v, c, n) in enumerate(bars[:m]): ax.bar(x + (k - (m - 1) / 2) * .27, (v / d["fm"] - 1) * 100, .26, color=c, label=n)
        ax.axhline(0, color="k", lw=1.2); ax.set(xticks=x, xticklabels=lab, xlabel="試験の固有振動数 [Hz]", ylabel="計算と試験の差 [%]", ylim=(-2, 7.8)); ax.legend(frameon=False, loc="upper right"); save(fig, p)
def c5():
    d = load(5); f = d["fq"]; fig, ax, p = fg(5, "01_主軸の先の動きやすさ", figsize=(8.6, 5.2))
    for g, n, c in zip(d["G"], ("左右 x", "前後 y", "上下 z"), (BL, OR, GR)): ax.plot(f, abs(g) * 1e9, color=c, label=n)
    ax.set(xlim=(20, 700), ylim=(0, 24), xlabel="力の振動数 [Hz]", ylabel="変位 ÷ 力 [nm/N]"); ax.legend(frameon=False); save(fig, p)
    fig, ax, p = fg(5, "02_モードごとの分", figsize=(8.6, 5.2)); ax.plot(f, abs(d["G"][1]) * 1e9, color="k", label="全部を足したもの")
    for i, c in ((0, BL), (3, OR), (5, GR)): ax.plot(f, abs(d["each"][i]) * 1e9, color=c, lw=2.2, label=f"{i + 1} 次（{d['f'][i]:.0f} Hz）だけ")
    ax.set(xlim=(20, 700), ylim=(0, 19), xlabel="力の振動数 [Hz]", ylabel="前後の変位 ÷ 力 [nm/N]"); ax.legend(frameon=False); save(fig, p)
    fig, ax, p = fg(5, "03_設計の変更", 1, 2, figsize=(11, 5.4), sharey=True); t = d["tab"]; y = np.arange(len(t))[::-1]
    for a, j, n in ((ax[0], 0, "静剛性"), (ax[1], 2, "動剛性")):
        for k, (c, w) in enumerate(((BL, "左右"), (OR, "前後"))):
            a.barh(y + .19 - .38 * k, t[:, j + k], .36, color=c, label=w)
            for yy, v in zip(y, t[:, j + k]): a.text(v + t[:, j:j + 2].max() * .02, yy + .19 - .38 * k, f"{v:.0f}", va="center", fontsize=16)
        a.set(title=n + " [N/µm]", yticks=y, yticklabels=[s.replace(" 400", "\n400").replace(" 300", "\n300").replace(" 250", "\n250").replace("比 3", "比\n3") for s in d["names"]], xlim=(0, t[:, j:j + 2].max() * 1.18))
    ax[1].legend(frameon=False, loc="upper right", fontsize=16); save(fig, p)
    fig, ax, p = fg(5, "04_FrontISTRとの比較", figsize=(8.6, 5)); ax.plot(d["R"][:, 0], d["mg"] * 1e9, color=BL, label="Python（モードの足し算）"); ax.plot(d["R"][::4, 0], d["R"][::4, 1] * 1e9, "o", color=OR, mfc="w", mew=2.2, ms=8, label="FrontISTR"); ax.set(xlim=(20, 500), ylim=(0, 23), xlabel="力の振動数 [Hz]", ylabel="変位の大きさ ÷ 力 [nm/N]"); ax.legend(frameon=False); save(fig, p)
def c6():
    d = load(6); n, b = d["nr"], d["bl"]
    for nm in ("02_安定限界線図", "02_2_時間で解いた限界"): lobe(d, n, b, nm)
    c6b(d)
def lobe(d, n, b, name):
    """安定限界線図。02_2 には、時間を追う計算で求めた限界（白い丸）も描く"""
    fig, ax, p = fg(6, name, figsize=(9.4, 5.8)); ax.fill_between(n, np.minimum(b, 9), 9, color="#f6d9cf"); ax.fill_between(n, 0, np.minimum(b, 9), color="#dcebf8"); ax.plot(n, b, color=RD, lw=2.4)
    c = d["chk"]; ax.set(xlim=(1000, 8000), ylim=(0, 5), xlabel="主軸の回転数 [回転/分]", ylabel="削る幅 [mm]"); ax.text(4600, 4.2, "びびる", fontsize=24, color=RD, ha="center"); ax.text(6900, 1.2, "びびらない", fontsize=22, color=BL, ha="center")
    for k, (x, y) in dict(A=(5000, 1.2), B=(3800, 1.2), C=(5000, .6)).items(): ax.plot(x, y, "s", color=OR, ms=11); ax.text(x + 90, y + .12, k, fontsize=22, color=OR, weight="bold")
    if name[:4] == "02_2": ax.plot(c[:, 0], c[:, 1], "o", color="k", mfc="w", mew=2.4, ms=10, label="時間で解いた限界"); ax.legend(frameon=False, loc="upper left")
    save(fig, p)
def c6b(d):
    fig, ax, p = fg(6, "03_時間で解く", 3, 1, figsize=(8.6, 8.6), sharex=True)
    for a, (k, s, c) in zip(ax, (("A", "A：5000 回転/分、幅 1.2 mm", RD), ("B", "B：3800 回転/分、幅 1.2 mm", BL), ("C", "C：5000 回転/分、幅 0.6 mm", GR))): a.plot(d[k + "0"] * 1e3, d[k + "1"] * 1e6, color=c, lw=1.3); a.set(xlim=(0, 200), ylim=(-85, 130)); a.text(4, 98, s, fontsize=19, color=c)
    ax[-1].set_xlabel("時間 [ms]"); fig.supylabel("刃先の変位 [µm]", fontsize=19); save(fig, p)
    fig, ax, p = fg(6, "01_応答の実部", figsize=(8.6, 5)); g = d["g"]; ax.axhline(0, color=GY, lw=1.2); ax.plot(d["f"], g.real * 1e6, color=BL); i = g.real.argmin(); ax.plot(d["f"][i], g.real[i] * 1e6, "o", color=RD, ms=11); ax.annotate(f"いちばん小さい所\n{g.real[i] * 1e6:.2f} µm/N（{d['f'][i]:.0f} Hz）", (d["f"][i], g.real[i] * 1e6), (620, -.3), fontsize=18, color=RD); ax.set(xlim=(100, 1000), ylim=(-.45, .55), xlabel="振動数 [Hz]", ylabel="G の実部 [µm/N]"); save(fig, p)
for k in map(int, sys.argv[1:] or (1, 2, 4, 5, 6)): globals()[f"c{k}"](); print(k)
