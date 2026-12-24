"""第3章の説明図、グラフ、説明アニメ（matplotlib。ParaView の図ではない）"""
import json
import numpy as np
from figstyle import *
from ch03_models import Beam, dy, half_sine
from ch03_01_linear import AL, BE, PI2

FIG, RES = ROOT / "fig" / "ch03", ROOT / "results" / "ch03"
J = json.loads((RES / "linear.json").read_text())

# 01 1自由度の共振曲線
r = np.linspace(0, 3, 900)
fig, (a, b) = plt.subplots(2, 1, figsize=(8, 7), layout="constrained", sharex=True, height_ratios=[1.6, 1])
for z, c in ((.05, OR), (.1, BL), (.3, GR)):
    h = 1 / (1 - r**2 + 2j*z*r); a.plot(r, abs(h), color=c, label=rf"$\zeta$ = {z:g}"); b.plot(r, -np.degrees(np.angle(h)), color=c)
a.axhline(1, color=GY, ls="--", lw=2); a.set(ylabel="揺れ / 静的なたわみ", ylim=(0, 10.8)); a.legend()
b.set(xlabel="力の振動数 / 固有振動数", ylabel="遅れ [°]", yticks=[0, 90, 180], xticks=[0, 1, 2, 3])
save(fig, FIG / "01_共振曲線.png")

# 02 減衰比と振動数
f = np.linspace(100, 7000, 500); w = PI2 * f
fig, ax = plt.subplots(figsize=(8, 5.2), layout="constrained")
ax.plot(f, (AL/2/w + BE*w/2)*100, color=BL, lw=4); ax.plot(f, AL/2/w*100, "--", color=GR, lw=2.5); ax.plot(f, BE*w/2*100, "--", color=OR, lw=2.5)
ax.axhline(2, color="k", lw=2, ls=":"); ax.plot([800, 5000], [2, 2], "o", ms=13, color=BL)
ax.text(1150, 5.1, "レイリー減衰（合計）", color=BL); ax.text(3000, .62, r"$\alpha$ の分（低い振動数で効く）", color=GR)
ax.text(6900, 1.35, r"$\beta$ の分", color=OR, ha="right"); ax.text(6900, 2.06, "", ha="right"); ax.text(1500, 2.13, "構造減衰（一定、共振点での値）", color="k")
ax.annotate("", (420, 4.6), (1150, 5.15), arrowprops=dict(arrowstyle="-", color=BL, lw=1.5))
ax.set(xlabel="振動数 [Hz]", ylabel=r"減衰比 $\zeta$ [%]", ylim=(0, 6), xlim=(0, 7000))
save(fig, FIG / "02_レイリー減衰.png")

# 03 1周で失うエネルギー
fig, (a, b) = plt.subplots(1, 2, figsize=(8, 4.5), layout="constrained")
t = np.linspace(0, 2*np.pi, 200); u = np.sin(t)
a.plot(u, u, "--", color=GY, lw=2); a.fill(u, u + .3*np.cos(t), color=LB, ec=BL, lw=3)
a.set(xlabel="変位", ylabel="力", xticks=[0], yticks=[0], title="1 周で失うエネルギー\n＝ 囲まれた面積"); a.axhline(0, color="k", lw=1); a.axvline(0, color="k", lw=1)
x = np.linspace(0, 2, 10); b.plot(x, x, color=BL); b.plot(x, 0*x + 1, color=OR)
b.text(.1, 1.12, "構造減衰", color=OR); b.text(1.0, .55, "粘性減衰", color=BL)
b.set(xlabel="振動数 / 固有振動数", ylabel="失うエネルギー（比）", ylim=(0, 2.2), xticks=[0, 1, 2], yticks=[0, 1, 2], title="振動数との関係")
save(fig, FIG / "03_減衰のエネルギー.png")

# 04 周波数応答
d = np.load(RES / "frf.npz")
fig, ax = plt.subplots(figsize=(8, 5.4), layout="constrained")
ax.semilogy(d["freq"], abs(d["rayleigh"]), color=BL, lw=5, label="レイリー減衰（直接法）")
ax.semilogy(d["freq"], abs(d["structural"]), color=OR, lw=2.5, label="構造減衰 η = 0.04（直接法）")
ax.semilogy(d["freq"], abs(d["modal1"]), "--", color=GR, lw=2.5, label="レイリー減衰（モード 1 本だけ）")
ax.axhline(abs(J["static"]), color=GY, lw=2, ls=":"); ax.text(1500, .115, "静的なたわみ", color=GY)
ax.set(xlabel="力の振動数 [Hz]", ylabel="先端の揺れ [mm]", ylim=(3e-4, 60), xlim=(0, 6000)); ax.legend(loc="upper right", fontsize=16)
save(fig, FIG / "04_周波数応答.png")

# 05 時間刻み
d = np.load(RES / "dt.npz"); T1 = float(d["T1"])
fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
ax.plot(np.arange(6001)*1e-3, d["ref"], color=GY, lw=6, label="十分に細かい刻み")
for m, c in ((20, BL), (10, OR)): ax.plot(np.arange(len(d[f"d{m}"]))*T1/m*1e3, d[f"d{m}"], "o-", ms=6, lw=2, color=c, label=f"1 周期を {m} 分割")
ax.set(xlabel="時間 [ms]", ylabel="先端の変位 [mm]", xlim=(0, 6), ylim=(-.16, .235)); ax.legend(ncols=2, fontsize=16, loc="upper right")
save(fig, FIG / "05_時間刻み.png")

# 06 Ritz：形と、静的なたわみの再現
B = Beam(); wn, ph = dy.modes(B.K, B.M, 1); F = B.load(30., 100.)[B.free]; s = B.full(dy.spl.spsolve(B.K, F)[None])[0]; p = B.full(ph.T)[0]
mid = np.where(np.isclose(B.nodes[:, 1], 5))[0]; x = B.nodes[mid, 0]
c1 = (ph[:, 0] @ F) / wn[0]**2
fig, (a, b) = plt.subplots(1, 2, figsize=(8, 4.9), layout="constrained")
a.plot(x, s[2*mid+1]*1e3, color=OR, lw=4, label="本当のたわみ\n＝ Ritz の 1 本目"); a.plot(x, p[2*mid+1]*c1*1e3, "--", color=BL, label="固有モード 1 本")
a.axvline(30, color=GY, lw=1.5, ls=":"); a.set(xlabel="x [mm]", ylabel="たわみ [μm]", title="x = 30 mm を押す", ylim=(-13, 5)); a.legend(fontsize=15, loc="upper right")
R = J["ritz"]["rows"]; k = np.arange(len(R))
b.plot(k, [q["modal"]*100 for q in R], "o-", ms=11, color=BL); b.plot(k[:4], [100]*4, "s-", ms=11, color=OR)
b.text(.3, 103.5, "Ritz ベクトル", color=OR); b.text(1.5, 80, "固有モード", color=BL)
b.set_xticks(k, [q["m"] for q in R]); b.set(xlabel="使う本数", ylabel="", title="静的なたわみの再現 [%]", ylim=(55, 112)); b.title.set_fontsize(17)
save(fig, FIG / "06_Ritzと固有モード.png")

# 07 Ritz：波形
d = np.load(RES / "ritz.npz"); t = np.arange(6001)*float(d["dt"])*1e3
fig, ax = plt.subplots(figsize=(8, 5.2), layout="constrained")
ax.plot(t, d["full"]*1e3, color=GY, lw=6, label="全部の自由度"); ax.plot(t, d["modal"]*1e3, color=BL, lw=2.5, label="固有モード 2 本"); ax.plot(t, d["ritz"]*1e3, "--", color=OR, lw=2.5, label="Ritz ベクトル 2 本")
ax.axhline(float(d["us"])*1e3, color="k", ls=":", lw=2, label="静解析のたわみ")
ax.set(xlabel="時間 [ms]", ylabel="押した点の変位 [μm]", xlim=(0, 10), ylim=(-3.4, .1)); ax.legend(loc="upper right")
save(fig, FIG / "07_Ritzの波形.png")

# 08 大変形の波形
d = np.load(RES / "nonlinear.npz"); N = json.loads((RES / "nonlinear.json").read_text())["rows"]
fig, ax = plt.subplots(figsize=(8, 5.2), layout="constrained"); t = d["t"]*1e3
ax.axvspan(0, .5, color="#eeeeee"); ax.text(.25, 2.75, "力を\nかける", ha="center", va="top", color=GY)
ax.plot(t, d["lin"], color=BL, label="線形"); ax.plot(t, d["u"], color=OR, label="大変形")
ax.set(xlabel="時間 [ms]", ylabel="中央の変位 [mm]", xlim=(0, 4), ylim=(-3.3, 4.3)); ax.legend(ncols=2, loc="upper right")
save(fig, FIG / "08_大変形の時刻歴.png")


# A1 1自由度を違う振動数で揺らす
def sdof(fig, k):
    axs = fig.subplots(1, 3)
    for ax, r, t in zip(axs, (.4, 1., 2.2), ("ゆっくり", "固有振動数と同じ", "速い")):
        h = 1 / (1 - r*r + 2j*.1*r); ph = 2*np.pi*k/24
        x0 = .32*np.cos(ph); x = .32*(abs(h)*np.cos(ph + np.angle(h)))*.55
        s = np.linspace(0, 1, 13); z = np.r_[0, 0, [.22, -.22]*4, .22, 0, 0]
        top, y = 3.2, x
        ax.plot(z, top + (y + .4 - top)*s, color=GY, lw=2.5); ax.plot([-.7, .7], [top, top], color="k", lw=5)
        ax.add_patch(plt.Rectangle((-.5, y - .4), 1, .8, fc=BL)); arrow(ax, (0, y - .5), (0, y - .5 - .9 - x0*1.6), OR)
        ax.axhline(0, color=GY, lw=1.5, ls=":"); ax.set(xlim=(-1, 1), ylim=(-3.1, 3.4), aspect="equal"); ax.set_title(t, fontsize=19); ax.axis("off")


if __name__ == "__main__":
    gif(FIG / "A1_共振.gif", sdof, range(24), (8, 5.6), 70, 48)
