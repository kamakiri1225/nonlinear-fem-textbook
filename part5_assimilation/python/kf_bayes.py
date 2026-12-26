"""カルマンフィルタの章、3〜5 節で導いた式の確かめと図。
  python kf_bayes.py        数字を出す
  python kf_bayes.py fig    図も作る（Matplotlib と Pillow が必要）"""
import sys
import numpy as np
from kf_calc import one, update, XF, PF, H, R

normal = lambda x, m, v: np.exp(-(x - m)**2 / (2 * v)) / np.sqrt(2 * np.pi * v)


def grid(T=60., p=16., ys=(50., 46., 45.), a=.9, q=1., r=4., dx=.02):
    """カルマンフィルタの式を使わず、確率密度の数値積分と掛け算だけで進める"""
    x = np.arange(20, 100, dx); f = normal(x, T, p); out = []
    for y in ys:
        g = np.array([np.sum(normal(t, 20 + a * (x - 20), q) * f) * dx for t in x])   # 予測：前の温度の全部の場合を足す
        f = normal(y, x, r) * g; f /= f.sum() * dx                                    # 修正：掛けて、面積を 1 にする
        mean = lambda h: np.sum(x * h) * dx; var = lambda h: np.sum((x - mean(h))**2 * h) * dx
        out.append((mean(g), var(g), mean(f), var(f)))
    return np.array(out)


def fig():
    from story import plt, save, ROOT, BL, OR, GR
    x = np.linspace(38, 74, 900); f, axs = plt.subplots(3, 1, figsize=(8, 12.4), layout="constrained", sharex=True)
    def hill(ax, m, v, c, ls="-", fill=True):
        ax.plot(x, normal(x, m, v), ls, color=c, lw=4)
        if fill: ax.fill_between(x, normal(x, m, v), color=c, alpha=.2, lw=0)
    ax = axs[0]; hill(ax, 60, 16, "#777", ":", False); hill(ax, 56, 12.96, BL); ax.set_title("① 冷却で平均が下がり、分散が減る", loc="left", weight="bold", size=20)
    ax.text(64.3, .075, "前回の解析値\n60 ℃、分散 16", color="#555", weight="bold"); ax.text(38.4, .09, "冷却後の分布\n56 ℃\n分散 12.96", color=BL, weight="bold")
    ax = axs[1]; hill(ax, 56, 12.96, BL, ":", False); hill(ax, 56, 13.96, BL); ax.set_title("② モデル誤差で分散が増える", loc="left", weight="bold", size=20); ax.text(62.5, .085, "事前分布\n56 ℃、分散 13.96", color=BL, weight="bold")
    ax = axs[2]; hill(ax, 56, 13.96, BL); hill(ax, 50, 4, GR, "--", False); hill(ax, one()[0, 3], one()[0, 4], OR); ax.set_title("③ 尤度を掛けると分散が減る", loc="left", weight="bold", size=20)
    ax.text(62.5, .075, "事前分布", color=BL, weight="bold"); ax.text(38.4, .15, "尤度（観測値）\n50 ℃\n分散 4", color=GR, weight="bold"); ax.text(54.6, .19, "事後分布\n51.3 ℃、分散 3.11", color=OR, weight="bold")
    for ax, h in zip(axs, (.135, .135, .25)): ax.set(xlim=(38, 74), ylim=(0, h), yticks=[], ylabel="確率密度")
    axs[2].set_xlabel("部品の温度 [℃]"); save(f, ROOT / "fig/kalman/bayes_steps.png")


if __name__ == "__main__":
    a = one(); g = grid(); print("式  ［予測、分散、解析値、分散］\n", a[:, [0, 1, 3, 4]], "\n足し算と掛け算だけ\n", g, "\n差の最大", abs(a[:, [0, 1, 3, 4]] - g).max())
    s = slice(1, 5); P, h = PF[s, s], H[:, s]; A = np.linalg.inv(P) + h.T @ np.linalg.inv(R) @ h; Pa = np.linalg.inv(A); d = np.array([45.]) - h @ XF[s]
    xa, Pk, K = update(XF, PF, 45); print("6 点の棒（位置 1〜4）\nベイズの定理の形", XF[s] + Pa @ h.T @ np.linalg.inv(R) @ d, "\n", Pa, "\nカルマンフィルタの形", xa[s], "\n", Pk[s, s], "\n差の最大", abs(Pa - Pk[s, s]).max(), "ゲイン", (Pa @ h.T / 4)[:, 0], K[s])
    p = 1 / (1 / a[0, 1] + 2 / 4); print("演習：温度計 2 本", p, 56 + p * (-6 - 4) / 4)
    if "fig" in sys.argv: fig()
