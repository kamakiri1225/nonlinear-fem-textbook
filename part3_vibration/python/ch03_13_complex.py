"""第3章 3.9：コンプライアンスの実部、虚部、位相（ch03_09 のあとに、WSL の python3 で動かす）

FrontISTR の周波数応答は、振動数を振った記録に大きさしか書かない。実部と虚部は、指定した 1 つの振動数だけ結果ファイルに出る。
そこで、曲線は FrontISTR の形を Python で足し合わせて描き、選んだ振動数で FrontISTR を流して確かめる。
"""
import json
import re
import numpy as np
from figstyle import *
from ch03_03_make_frontistr import CTRL, patch
from ch03_09_fistr_ritz import AL, BE, EL, M, N, PI2, bc, disp, fio, load, mat, mon, run
from ch03_models import dy

R = fio.ROOT
f = np.zeros(M.size)
for i, k, v in load: f[3*i + k] = v
SETS = dict(many=("20261222_021_eigen_60modes", "0.log", 60, "20261222_028_complex_60modes"),
            modal=("20261222_021_eigen_60modes", "0.log", 3, "20261222_029_complex_modes"),
            ritz=("20261222_020_ritz_basis", "eigen_0.log", 2, "20261222_030_complex_ritz"))
SPOT = [10., 400., 720., 810., 826., 842., 900., 1200., 1420., 2000., 3000., 4950., 5660., 7000.]
fq = np.unique(np.r_[np.arange(0, 700, 5), np.arange(700, 950, .5), np.arange(950, 8001, 5), SPOT])


def basis(name, log, n):
    txt = (R / name / log).read_text(errors="replace"); txt = txt[txt.index("  NO.  EIGENVALUE"):]
    wn = np.array([float(l.split()[2]) for l in txt.split("\n")[2:2 + n]])
    ph = np.column_stack([disp(name, i + 1) for i in range(n)])
    return wn, ph / np.sqrt((M[:, None] * ph**2).sum(0))


def spot(name, src, log, n, hz):
    fio.write_case(name, name[9:], N, EL, 361, "SOLID", "", mat, bc, [], out=["DISP, ON"], solver="DIRECT", solution="DYNAMIC",
                   steps=[f"!DYNAMIC\n11, 2\n0.0, {hz}, 1, {hz}\n0.0, 0.001\n1, 1, {AL:.10g}, {BE:.10g}\n1, 1, {mon+1}\n1, 1, 1, 1, 1, 1", f"!EIGENREAD\neigen_0.log\n1, {n}"])
    patch(name, [("!OUTPUT_RES", "!FLOAD, LOAD CASE=1\n" + "\n".join(f"{i+1}, {k+1}, {v:.12g}" for i, k, v in load) + "\n!OUTPUT_RES")])
    d = R / name
    (d / "eigen_0.log").write_bytes((R / src / log).read_bytes())
    (d / "hecmw_ctrl.dat").write_text(CTRL + f"!RESULT, NAME=fstrDYNA, IO=OUT\nmodel_dyna.res\n!RESULT, NAME=result-in, IO=IN\n../{src}/model.res\n")
    run(name)
    r = {k.lower(): v for k, v in fio.read_result(d / "model_dyna.res.0.1")[0].items()}
    return -(r["displacement_real"][mon, 1] + 1j * r["displacement_imag"][mon, 1]) * 1e6


H, S, res = {}, {}, {}
for k, (src, log, n, name) in SETS.items():
    wn, ph = basis(src, log, n)
    H[k] = -dy.frf_modal(wn, ph, f, PI2 * fq, zeta=AL/2/wn + BE*wn/2)[:, 3*mon + 1] * 1e6
    S[k] = np.array([spot(name, src, log, n, x) for x in SPOT])
    at = H[k][np.searchsorted(fq, SPOT)]
    res[k] = dict(diff=float((abs(at - S[k]) / abs(S[k])).max()), spot={x: [float(z.real), float(z.imag), float(np.degrees(np.angle(z)))] for x, z in zip(SPOT, S[k])})
    print(k, "FrontISTR との差（最大）", res[k]["diff"])
    for x, v in res[k]["spot"].items(): print("  %6.0f Hz 実部 %8.2f 虚部 %8.2f 位相 %7.1f" % (x, *v))
m = fq <= 3000
for k in ("modal", "ritz"): e = (H[k] - H["many"])[m]; print(k, "60本との差 3000 Hz まで 実部", e.real.min(), e.real.max(), "虚部", e.imag.min(), e.imag.max())
np.savez(ROOT / "results/ch03/complex.npz", fq=fq, spot=SPOT, **H, **{"s_" + k: v for k, v in S.items()})
(ROOT / "results/ch03/complex.json").write_text(json.dumps(res, indent=1))

ST = (("many", "#aaaaaa", 8, "-", "固有モード 60 本"), ("modal", BL, 3, "-", "固有モード 2 本"), ("ritz", OR, 3, "--", "Ritz 2 本"))
for path, xl, yl in (("13_実部と虚部と位相_1つ目の山.png", (700, 950), ((-280, 280), (-500, 40))), ("14_実部と虚部と位相_全体.png", (0, 8000), ((-280, 280), (-500, 40)))):
    fig, axs = plt.subplots(3, 1, figsize=(8, 13), layout="constrained")
    for g, ax in zip((np.real, np.imag, lambda z: np.degrees(np.angle(z))), axs):
        for k, c, lw, ls, lab in ST:
            ax.plot(fq, g(H[k]), ls, color=c, lw=lw, label=lab)
        ax.plot(SPOT, g(S["modal"]), "o", color=BL, ms=9, mfc="w", mew=2); ax.plot(SPOT, g(S["ritz"]), "s", color=OR, ms=6)
        ax.set_xlim(xl); ax.tick_params(axis="x", pad=8)
    axs[0].set(title="実部（力と同じ向きに動く分）", ylabel="実部 [nm/N]", ylim=yl[0]); axs[1].set(title="虚部（力から 90° ずれて動く分）", ylabel="虚部 [nm/N]", ylim=yl[1])
    axs[2].set(title="位相（力からの遅れ）", ylabel="位相 [度]", ylim=(-190, 10), yticks=[0, -90, -180], xlabel="力の振動数 [Hz]")
    axs[0].axhline(0, color=GY, lw=1)
    fig.get_layout_engine().set(hspace=0.05)
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncols=3, frameon=False, borderaxespad=0, columnspacing=1.0, handlelength=1.5)
    save(fig, ROOT / "fig" / "ch03" / path)
