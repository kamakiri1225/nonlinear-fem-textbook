"""桶の水の昇温を手計算の式で描き、どの条件が水温を左右するかを調べる。

  python ch03_bucket_influence.py   → ../fig/ch03/bucket_*.png と bucket_influence.csv
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parents[1] / "fig/ch03"
A_TOP, A_SIDE, A_BOTTOM = 0.0144, 0.01512, 0.014651      # 面積 [m2]
C_WATER = 4200                                            # 比熱 [J/(kg K)]
NAMES = ["ヒーターの熱", "水の量", "水面の熱伝達率", "側面・底面の熱伝達率", "室温"]
MEAN = np.array([15, 0.288, 55, 10, 27.6])                # P [W], m [kg], h_top, h, Ta
SD = np.array([1.5, 0.0144, 11, 3, 1.0])                  # ばらつきの仮定（標準偏差）
COLOR = ["#d84315", "#0277bd", "#00796b", "#7b1fa2", "#2e7d32"]


def parts(x):
    P, m, ht, h, Ta = np.asarray(x, float).T
    G = ht*A_TOP + h*(A_SIDE + A_BOTTOM)                  # 温度差 1 ℃ で逃げる熱 [W/K]
    return P, m*C_WATER, G, Ta


def tau(x):  P, C, G, Ta = parts(x); return C/G
def tmax(x): P, C, G, Ta = parts(x); return Ta + P/G
def temp(x, t):
    P, C, G, Ta = parts(x)
    return Ta + P/G*(1 - np.exp(-t*G/C))                  # 初めの水温は室温と同じ


plt.rcParams.update({"font.family": ["Meiryo", "Yu Gothic"], "font.size": 15,
                     "axes.spines.right": False, "axes.spines.top": False, "axes.grid": True, "grid.alpha": .22})
exp = np.genfromtxt(out/"cup_comparison.csv", delimiter=",", names=True)
print("cup_comparison の列", exp.dtype.names)
P, C, G, Ta = parts(MEAN)
print(f"G={G:.4f} W/K  C={C:.1f} J/K  tau={C/G:.0f} s={C/G/60:.1f} min  Tmax={Ta+P/G:.2f}  T35={temp(MEAN,2100):.2f}  slope={P/C*60:.2f} K/min")

# 1. 手計算の温度グラフ
t = np.linspace(0, 6600, 400)
fig, ax = plt.subplots(figsize=(9, 5.4), layout="constrained")
ax.plot(t/60, temp(MEAN, t), color="#006ba3", lw=3.5)
ax.plot([0, 35], [Ta, Ta+P/C*2100], color="#777", ls=":", lw=2.5)
ax.plot(35, temp(MEAN, 2100), "s", color="#006ba3", ms=10); ax.text(36, temp(MEAN, 2100)-1.9, f"35 分後 {temp(MEAN, 2100):.1f} ℃", color="#006ba3", weight="bold")
ax.axhline(tmax(MEAN), color="#b23b00", ls="--", lw=2)
T1 = temp(MEAN, C/G)
ax.plot([C/G/60]*2, [26, T1], color="#00796b", ls="--", lw=2); ax.plot(C/G/60, T1, "o", color="#00796b", ms=10)
ax.text(60, tmax(MEAN)+.7, f"最高温度 {tmax(MEAN):.1f} ℃", color="#b23b00", weight="bold")
ax.text(C/G/60+1.5, T1-4.6, f"時定数 {C/G/60:.1f} 分\n上がり幅の 63 %", color="#00796b", weight="bold")
ax.text(37, 52.5, "熱が逃げないとき 53.6 ℃", color="#555", weight="bold")
ax.text(80, 38.6, "手計算の水温", color="#006ba3", weight="bold")
ax.set(xlim=(0, 110), ylim=(26, 56), xlabel="加熱を始めてからの時間 [分]", ylabel="水温 [℃]")
fig.savefig(out/"bucket_hand.png", dpi=150); plt.close(fig)

# 2. 条件を一つだけ変える
fig, axs = plt.subplots(3, 1, figsize=(9, 12.5), sharex=True, layout="constrained")
for ax, k, vals, title, f in zip(axs, (0, 1, 2), ((10, 15, 20), (.144, .288, .432), (30, 55, 80)),
        ("ヒーターの熱を変える", "水の量を変える", "水面の熱伝達率を変える"),
        (lambda v: f"{v:g} W", lambda v: f"{v*1000:.0f} mL", lambda v: f"h = {v:g}")):
    for v, c, ls in zip(vals, ("#5fa8d3", "#006ba3", "#d84315"), ("--", "-", "-.")):
        x = MEAN.copy(); x[k] = v
        ax.plot(t/60, temp(x, t), color=c, ls=ls, lw=3, label=f"{f(v)}\n時定数 {tau(x)/60:.0f} 分")
        ax.plot(tau(x)/60, temp(x, tau(x)), "o", color=c, ms=10)
        print(title, v, f"tau={tau(x)/60:.1f} min Tmax={tmax(x):.1f}")
    ax.set_title(title, weight="bold"); ax.set(xlim=(0, 110), ylim=(27, 51), ylabel="水温 [℃]")
    ax.legend(loc="center left", bbox_to_anchor=(1, .5), frameon=False, fontsize=15)
axs[2].set_xlabel("加熱を始めてからの時間 [分]")
fig.savefig(out/"bucket_vary.png", dpi=130); plt.close(fig)

# 3. 影響度：一つずつ標準偏差だけ動かす
up = np.array([temp(MEAN+SD*np.eye(5)[i], 2100)-temp(MEAN, 2100) for i in range(5)])
dn = np.array([temp(MEAN-SD*np.eye(5)[i], 2100)-temp(MEAN, 2100) for i in range(5)])
def share(tt):
    d = np.array([(temp(MEAN+1e-4*MEAN*np.eye(5)[i], tt)-temp(MEAN-1e-4*MEAN*np.eye(5)[i], tt))/(2e-4*MEAN[i])*SD[i] for i in range(5)])
    return d**2/(d**2).sum(axis=0)
def share_of(f):
    d = np.array([(f(MEAN+1e-4*MEAN*np.eye(5)[i])-f(MEAN-1e-4*MEAN*np.eye(5)[i]))/(2e-4*MEAN[i])*SD[i] for i in range(5)])
    return d**2/(d**2).sum()
print("±SD の変化", dict(zip(NAMES, np.round(np.c_[dn, up], 2).tolist())))
for m in (5, 10, 35, 110): print(m, "分の割合 %", np.round(share(m*60.)*100, 1))
print("時定数の割合", np.round(share_of(tau)*100, 1), "最高温度の割合", np.round(share_of(tmax)*100, 1))
o = np.argsort(np.maximum(abs(up), abs(dn)))
fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
for j, i in enumerate(o):
    ax.barh(j, up[i], color=COLOR[i], height=.6); ax.barh(j, dn[i], color=COLOR[i], height=.6, alpha=.45)
    for v, s in ((up[i], "大きく"), (dn[i], "小さく")):
        ax.text(v+(.05 if v > 0 else -.05), j, f"{v:+.1f} ℃", va="center", ha="left" if v > 0 else "right", weight="bold")
lab = ["ヒーターの熱\n±1.5 W", "水の量\n±14 mL", "水面の熱伝達率\n±11", "側面・底面の\n熱伝達率 ±3", "室温\n±1 ℃"]
ax.set_yticks(range(5), [lab[i] for i in o]); ax.axvline(0, color="#333", lw=1.5); ax.grid(axis="y", visible=False)
ax.set(xlim=(-2, 2.1), xlabel="35 分後の水温の変化 [℃]")
ax.set_title("濃い色は値を大きく、薄い色は小さくしたとき", fontsize=15)
fig.savefig(out/"bucket_tornado.png", dpi=150); plt.close(fig)
tt = np.linspace(30, 6600, 200); sh = np.array([share(v) for v in tt]).T*100
fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
ax.stackplot(tt/60, sh, colors=COLOR, alpha=.85); base = np.cumsum(np.vstack([np.zeros(200), sh]), axis=0)
ax.set(xlim=(.5, 110), ylim=(0, 100), xlabel="加熱を始めてからの時間 [分]", ylabel="水温のばらつきへの影響 [%]")
np.savetxt(out/"bucket_influence.csv", np.c_[tt, sh.T], delimiter=",", fmt="%.4f", comments="",
           header="time_s,heater_pct,water_pct,h_top_pct,h_side_bottom_pct,ambient_pct")
for i, m in ((0, 45), (2, 88), (3, 88), (4, 9), (1, 14)):
    k = np.argmin(abs(tt/60-m)); y = (base[i, k]+base[i+1, k])/2
    if sh[i, k] > 7: ax.text(m, y, NAMES[i], color="white", weight="bold", ha="center", va="center")
ax.annotate("水の量", (14, 34), (3, 12), color="#0277bd", weight="bold", bbox=dict(fc="white", ec="#0277bd"), arrowprops=dict(color="#0277bd", arrowstyle="-", lw=2))
fig.savefig(out/"bucket_share.png", dpi=150); plt.close(fig)

# 4. 測った水温から、原因の値を見直す（ベイズ推定。乱数で作った条件に重みを付ける）
rng = np.random.default_rng(1)
X = MEAN + SD*rng.standard_normal((400000, 5)); X = X[(X > 0).all(axis=1)]
print("予測の35分", temp(X, 2100).mean(), temp(X, 2100).std())
SIG = 0.5                                                 # 温度計と式のずれの仮定 [℃]
def post(obs):
    w = np.exp(-.5*sum(((temp(X, s)-y)/SIG)**2 for s, y in obs)); w /= w.sum()
    mu = w@X; sd = np.sqrt(w@(X-mu)**2); cor = (w*((X[:, 0]-mu[0])*(X[:, 2]-mu[2]))).sum()/sd[0]/sd[2]
    Tn = temp(X, 2100); mt = w@Tn
    return mu, sd, 1/(w**2).sum(), cor, mt, np.sqrt(w@(Tn-mt)**2)
for name, obs in (("35分だけ", [(2100, 40.1)]), ("10分と35分", [(600, 32.2), (2100, 40.1)])):
    mu, sd, n, cor, mt, st = post(obs)
    print(name, "平均", np.round(mu, 3), "標準偏差", np.round(sd, 3), "有効数", int(n), "P-h相関", round(cor, 2), "T35", round(mt, 2), round(st, 2))

# 5. 何を測ると、原因の値の幅が縮むか（式を平均のまわりで直線とみなした計算）
def jac(s):
    return np.array([(temp(MEAN+.01*SD*np.eye(5)[i], s)-temp(MEAN-.01*SD*np.eye(5)[i], s))/.02 for i in range(5)])  # SD あたり
def width(times, extra=()):
    A = np.eye(5)
    for s in times: j = jac(float(s)); A += np.outer(j, j)/SIG**2
    for i, sd in extra: A[i, i] += (SD[i]/sd)**2
    return np.sqrt(np.diag(np.linalg.inv(A)))*100
bars = [("水温だけを測る（10 分と 35 分）", width((600, 2100)), "#90a4ae"),
        ("電力と室温も測る", width((600, 2100), ((0, .15), (4, .2))), "#d84315")]
fig, ax = plt.subplots(figsize=(10, 5.6), layout="constrained")
for j, (name, w, c) in enumerate(bars):
    print(name, np.round(w, 0))
    y = np.arange(5)[::-1] + (.2 if j == 0 else -.2)
    ax.barh(y, w, height=.38, color=c, label=name)
    for a, b in zip(y, w): ax.text(b-1, a, f"{b:.0f}", va="center", ha="right", weight="bold", color="black" if j == 0 else "white")
ax.axvline(100, color="#333", ls="--", lw=2); ax.text(101, 4.45, "測る前", weight="bold")
ax.set_yticks(np.arange(5)[::-1], ["ヒーターの熱", "水の量", "水面の\n熱伝達率", "側面・底面の\n熱伝達率", "室温"]); ax.grid(axis="y", visible=False)
ax.set(xlim=(0, 118), ylim=(-.6, 4.8), xlabel="原因の値の幅（測る前を 100 とする）")
fig.legend(loc="outside upper center", ncols=2, frameon=False)
fig.savefig(out/"bucket_update.png", dpi=150); plt.close(fig)
