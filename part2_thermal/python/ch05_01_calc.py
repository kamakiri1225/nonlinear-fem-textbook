"""第5章：熱膨張と熱応力。棒、温度の勾配、穴あき板、バイメタル、FrontISTR との比較"""
from common import *
S, AL = STEEL, ALUMI; dT = 80.; mat = lambda m: (m["E"], m["nu"], m["al"])
def fix(nodes, dim, **g):
    """g = {"0": 節点} の形で、方向ごとに変位 0 を決める"""
    return {int(n) * dim + int(d[1]): 0. for d, ns in g.items() for n in ns}
# ---- 5.2 棒 100×10×10 mm を 80 ℃ あたためる ----
X, el = grid(np.linspace(0, .1, 21), np.linspace(0, .01, 5), np.linspace(0, .01, 5)); up = np.full(len(X), dT); on = lambda i, v: np.where(abs(X[:, i] - v) < 1e-9)[0]
m = fem.Elastic(X, el, [mat(S)]); sym = dict(_1=on(1, 0), _2=on(2, 0))
u = m.solve(m.thermal(up), fix(X, 3, _0=on(0, 0), **sym)); s = m.stress(u, up); print("自由な棒 伸び", u[:, 0].max() * 1e6, "µm（手計算", S["al"] * dT * .1 * 1e6, "）応力の最大", abs(s).max(), "Pa")
u = m.solve(m.thermal(up), fix(X, 3, _0=np.r_[on(0, 0), on(0, .1)], **sym)); s = m.stress(u, up); print("両端を止めた棒 σx", s[..., 0].mean() / 1e6, "MPa（手計算", -S["E"] * S["al"] * dT / 1e6, "） 断面積 1 cm² の力", S["E"] * S["al"] * dT * 1e-4 / 1e3, "kN")
gapc = 5e-5; print("すき間 0.05 mm を残すと", -(S["al"] * dT - gapc / .1) * S["E"] / 1e6, "MPa")

# ---- 5.3 温度の勾配：まっすぐな勾配は応力を生まない ----
X, el = grid(np.linspace(0, .2, 41), np.linspace(0, .02, 9)); m = fem.Elastic(X, el, [mat(S)], kind="plane_stress", ic=True); y = X[:, 1] / .02
c = at(X, .1, 0); fx = {2 * at(X, 0, 0): 0., 2 * at(X, 0, 0) + 1: 0., 2 * at(X, .2, 0) + 1: 0.}; prof = {}
for tag, T in (("lin", 100 * y), ("quad", 100 * y**2)):
    u = m.solve(m.thermal(T), fx); s = m.stress(u, T); e = np.where(abs(X[el].mean(1)[:, 0] - .1025) < 1e-3)[0]; yy = X[el[e], 1].mean(1); ss = s[e][..., 0].mean(1); o = np.argsort(yy)
    th = -S["E"] * S["al"] * 100 * ((yy / .02)**2 - yy / .02 + 1 / 6) if tag == "quad" else 0 * yy; prof[tag] = np.array([yy[o], ss[o], th[o]]); print(tag, "中央断面の応力 MPa", ss[o].round(-3)[[0, 3, -1]] / 1e6, "理論", th[o][[0, 3, -1]] / 1e6, "反り µm", u[at(X, .1, 0), 1] * 1e6)

# ---- 5.4 穴あき板：あたためると穴は広がるか ----
r0 = .01; n, q = 24, 16; X, el = grid(np.linspace(0, 1, n + 1), np.linspace(0, np.pi / 2, q + 1)); th = X[:, 1]; out = .03 / np.maximum(np.cos(th), np.sin(th)); r = r0 + (out - r0) * X[:, 0]**1.5; X = np.column_stack([r * np.cos(th), r * np.sin(th)])
m = fem.Elastic(X, el, [mat(S)], kind="plane_stress"); up = np.full(len(X), dT); rim = np.where(abs(np.hypot(*X.T) - r0) < 1e-9)[0]; ax = lambda i: np.where(X[:, i] < 1e-9)[0]; e = np.where(np.isclose(X.max(1), .03))[0]
for tag, extra in (("自由", {}), ("外周を止めた", {int(n) * 2 + i: 0. for n in e for i in (0, 1)})):
    u = m.solve(m.thermal(up), {**fix(X, 2, _0=ax(0), _1=ax(1)), **extra}); print("穴あき板", tag, "穴の半径の変化 µm", (np.einsum("ij,ij->i", u[rim], X[rim]) / r0).mean() * 1e6, "（α ΔT r =", S["al"] * dT * r0 * 1e6, "）応力の最大", abs(m.stress(u, up)).max() / 1e6)

# ---- 5.5 バイメタル：鋼とアルミ、長さ 100 mm、厚さ 1 mm ずつ、幅 10 mm ----
def bimetal(nx, ny, ic):
    X, el = grid(np.linspace(0, .1, nx + 1), np.linspace(0, .01, 5), np.linspace(0, .002, 2 * ny + 1)); mid = (X[el].mean(1)[:, 2] > .001).astype(int)
    m = fem.Elastic(X, el, [mat(AL), mat(S)], mid, ic=ic); T = np.full(len(X), dT); root = np.where(X[:, 0] < 1e-9)[0]
    u = m.solve(m.thermal(T), fix(X, 3, _0=root, _1=root[X[root, 1] < 1e-9], _2=root[X[root, 2] < 1e-9])); return X, el, mid, u, m, T, root
tipz = lambda r: r[3][at(r[0], .1, .005, .001), 2] * 1e3                         # 先端の中央（合わせ目の高さ）
n_ = AL["E"] / S["E"]; kap = 6 * (AL["al"] - S["al"]) * dT * 4 / (.002 * (12 + (1 + n_) * (1 + 1 / n_))); print("ティモシェンコの曲率", kap, "1/m  先端", kap * .1**2 / 2 * 1e3, "mm")
for nx, ny in ((20, 1), (50, 2), (100, 4)):
    print(nx, "×", 2 * ny, [round(tipz(bimetal(nx, ny, ic)), 4) for ic in (False, True)], "mm（標準, 非適合モード）")
X, el, mid, u, m, T, root = bimetal(50, 2, False); nm = "009_bimetal"; hd = "008_bimetal_heat"
for d in (nm, hd): (FR / d).mkdir(parents=True, exist_ok=True)
g = dict(ROOT=root, RY=root[X[root, 1] < 1e-9], RZ=root[X[root, 2] < 1e-9], ALLN=np.arange(len(X)))
write_mesh(FR / hd / "model.msh", X, el, [heat_mat("ALUMI", AL), heat_mat("STEEL", S)], mid, ngrp=g); write_mesh(FR / nm / "model.msh", X, el, [solid_mat("ALUMI", AL), solid_mat("STEEL", S)], mid, ngrp=g)
heat_case(hd, "model.msh", f"!FIXTEMP\nALLN, {20 + dT}"); bc = "ROOT, 1, 1, 0.0\nRY, 2, 2, 0.0\nRZ, 3, 3, 0.0"
sec = lambda name, mode: (lambda p: p.write_text(p.read_text().replace("!SECTION, SECNUM=1, FORM361=FI\n", "".join(f"!SECTION, SECNUM={i}, FORM361={mode}\n" for i in (1, 2))), newline="\n"))(FR / name / "model.cnt")
def go(name, mode, drop=False):
    static_case(name, f"../{nm}/model.msh", bc, hd); sec(name, mode); p = FR / name / "model.cnt"
    if drop: p.write_text(p.read_text().replace("!INITIAL_CONDITION, TYPE=TEMPERATURE\nALL, 20.0\n", ""), newline="\n")
    run(name); return read_res(name, 1)
a, b_ = go(nm, "FI"); s = m.stress(u, T); print("FrontISTR 標準：先端", a["DISPLACEMENT"][at(X, .1, .005, .001), 2] * 1e3, "変位の差", abs(a["DISPLACEMENT"] - u).max(), "m  応力の差", abs(np.stack([b_[f"GaussSTRESS{i}"] for i in range(1, 9)], 1) - s).max(), "Pa / 最大", abs(s).max())
a2, b2 = go("010_bimetal_ic", "IC"); print("FrontISTR 非適合モード（既定）：先端", a2["DISPLACEMENT"][at(X, .1, .005, .001), 2] * 1e3)
a3, b3 = go("011_bimetal_no_initial", "FI", True); e = at(X[el].mean(1), .05, .005, .0005); print("初期温度を書かないと：変位の差", abs(a3["DISPLACEMENT"] - a["DISPLACEMENT"]).max(), "アルミの中央の σx", b3["GaussSTRESS1"][e, 0] / 1e6, "正しくは", b_["GaussSTRESS1"][e, 0] / 1e6, "ずれの式 -Eα T0/(1-2ν)", -AL["E"] * AL["al"] * 20 / (1 - 2 * AL["nu"]) / 1e6)
sn = fem.to_nodes(el, s, len(X)); l = np.where((abs(X[:, 0] - .05) < 1e-9) & (abs(X[:, 1] - .005) < 1e-9))[0]
ee = np.where((abs(X[el].mean(1)[:, 0] - .049) < 1.1e-3) & (abs(X[el].mean(1)[:, 1] - .00375) < 1e-5))[0]; ee = ee[np.argsort(X[el[ee]].mean(1)[:, 2])]
zz = np.concatenate([X[el[i]].mean(0)[2] + np.array([-1, 1]) * .00025 / np.sqrt(3) for i in ee[::1]]); si = np.stack([b2[f"GaussSTRESS{i}"] for i in range(1, 9)], 1)   # 非適合モードの応力
sz, s0 = (np.concatenate([[q[i][:4, 0].mean(), q[i][4:, 0].mean()] for i in ee]) for q in (si, s))
P = (AL["E"] + S["E"]) * .001**3 / 12 * kap * 2 / .002 / .001                    # ティモシェンコの式：軸方向の力 ÷ 厚さ
th = np.where(zz < .001, (-P - AL["E"] * kap * (zz - .0005)) / (1 - AL["nu"]), (P - S["E"] * kap * (zz - .0015)) / (1 - S["nu"]))   # 幅の方向にも同じだけ引っ張られるので 1/(1-ν) 倍
print("長手方向の応力 MPa  高さ", (zz * 1e3).round(3), "\n 標準", (s0 / 1e6).round(1), "\n 非適合", (sz / 1e6).round(1), "\n 板の式", (th / 1e6).round(1))
write_vtu(ROOT / "results/ch05/bimetal.vtu", X, el, dict(u=a2["DISPLACEMENT"], uz=a2["DISPLACEMENT"][:, 2] * 1e3))
save("ch05", lin=prof["lin"], quad=prof["quad"], bz=zz, bs=sz, bt=th)
