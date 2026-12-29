"""第7部 第9章：直交性の物理的な意味を、2 質点の動きで見せるアニメを作る。

  python ch09_orthogonality_anim.py   → ../fig/ch09/07_*.gif と 08_*.gif

モデル：壁 - k1=2 - m1=2 - k2=1 - m2=1。減衰なし。初めは止まっている。
  1 次  ω1^2=0.5  φ1=(1, 2)     2 次  ω2^2=2  φ2=(1, -1)
"""
from pathlib import Path
import io
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "fig/ch09"
plt.rcParams.update({"font.family": ["Meiryo", "Yu Gothic"], "font.size": 17, "axes.spines.right": False, "axes.spines.top": False})
BLUE, RED, GREEN, INK, GRAY = "#1565c0", "#d84315", "#2e7d32", "#173650", "#607d8b"
M, K = np.diag([2., 1.]), np.array([[3., -1.], [-1., 1.]])
P1, P2, W1, W2 = np.array([1., 2.]), np.array([1., -1.]), .5**.5, 2**.5
F1 = W1**2 * M @ P1                      # 1 次モードの節点慣性力 = (1, 1)
X0 = np.array([3.0, 6.6])


def spring(ax, a, b, y=0):
    t = np.linspace(0, 1, 160)
    ax.plot(a + (b-a)*t, y + .16*np.sin(np.clip((t-.12)/.76, 0, 1)*10*np.pi), color=GRAY, lw=2.2)


def masses(ax, u, force=None, color=RED, scale=1.1):
    """止まっている位置（点線）と、今の位置 X0+u。force があれば上に矢印を描く"""
    ax.fill_between([.1, .4], -.75, .75, color="#90a4ae")
    x, h = X0 + u, np.array([.6, .5])
    spring(ax, .4, x[0]-h[0])
    spring(ax, x[0]+h[0], x[1]-h[1])
    for i in range(2):
        ax.plot([X0[i]]*2, [-.8, .8], color="#b0bec5", lw=1.5, ls=":")
        ax.add_patch(plt.Rectangle((x[i]-h[i], -h[i]), 2*h[i], 2*h[i], fc="#dbe9f6", ec=INK, lw=2.2))
        ax.text(x[i], 0, f"m{i+1}", ha="center", va="center", fontsize=19, weight="bold", color=INK)
        if force is not None and abs(force[i]) > .06:
            ax.annotate("", (x[i]+scale*force[i], 1.0), (x[i], 1.0), arrowprops=dict(arrowstyle="-|>", lw=5, color=color, mutation_scale=22))
    ax.set(xlim=(0, 9.4), ylim=(-.9, 1.4))
    ax.axis("off")


def gif(frames, name, ms):
    ims = []
    for fig in frames:
        b = io.BytesIO()
        fig.get_layout_engine().set(h_pad=.12, w_pad=.12)
        fig.savefig(b, dpi=70)
        plt.close(fig)
        ims.append(Image.open(b).convert("RGB"))
    pal = ims[len(ims)//3].quantize(24, dither=0)
    v = pal.getpalette()
    for k in range(0, len(v), 3):        # 白に近い色を真っ白にそろえる
        if min(v[k:k+3]) >= 248:
            v[k:k+3] = [255]*3
    ims = [i.quantize(palette=pal, dither=0) for i in ims]
    for i in ims:
        i.putpalette(v)
    ims[0].save(OUT/name, save_all=True, append_images=ims[1:], duration=ms, loop=0, optimize=True)
    print(name, len(ims), "枚", (OUT/name).stat().st_size//1000, "KB")


# ---- 1　2 次で揺れている所へ、1 次の慣性力の形の力をかける。仕事率（力×速度）を質点ごとに見る
def work_frames(n=36):
    for a in np.arange(n)*2*np.pi/n:
        u, v = .75*P2*np.sin(a), P2*np.cos(a)        # 変位と速度（最大を 1 とする）
        p = F1*v
        assert abs(p.sum()) < 1e-12
        fig, (ax, bx) = plt.subplots(2, 1, figsize=(9.4, 8.2), layout="constrained", height_ratios=(1, 1.25))
        masses(ax, u, F1)
        ax.set_title("2 次の揺れに、1 次の慣性力（赤）をかける", fontsize=22, weight="bold", color=INK)
        c = [GREEN if q > 0 else RED for q in p]
        bx.bar([0, 1], p, width=.55, color=c)
        bx.bar([2], [0], width=.55)
        bx.plot([1.7, 2.3], [0, 0], color=INK, lw=7)
        for i, q in enumerate(p):
            if abs(q) > .15:
                bx.text(i, 1.22 if q > 0 else -1.32, "揺れを押す" if q > 0 else "揺れを止める", ha="center", va="center", fontsize=20, weight="bold", color=c[i])
        bx.text(2, .3, "いつも 0", ha="center", fontsize=23, weight="bold", color=INK)
        bx.axhline(0, color=GRAY, lw=1.5)
        bx.set(ylim=(-1.6, 1.6), xlim=(-.5, 2.5), yticks=(-1, 0, 1), xticks=(0, 1, 2))
        bx.set_xticklabels(["m1 への仕事", "m2 への仕事", "合計"], fontsize=20)
        bx.set_ylabel("力 × 速度", fontsize=19)
        yield fig


# ---- 2　2 次の固有角振動数で揺らす。力の形だけを変える
def response(F, t):
    """x'' を解いたモード座標（初めは静止）。q1 は共振から外れた解、q2 は共振の解"""
    g1, g2 = P1@F/(P1@M@P1), P2@F/(P2@M@P2)
    q1 = g1/(W1**2-W2**2)*(np.sin(W2*t) - W2/W1*np.sin(W1*t))
    q2 = g2/(2*W2**2)*(np.sin(W2*t) - W2*t*np.cos(W2*t))
    return q1, q2


def check(F):
    """数値積分（ルンゲ・クッタ法）と、式の答えが合うことを確かめる"""
    f = lambda t, y: np.r_[y[2:], np.linalg.solve(M, F*np.sin(W2*t) - K@y[:2])]
    y, dt, n = np.zeros(4), .002, 8000
    for i in range(n):
        t = i*dt
        a = f(t, y); b = f(t+dt/2, y+dt/2*a); c = f(t+dt/2, y+dt/2*b); d = f(t+dt, y+dt*c)
        y = y + dt/6*(a+2*b+2*c+d)
    q1, q2 = response(F, n*dt)
    e = np.abs(y[:2] - (q1*P1+q2*P2)).max()
    assert e < 1e-6
    return e


T_END = 4*2*np.pi/W2
CASES = ((np.array([1., 1.]), "力の形が、1 次の慣性力（+1, +1）", RED), (np.array([1., -1.]), "力の形が、2 次と同じ向き（+1, −1）", BLUE))


def resonance_frames(n=38):
    tt = np.linspace(0, T_END, 500)
    for t in np.linspace(0, T_END, n):
        fig, axs = plt.subplots(4, 1, figsize=(9.4, 11), layout="constrained", height_ratios=(1, 1.05, 1, 1.05))
        for (F, title, c), ax, bx in zip(CASES, axs[::2], axs[1::2]):
            q1, q2 = response(F, t)
            masses(ax, .28*(q1*P1+q2*P2), F*np.sin(W2*t), c, .9)
            ax.set_title(title, fontsize=22, weight="bold", color=c)
            y = response(F, tt)[1]
            bx.axhline(0, color=GRAY, lw=1.2)
            bx.plot(tt[tt <= t], y[tt <= t], color=c, lw=4)
            bx.plot(t, q2, "o", color=c, ms=13, clip_on=False)
            bx.set(xlim=(0, T_END), ylim=(-5, 5), yticks=(-4, 0, 4), xticks=np.arange(5)*2*np.pi/W2)
            bx.set_xticklabels(range(5), fontsize=17)
            bx.set_ylabel("2 次の量", fontsize=18)
            bx.text(.02, .86, "2 次は 0 のまま" if abs(P2@F) < 1e-12 else "2 次が共振して大きくなる", transform=bx.transAxes, fontsize=20, weight="bold", color=c)
        axs[-1].set_xlabel("力をかけた時間 [2 次の周期の何倍か]", fontsize=18)
        yield fig


if __name__ == "__main__":
    print("φ2 と F の内積", [float(P2@F) for F, *_ in CASES], " 式と数値積分の差", [check(F) for F, *_ in CASES])
    print("1 つ目の力の 1 次の量の最大", np.abs(response(CASES[0][0], np.linspace(0, T_END, 2000))[0]).max().round(2))
    gif(work_frames(), "07_1次の慣性力が2次にする仕事.gif", 90)
    gif(resonance_frames(), "08_力の形と共振.gif", 180)
