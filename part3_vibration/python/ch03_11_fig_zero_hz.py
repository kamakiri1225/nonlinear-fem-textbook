"""第3章 3.9：コンプライアンスの 0 Hz 付近を拡大する（ch03_09 の FrontISTR の結果を読む）"""
import numpy as np
from figstyle import *

d = np.load(ROOT / "results" / "ch03" / "compliance_fistr.npz"); fq, us = d["fq"], float(d["us"]); m = fq <= 400
fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
ax.axhline(1, color=GY, lw=1.5, ls=":"); ax.text(395, .992, "静解析 = 1", ha="right", va="top", color=GY)
for k, c, lw, ls, lab in (("many", "#aaaaaa", 7, "-", "固有モード 60 本"), ("modal", BL, 3, "-", "固有モード 2 本"), ("ritz", OR, 3, "--", "Ritz 2 本")):
    ax.plot(fq[m], d[k][m] / us, ls, color=c, lw=lw, label=lab)
    print(lab, [(int(f), round(float(d[k][np.argmin(abs(fq - f))] / us), 4)) for f in (10, 100, 200, 400)])
ax.set(xlabel="力の振動数 [Hz]", ylabel="変位 / 静的なたわみ", xlim=(0, 400), ylim=(.85, 1.35)); ax.legend(loc="upper left", frameon=False)
save(fig, ROOT / "fig" / "ch03" / "11_0Hz付近の拡大.png")
