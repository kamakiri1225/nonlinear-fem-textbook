"""第3章 3.9：実部の絶対値と、コンプライアンスの大きさを比べる図（ch03_13 の結果を読む）"""
import numpy as np
from figstyle import *

d = np.load(ROOT / "results" / "ch03" / "complex.npz"); fq = d["fq"]; h = d["many"]
fig, axs = plt.subplots(3, 1, figsize=(8, 14), layout="constrained")
for ax, t, x in ((axs[0], "全体（固有モード 60 本）", (0, 8000)), (axs[1], "1 つ目の山の拡大（固有モード 60 本）", (700, 950))):
    ax.plot(fq, abs(h), color="#aaaaaa", lw=7, label="大きさ"); ax.plot(fq, abs(h.real), color=GR, lw=3, label="実部の絶対値")
    ax.set(title=t, xlim=x, ylim=(0, 480), ylabel="変位/力 [nm/N]"); ax.legend(loc="upper right", frameon=False)
for k, c, lw, ls, lab in (("many", "#aaaaaa", 7, "-", "固有モード 60 本"), ("modal", BL, 3, "-", "固有モード 2 本"), ("ritz", OR, 3, "--", "Ritz 2 本")):
    axs[2].plot(fq, abs(d[k].real), ls, color=c, lw=lw, label=lab)
    r = d[k].real; z = [i for i in range(len(r) - 1) if r[i] * r[i+1] < 0]
    print(k, "実部が 0 になる振動数", [round(float(fq[i] - r[i] * (fq[i+1] - fq[i]) / (r[i+1] - r[i])), 1) for i in z])
axs[2].set(title="実部の絶対値、反共振のまわり", xlim=(1000, 3000), ylim=(0, 25), ylabel="変位/力 [nm/N]", xlabel="力の振動数 [Hz]"); axs[2].legend(loc="upper right", frameon=False)
for ax in axs: ax.tick_params(axis="x", pad=8)
m = (fq > 700) & (fq < 950); a = abs(h.real); lo, hi = m & (fq < 826), m & (fq > 828)
print("山", [(float(fq[s][a[s].argmax()]), float(a[s].max())) for s in (lo, hi)], "大きさの山", float(abs(h[m]).max()))
fig.get_layout_engine().set(hspace=0.05); save(fig, ROOT / "fig" / "ch03" / "15_実部の絶対値.png")
