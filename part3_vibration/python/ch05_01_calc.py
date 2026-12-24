"""第5章：工作機械の動剛性。モード、主軸の先のコンプライアンス、設計の変更、FrontISTR との比較"""
import machine as mc
from vib import *
from machine import BOX, TIP, machine
Z = .03; names = ("x 左右", "y 前後", "z 上下"); fq = np.arange(20, 700.5, .5)
def solve(d=.05, box=None, n=20):
    old = dict(BOX); BOX.update(box or {}); X, el, pt, _, bot = machine(d); BOX.clear(); BOX.update(old); f, ph, M, K = modes(X, el, IRON, n, bot); tip = at(X, *TIP) if not box or "主軸" not in box else at(X, .5, .3, box["主軸"][4])
    fr = np.setdiff1d(np.arange(X.size), [3 * a + i for a in bot for i in range(3)]); lu = spl.splu(K[fr][:, fr].tocsc()); st = np.zeros((3, X.size))
    for i in range(3): e = np.zeros(X.size); e[3 * tip + i] = 1; st[i, fr] = lu.solve(e[fr])
    return dict(X=X, el=el, bot=bot, f=f, ph=ph, tip=tip, st=np.array([st[i, 3 * tip + i] for i in range(3)]), mass=M.sum() / 3)
def tipfrf(s, i, z=Z, f=fq):
    """主軸の先を i の向きに押し、同じ向きの動きを見る。足りない高いモードの分は静解析で補う"""
    a = s["ph"][:, s["tip"], i]; return frf(f, s["f"], z, a, a) + s["st"][i] - (a**2 / (2 * np.pi * s["f"])**2).sum()
S = solve(); S2 = solve(.025, n=8); print("節点", len(S["X"]), "質量 kg", S["mass"]); print("50 mm", S["f"][:8].round(1)); print("25 mm", S2["f"].round(1), "静 N/µm", 1e-6 / S2["st"])
print("25 mm の動剛性 N/µm（x, y, z）", [round(1e-6 / abs(tipfrf(S2, i)).max(), 1) for i in range(3)])
for i in range(6): print(i + 1, round(S["f"][i], 1), "先端", (S["ph"][i][S["tip"]] / abs(S["ph"][i]).max()).round(2))
G = [tipfrf(S, i) for i in range(3)]
for i in range(3):
    g = G[i]; a = S["ph"][:, S["tip"], i]; c = a**2 / (2 * np.pi * S["f"])**2; print(names[i], "静剛性 N/µm", round(1e-6 / S["st"][i], 1), "動剛性", round(1e-6 / abs(g).max(), 2), "at", fq[abs(g).argmax()], "倍", round(abs(g).max() / S["st"][i], 1), "実部の最小 µm/N", g.real.min() * 1e6, "at", fq[g.real.argmin()], "静的なたわみの内訳 %", (c[:8] / S["st"][i] * 100).round(1))
# ---- 設計の変更 ----
V = {"元の形": {}, "コラムの幅 400→600 mm": dict(コラム=(.2, .8, .5, .8, .3, 1.5)), "主軸頭の高さ 300→400 mm": dict(主軸頭=(.35, .65, .15, .5, .95, 1.35)), "主軸の長さ 250→150 mm": dict(主軸=(.4, .6, .2, .4, .8, .95))}; tab = []
for n, b in V.items():
    s = solve(box=b) if b else S; g = [tipfrf(s, i) for i in (0, 1)]; tab.append([1e-6 / s["st"][0], 1e-6 / s["st"][1], 1e-6 / abs(g[0]).max(), 1e-6 / abs(g[1]).max()]); print(n, "質量", round(s["mass"]), "f", s["f"][:3].round(1), "静 x,y", np.round(tab[-1][:2], 1), "動 x,y N/µm", np.round(tab[-1][2:], 2))
g = [tipfrf(S, i, 2 * Z) for i in (0, 1)]; tab.append([*tab[0][:2], 1e-6 / abs(g[0]).max(), 1e-6 / abs(g[1]).max()]); print("減衰比 3→6 %", np.round(tab[-1], 2))
# ---- FrontISTR ----
X, el, bot, tip = S["X"], S["el"], S["bot"], S["tip"]; NF = 20; ff, pf = fistr_eigen("034_machine_eigen", X, el, IRON, NF, bot); print("FrontISTR", ff[:8], "比", abs(ff / S["f"] - 1).max())
w1, w2 = 2 * np.pi * 80, 2 * np.pi * 400; al, be = np.linalg.solve([[1 / 2 / w1, w1 / 2], [1 / 2 / w2, w2 / 2]], [Z, Z]); print("レイリー", al, be); zr = al / 2 / (2 * np.pi * S["f"]) + be * 2 * np.pi * S["f"] / 2
nm = "035_machine_frf_y"; d = FR / nm; d.mkdir(parents=True, exist_ok=True); lo, hi, ns = 20, 500, 240
write_case(nm, f"!SOLUTION, TYPE=DYNAMIC\n!DYNAMIC\n11, 2\n{lo}, {hi}, {ns}, 100.0\n0.0, 0.01\n1, 1, {al:.10g}, {be:.10g}\n1, 2, {tip + 1}\n1, 0, 0, 0, 0, 0\n!EIGENREAD\n../034_machine_eigen/0.log\n1, {NF}\n!BOUNDARY\nFIX, 1, 3, 0.0\n!FLOAD, LOAD CASE=1\n{tip + 1}, 2, 1.0\n{LU}", "../034_machine_eigen/model.msh", [("result-in", "IN", "../034_machine_eigen/model.res")])
run(nm); R = np.array([(float(a), float(b)) for a, b in re.findall(r"(\S+)\s+\[Hz\]\s*:\s*(\S+)", (d / "solver.log").read_text())])
P3 = np.array([frf(R[:, 0], S["f"], zr, S["ph"][:, tip, i], S["ph"][:, tip, 1]) for i in range(3)]); mg = np.sqrt((abs(P3)**2).sum(0)); print("周波数応答 点", len(R), "最大 µm/N", R[:, 1].max() * 1e6, "差の最大 %", abs(R[:, 1] / mg - 1).max() * 100)
sh = pf / abs(pf).max((1, 2))[:, None, None]; write_vtu(ROOT / "results/ch05/machine.vtu", X, el, {f"m{i + 1}": sh[i] for i in range(6)} | {f"a{i + 1}": np.linalg.norm(sh[i], axis=1) for i in range(6)})
a = S["ph"][:, tip, 1]; save("ch05", R=R, mg=mg, fq=fq, G=np.array(G), f=S["f"], tab=np.array(tab), names=np.array([*V, "減衰比 3→6 %"]), zr=zr, al=al, be=be, tipx=S["ph"][:, tip, 0], tipy=a, st=S["st"], each=np.array([frf(fq, S["f"][i:i + 1], Z, a[i:i + 1], a[i:i + 1]) for i in range(8)]))
