"""第3章 3.9：1 つ目の共振のまわりを、FrontISTR で 1 Hz 刻みで計算し直して比べる（ch03_09 のあとに、WSL の python3 で動かす）"""
import json
import numpy as np
from figstyle import *
from ch03_09_fistr_ritz import frf

MODES, RITZ = "20261222_021_eigen_60modes", "20261222_020_ritz_basis"
H = {k: frf(name, basis, n, 300, 1000.0, 700.0) for k, name, basis, n in (
    ("many", "20261222_025_peak1_60modes", MODES, 60), ("modal", "20261222_026_peak1_modes", MODES, 3), ("ritz", "20261222_027_peak1_ritz", RITZ, 2))}
fq = H["many"][:, 0]; h = {k: v[:, 1] * 1e6 for k, v in H.items()}; res = {}
for k, v in h.items():
    i = v.argmax(); a = fq[np.where(v >= v[i] / 2**.5)[0]]
    res[k] = dict(peak_hz=float(fq[i]), peak=float(v[i]), half_power=[float(a[0]), float(a[-1])], at={f: float(v[abs(fq - f).argmin()]) for f in (720, 780, 827, 880, 950)})
    print(k, len(v), res[k])
np.savez(ROOT / "results/ch03/first_peak.npz", fq=fq, **h); (ROOT / "results/ch03/first_peak.json").write_text(json.dumps(res, indent=1))

fig, axs = plt.subplots(2, 1, figsize=(8, 9.6), layout="constrained")
for k, c, lw, ls, lab in (("many", "#aaaaaa", 8, "-", "固有モード 60 本"), ("modal", BL, 3, "-", "固有モード 2 本"), ("ritz", OR, 3, "--", "Ritz 2 本")):
    axs[0].plot(fq, h[k], ls, color=c, lw=lw, label=lab); axs[1].plot(fq, h[k] - h["many"], ls, color=c, lw=lw)
axs[0].set(title="1 つ目の山", xlim=(700, 950), ylim=(0, 480), ylabel="変位/力 [nm/N]")
axs[1].set(title="60 本との差", xlim=(700, 950), ylim=(-4, 4), ylabel="差 [nm/N]")
for ax in axs: ax.tick_params(axis="x", pad=10)
axs[1].set_xlabel("力の振動数 [Hz]"); fig.get_layout_engine().set(hspace=0.06)
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncols=3, frameon=False, borderaxespad=0, columnspacing=1.0, handlelength=1.5)
save(fig, ROOT / "fig" / "ch03" / "12_1つ目の山.png")
