"""第7部 第9章：MAC と、モードの直交性の図を作る。

  python ch09_mac.py   → ../fig/ch09/ に図を作り、本文に出てくる MAC の値を表示する

片持ちはりの理論のモード形状を、6 点で読み取って使う。
「実験」の値は、説明のために 1 次モードを少しずらして作ったもので、測定値ではない。
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "fig/ch09"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": ["Meiryo", "Yu Gothic"], "font.size": 20, "mathtext.fontset": "cm",
                     "axes.spines.right": False, "axes.spines.top": False})
BLUE, RED, GREEN, INK = "#1565c0", "#d84315", "#2e7d32", "#173650"


def mac(a, b):
    """二つのモード形状の MAC。複素モードでも使えるように、vdot で共役を取る"""
    return abs(np.vdot(a, b))**2 / (np.vdot(a, a).real * np.vdot(b, b).real)


def cantilever(x, beta, sigma):
    """片持ちはりのモード形状。先端が 1 になるようにそろえる"""
    f = lambda s: np.cosh(beta*s) - np.cos(beta*s) - sigma*(np.sinh(beta*s) - np.sin(beta*s))
    return f(x) / f(1.0)


x = np.arange(1, 7) / 6
s = np.linspace(0, 1, 200)
one, two = (1.8751041, 0.7340955), (4.6940911, 1.0184673)
A1, A2 = cantilever(x, *one), cantilever(x, *two)
TEST = A1 + np.array([.05, -.05, .04, -.05, .04, -.03])     # 説明用の「実験」


def save(fig, name):
    fig.savefig(OUT / name, dpi=110)
    plt.close(fig)


def wall(ax):
    ax.axvspan(-.06, 0, color="#90a4ae")
    ax.axhline(0, color="#78909c", lw=1.5, ls="--")
    ax.set(xlim=(-.06, 1.08), xticks=x, xticklabels=[f"点{i}" for i in range(1, 7)])


# 00 見取り図：形を比べて、一つの数にする
fig, axs = plt.subplots(1, 2, figsize=(11, 5.6), layout="constrained", sharey=True)
for ax, y, c, t in ((axs[0], A1, BLUE, "解析のモード"), (axs[1], TEST, RED, "実験のモード")):
    wall(ax)
    ax.plot(np.r_[0, x], np.r_[0, y], "-o", color=c, lw=4, ms=12)
    ax.set_title(t, color=c, weight="bold", fontsize=26)
    ax.set(yticks=(0, .5, 1), ylim=(-.15, 1.2))
fig.suptitle("二つのモードは、同じ形？", fontsize=32, weight="bold", color=INK)
save(fig, "00_計算の見取り図.png")

# 01 列ベクトル
fig, ax = plt.subplots(figsize=(11, 6), layout="constrained")
wall(ax)
ax.plot(s, cantilever(s, *one), color=BLUE, lw=4)
for i, (u, v) in enumerate(zip(x, A1), 1):
    ax.annotate("", (u, v), (u, 0), arrowprops=dict(arrowstyle="-|>", color=RED, lw=3.5, mutation_scale=22))
    ax.text(u - .015, v + .05, f"{v:.2f}", color=RED, ha="right" if i > 1 else "center", fontsize=23, weight="bold")
ax.set(ylim=(-.1, 1.25), yticks=(0, .5, 1), ylabel="揺れの大きさ（先端を 1）")
ax.set_title("各点の揺れの大きさを、順番に並べる", weight="bold", fontsize=25, color=INK)
save(fig, "01_モード形状は列ベクトル.png")

# 02 同じ座標どうしを掛けて足す
fig, axs = plt.subplots(2, 2, figsize=(12, 10), layout="constrained", sharex="col", sharey="col")
for (a, b), other, la, lb, head in ((axs[0], TEST, "解析 1 次", "実験 1 次", "似ている形"), (axs[1], A2, "解析 1 次", "解析 2 次", "違う形")):
    wall(a)
    a.plot(np.r_[0, x], np.r_[0, A1], "-o", color=BLUE, lw=3.5, ms=10, label=la)
    a.plot(np.r_[0, x], np.r_[0, other], "--s", color=RED, lw=3.5, ms=10, label=lb)
    a.set_title(head, weight="bold", fontsize=25, color=INK)
    a.set(ylim=(-1.35, 1.35), yticks=(-1, 0, 1))
    a.legend(loc="lower left", frameon=False, fontsize=19)
    p = A1 * other
    wall(b)
    b.bar(x, p, width=.1, color=[GREEN if v > 0 else RED for v in p])
    b.set(ylim=(-1.35, 1.35), yticks=(-1, 0, 1))
    b.set_title("同じ点どうしの掛け算", fontsize=22, color=INK)
    b.text(.02, -1.2, f"合計 {p.sum():.2f}　MAC {mac(A1, other):.2f}", fontsize=22, weight="bold", color=INK)
    print(head, "合計", p.sum().round(3), "MAC", mac(A1, other).round(3))
save(fig, "02_同じ座標どうしを掛けて足す.png")

# 03 大きさと符号
fig, ax = plt.subplots(figsize=(11, 6.6), layout="constrained")
wall(ax)
for k, c, t in ((2, GREEN, "2 倍"), (1, BLUE, "もとの形"), (-1, RED, "符号が逆")):
    ax.plot(np.r_[0, x], np.r_[0, k*A1], "-o", color=c, lw=4, ms=10)
    ax.text(1.03, k*A1[-1], f"{t}\nMAC = {mac(A1, k*A1):.0f}", color=c, va="center", fontsize=22, weight="bold")
ax.set(xlim=(-.06, 1.35), ylim=(-1.4, 2.4), yticks=(-1, 0, 1, 2), ylabel="揺れの大きさ")
ax.set_title("大きさや符号が違っても、同じ形なら MAC は 1", weight="bold", fontsize=25, color=INK)
save(fig, "03_大きさと符号.png")

# 04 cos の 2 乗
fig, ax = plt.subplots(figsize=(11, 5.8), layout="constrained")
th = np.linspace(0, 180, 361)
ax.plot(th, np.cos(np.radians(th))**2, color=BLUE, lw=4)
for t, name, dx, ha in ((0, "同じ形", 5, "left"), (90, "直角（重なりなし）", 0, "center"), (180, "符号だけ逆", -5, "right")):
    v = np.cos(np.radians(t))**2
    ax.plot(t, v, "o", color=RED, ms=14, clip_on=False)
    ax.text(t + dx, v + (.33 if t == 90 else .1), name, color=RED, ha=ha, fontsize=23, weight="bold")
ax.set(xticks=(0, 45, 90, 135, 180), yticks=(0, .5, 1), ylim=(-.05, 1.25), xlim=(-3, 183), xlabel="二つのベクトルのなす角 θ [°]", ylabel="MAC")
ax.grid(alpha=.25)
save(fig, "04_MACはcosの2乗.png")

# 06 問 1 の答え
q1, q2 = np.array([.9, -2.1, 1.2]), np.array([1., -2., 1.])
fig, ax = plt.subplots(figsize=(10, 5.4), layout="constrained")
ax.bar([1, 2, 3], q1*q2, width=.55, color=GREEN)
for i, (a, b) in enumerate(zip(q1, q2), 1):
    ax.text(i, a*b + .15, f"{a:g} × {b:g}\n= {a*b:.1f}".replace("-", "−"), ha="center", fontsize=23, weight="bold", color=INK)
ax.set(xticks=(1, 2, 3), xticklabels=("点1", "点2", "点3"), ylim=(0, 6), yticks=(0, 2, 4))
ax.set_title(f"同じ点どうしの掛け算　合計 {q1@q2:.1f}", weight="bold", fontsize=25, color=INK)
save(fig, "06_答え1_掛け算.png")

# 05 節点慣性力と直交性：2 質点
M, K = np.diag([2., 1.]), np.array([[3., -1.], [-1., 1.]])
p1, p2, w1, w2 = np.array([1., 2.]), np.array([1., -1.]), .5, 2.      # w は固有角振動数の 2 乗
assert np.allclose(K@p1, w1*M@p1) and np.allclose(K@p2, w2*M@p2)
assert abs(p1@M@p2) + abs(p1@K@p2) < 1e-12
F1 = w1*M@p1
print("1 次の節点慣性力", F1, " 1 次と 2 次の MAC", mac(p1, p2))
print("問 1 の MAC", mac(q1, q2).round(4))
X = (3.2, 7.0)


def spring(ax, a, b):
    t = np.linspace(0, 1, 200)
    ax.plot(a + (b-a)*t, .18*np.sin(np.clip((t-.15)/.7, 0, 1)*10*np.pi), color="#607d8b", lw=2.5)


def model(ax, title, arrows=None, color=INK):
    ax.fill_between([.2, .5], -.9, .9, color="#90a4ae")
    spring(ax, .5, X[0]-.6)
    spring(ax, X[0]+.6, X[1]-.55)
    for u, h, t in zip(X, (.6, .55), ("$m_1=2$", "$m_2=1$")):
        ax.add_patch(plt.Rectangle((u-h, -h), 2*h, 2*h, fc="#eceff1", ec=INK, lw=2.5))
        ax.text(u, 0, t, ha="center", va="center", fontsize=21)
    for u, v in zip(X, arrows if arrows is not None else ()):
        ax.annotate("", (u+v*1.15, .95), (u, .95), arrowprops=dict(arrowstyle="-|>", lw=6, color=color, mutation_scale=28))
        ax.text(u+v*.57, 1.15, f"{v:+.0f}", color=color, ha="center", fontsize=26, weight="bold")
    ax.set_title(title, loc="left", fontsize=24, weight="bold", color=color)
    ax.set(xlim=(0, 9), ylim=(-1.0, 1.75))
    ax.axis("off")


fig, axs = plt.subplots(3, 1, figsize=(10, 11), layout="constrained")
model(axs[0], "2 質点のモデル")
axs[0].text(1.55, .42, "$k_1=2$", ha="center", fontsize=22)
axs[0].text(5.1, .42, "$k_2=1$", ha="center", fontsize=22)
model(axs[1], "1 次モードの節点慣性力", F1, RED)
model(axs[2], "2 次モードの変位", p2, BLUE)
fig.supxlabel("力 × 変位の合計　1×1 + 1×(−1) = 0", fontsize=26, weight="bold", color=GREEN)
save(fig, "05_節点慣性力と直交性.png")
