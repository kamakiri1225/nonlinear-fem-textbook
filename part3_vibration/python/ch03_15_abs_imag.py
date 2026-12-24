"""第3章 3.9：虚部の絶対値と、コンプライアンスの大きさを比べる図（ch03_13 の結果を読む）"""
import numpy as np
from figstyle import *

d = np.load(ROOT / "results" / "ch03" / "complex.npz"); fq = d["fq"]; h = d["many"]; PU = "#7a4fb0"
fig, axs = plt.subplots(3, 1, figsize=(8, 14), layout="constrained")
for ax, t, x, y in zip(axs, ("全体", "1 つ目の山の拡大", "反共振のまわりの拡大"), ((0, 8000), (700, 950), (1000, 3000)), (480, 480, 25)):
    ax.plot(fq, abs(h), color="#aaaaaa", lw=7, label="大きさ")
    if x[0]: ax.plot(fq, abs(h.real), color=GR, lw=2.5, label="実部の絶対値")
    ax.plot(fq, abs(h.imag), color=PU, lw=3, label="虚部の絶対値")
    ax.set(title=t, xlim=x, ylim=(0, y), ylabel="変位/力 [nm/N]"); ax.legend(loc="upper right", frameon=False, handlelength=1.2); ax.tick_params(axis="x", pad=8)
axs[-1].set_xlabel("力の振動数 [Hz]")
for x in (10, 720, 810, 843, 900, 1360, 2000): i = abs(fq - x).argmin(); print(x, "大きさ %.2f 実部 %.2f 虚部 %.2f" % (abs(h[i]), h[i].real, h[i].imag))
for k in ("many", "modal", "ritz"):
    for lo, hi in ((700, 950), (4000, 7000)):
        m = (fq > lo) & (fq < hi); a = abs(d[k][m].imag); b = abs(d[k][m]); print(k, "虚部の山", fq[m][a.argmax()], round(a.max(), 2), "大きさの山", fq[m][b.argmax()], round(b.max(), 2))
fig.get_layout_engine().set(hspace=0.05); save(fig, ROOT / "fig" / "ch03" / "16_虚部の絶対値.png")
