"""7 章：同じ金具を、4 通りの支え方で解く。  python3 ch07_01_calc.py"""
import numpy as np
from bracket import bracket, W, ZM
from static3d import static
from fistr_solid import ROOT, write_vtu
E, nu, F, t = 205000., .3, 50., 3.
X, C, G = bracket(t); print(len(X), "節点", len(C), "要素")
fixed = lambda ids: {(i, k): 0. for i in ids for k in range(3)}; load = lambda s: {(i, 0): s * F / len(G["rim"]) for i in G["rim"]}
def move(u): return u[G["rim"], 0].mean() * 1e3           # 軸の穴のふちの平均の動き [µm]
def contact(name, base, s, floor, n=40):
    """床に当たる節点を探す。もぐったら止め、床から引っぱられたら放す。変わらなくなったら終わり"""
    on = np.zeros(len(floor), bool)
    for it in range(n):
        u, r, st, m = static(name, X, C, E, nu, base | {(i, 2): 0. for i in floor[on]}, load(s)); new = np.where(on, r[floor, 2] > 0, u[floor, 2] < -1e-9)
        if (new == on).all(): return u, r, st, m, on, it + 1
        on = new
    raise RuntimeError("決まらない")
A = {}
for key, name, ids in (("a", "071_bottom_fixed", G["floor"]), ("b", "072_hole_fixed", G["hole"]), ("c", "073_washer_fixed", G["washer"])):
    u, r, s, m = static(name, X, C, E, nu, fixed(ids), load(1)); A[key] = (u, s, m); print(name, f"軸の動き {move(u):.1f} µm  曲げの内側の応力 {m[G['bend']].max():.1f}  全体の最大 {m.max():.1f} MPa（場所 {X[m.argmax()].round(1)}）  反力 {r.sum(0).round(2)}  いちばん下がる床面 {u[G['floor'], 2].min() * 1e3:.1f} µm")
free = np.setdiff1d(G["floor"], G["washer"])
for key, s in (("d+", 1), ("d-", -1)):
    u, r, st, m, on, it = contact(f"074_contact_{'push' if s > 0 else 'pull'}", fixed(G["washer"]), s, free); A[key] = (u, st, m); print(f"床あり 向き {s:+d}  軸の動き {move(u):.1f} µm  曲げの内側 {m[G['bend']].max():.1f}  最大 {m.max():.1f} MPa  床に当たる節点 {on.sum()}/{len(free)}（{it} 回） 当たる x {X[free[on], 0].min():.1f}〜{X[free[on], 0].max():.1f}  床の力 {r[free[on], 2].sum():.1f} N")
I = W * t**3 / 12; a = ZM - t / 2; print(f"手計算  腕 {a} mm  立てた板だけ {F * a**3 / (3 * E * I) * 1e3:.1f} µm")
for Lb in (30 - 4.5 - t / 2, 30 - t / 2): print(f"   底の板 {Lb} mm も曲がる {(F * a**3 / 3 + F * a * a * Lb) / (E * I) * 1e3:.1f} µm")
rn = t / np.log(2); rc = 4.5; print(f"応力  M = {F * a:.0f} N·mm  平らな板の式 {F * a / (W * t * t / 6):.1f}  曲がった板の式 {F * a * (rn - 3) / (W * t * (rc - rn) * 3):.1f} MPa")
print("ボルトの位置（床なし、座金で固定）"); B = []
for b in (20, 25, 30, 35):
    x2, c2, g2 = bracket(t, bolt=b); u, r, s, m = static("075_bolt_position", x2, c2, E, nu, {(i, k): 0. for i in g2["washer"] for k in range(3)}, {(i, 0): F / len(g2["rim"]) for i in g2["rim"]}); B.append((b, u[g2["rim"], 0].mean() * 1e3)); print(B[-1])
np.savez(ROOT / "results/ch07/calc.npz", B=np.array(B))
for k, (u, s, m) in A.items(): write_vtu(ROOT / f"results/ch07/{k.replace('+', 'p').replace('-', 'm')}.vtu", X, C, dict(u=u, ux=u[:, 0] * 1e3, mises=m))
# ものさし：根元が少し回ると、たわみがどれだけ増えるか
L, EI = 250., 200000. * 25 / 12
for th in (0, .001, .002, .005): print(f"根元が 1 N·m あたり {th} rad 回る: 10 枚（0.471 N）で {.0048 * 9.81 * 10 * (L**3 / (3 * EI) + L * L * th / 1000):.2f} mm")
