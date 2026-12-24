"""第7章：工作機械の熱変位。主軸の発熱、部品ごとの寄与、室温の変化、温度センサーでの補正、FrontISTR との比較"""
from common import *
from machine import *
import scipy.sparse as sp, scipy.sparse.linalg as spl
m, h, P = IRON, 8., 100.; names = list(BOX)
def build(d):
    X, el, pt, air, bot = machine(d); s = pt[air[0]] == 3; src = tuple(a[s] for a in air); A = fem.face_mass(X, src[2])[0].sum()
    H, one = fem.film(X, air[2], h, 1.); return dict(X=X, el=el, pt=pt, air=air, bot=bot, src=src, A=A, H=H, one=one, q=fem.flux(X, src[2], P / A), Kc=fem.conduction(X, el, m["k"]), C=fem.capacity(X, el, m["rho"] * m["c"]), tip=at(X, *TIP))
def structure(g):
    g["M"] = fem.Elastic(g["X"], g["el"], [(m["E"], m["nu"], m["al"])], ic=True); fx = np.array([3 * n + i for n in g["bot"] for i in range(3)]); fr = np.setdiff1d(np.arange(g["M"].n), fx); g["fr"] = fr
    g["lu"] = spl.splu(g["M"].K[fr][:, fr].tocsc()); return g
def deform(g, dT):
    u = np.zeros(g["M"].n); u[g["fr"]] = g["lu"].solve(g["M"].thermal(dT)[g["fr"]]); return u.reshape(-1, 3)
# ---- 7.2 主軸 100 W、定常 ----
for d in (.05, .025):
    g = structure(build(d)); T = fem.solve(g["Kc"] + g["H"], g["q"] + 20 * g["one"], {n: 20. for n in g["bot"]}); u = deform(g, T - 20)
    print(f"要素 {d * 1e3:.0f} mm 節点 {len(g['X'])} 最高 {T.max():.2f} ℃ 主軸の先 [µm]", u[g["tip"]] * 1e6)
    if d == .05: G, Ts, us = g, T, u
g = G; X, el, tip = g["X"], g["el"], g["tip"]
print("発熱面積", g["A"], "熱流束", P / g["A"]); Qa = (g["H"] @ Ts - 20 * g["one"]).sum(); print("空気へ", Qa, "W 床へ", P - Qa, "W")
# ---- 7.3 影響の地図：節点の温度 1 ℃ が主軸の先を何 µm 動かすか ----
def sens(i):
    """K a = e を 1 回だけ解く（随伴法）。先端の変位 = S・(T-20)"""
    e = np.zeros(g["M"].n); e[3 * tip + i] = 1; a = np.zeros(g["M"].n); a[g["fr"]] = g["lu"].solve(e[g["fr"]]); ae = a[g["M"].conn]; M = g["M"]
    ai = -np.einsum("eij,ej->ei", M.cond[0], ae); full = np.concatenate([ae, ai], 1); r = 0          # 非適合モードの分も入れる
    for N, B, w in M.gp:
        r = r + np.einsum("ea,eia,eij,ej,e->e", full, B, M.D, M.m, w, optimize=True)[:, None] * N
    return r
Se = {i: sens(i) for i in (1, 2)}; S = {i: fem.add(el, Se[i], len(X)) for i in Se}
print("影響の地図で求めた先端", {i: S[i] @ (Ts - 20) * 1e6 for i in S}, "直接", us[tip] * 1e6)
for i, n in ((1, "前後 y"), (2, "上下 z")): print(n, {names[p]: round((Se[i][g["pt"] == p] * (Ts - 20)[el[g["pt"] == p]]).sum() * 1e6, 1) for p in range(4)})
# ---- 発熱の場所を変える：それぞれ 50 W（熱が入る面だけを変え、空気と床は同じ）----
on = lambda c: pick(X, g["air"], c); e9 = 1e-9; src2 = {"主軸の軸受": g["src"], "主軸モーター（主軸頭の上）": on(lambda p: (p[:, 2] > 1.25 - e9) & (p[:, 1] < .5) & (p[:, 2] < 1.26)),
    "送りねじ・案内面（コラムの前）": on(lambda p: (abs(p[:, 1] - .5) < e9) & (p[:, 2] > .3)), "テーブルの案内面・切りくず（ベッドの上）": on(lambda p: (abs(p[:, 2] - .3) < e9) & (p[:, 1] < .5)), "制御盤・油圧（コラムの後ろ）": on(lambda p: (p[:, 1] > .8 - e9) & (p[:, 2] > .3))}
where = {}
for k, s in src2.items():
    A = fem.face_mass(X, s[2])[0].sum(); v = fem.solve(g["Kc"] + g["H"], fem.flux(X, s[2], 50 / A) + 20 * g["one"], {n: 20. for n in g["bot"]}) - 20; where[k] = (S[1] @ v * 1e6, S[2] @ v * 1e6); print("50 W の場所", k, f"面積 {A:.3f} m² 最高 +{v.max():.1f} ℃ 先端 y {where[k][0]:.1f} z {where[k][1]:.1f} µm")
# ---- 7.4 時間の変化 ----
dt = 120.; fx = {n: 20. for n in g["bot"]}; K = g["Kc"] + g["H"]
def hist(power, room, hours, T0=20.):
    f = lambda t: g["q"] * power(t / 3600) + g["one"] * room(t / 3600); return fem.transient(g["C"], K, f, np.full(len(X), T0), dt, int(hours * 30), 1.0, fx, 5)
warm = hist(lambda t: 1. * (t <= 8), lambda t: 20., 16); tw = np.arange(len(warm)) * dt * 5 / 3600; d = lambda H: np.array([(H - 20) @ S[1], (H - 20) @ S[2]]).T * 1e6; dw = d(warm)
print("暖機 [h, y, z µm, 主軸 ℃]", [(h_, *dw[int(h_ * 6)].round(1), round(warm[int(h_ * 6), tip], 1)) for h_ in (.5, 1, 2, 4, 8, 9, 12, 16)]); print("定常の 95 % になる時刻 z", tw[np.argmax(abs(dw[:, 1]) > .95 * abs(us[tip, 2] * 1e6))] if (abs(dw[:49, 1]) > .95 * abs(us[tip, 2] * 1e6)).any() else "8 h では届かない")
rf = lambda t: 20 + 8 * np.interp(t, [0, 1, 6, 7], [0, 1, 1, 0]); room = hist(lambda t: 0., rf, 16); dr = d(room); print("室温 20→28→20 ℃ [h, y, z]", [(h_, *dr[int(h_ * 6)].round(1)) for h_ in (1, 2, 4, 6, 8, 12, 16)])
# ---- 7.5 温度センサーで補正 ----
sen = dict(主軸=(.5, .2, .8), 主軸頭=(.5, .15, 1.1), コラム前=(.5, .5, .6), コラム後=(.5, .8, .9), ベッド=(.5, 0, .2)); sn = [at(X, *p) for p in sen.values()]; print("センサーの位置", [X[n].tolist() for n in sn])
rng = np.random.default_rng(1); mix_p = lambda t: np.interp(t, [0, .01, 3, 3.01, 5, 5.01, 9, 9.01], [0, .6, .6, 0, 0, 1, 1, 0]); mix = hist(mix_p, lambda t: 20 + 3 * np.sin(2 * np.pi * t / 24), 16); dm = d(mix); noise = lambda n: rng.normal(0, .1, (n, len(sn)))
Z = {k: v[:, sn] - 20 + noise(len(v)) for k, v in (("warm", warm), ("room", room), ("mix", mix))}; D = dict(warm=dw[:, 1], room=dr[:, 1], mix=dm[:, 1]); rms = lambda e: float(np.sqrt((e**2).mean())); cor = {}
for tag, cols, tr in (("主軸の 1 点、暖機だけで決める", [0], ["warm"]), ("5 点、暖機だけで決める", [0, 1, 2, 3, 4], ["warm"]), ("5 点、暖機と室温で決める", [0, 1, 2, 3, 4], ["warm", "room"])):
    A = np.concatenate([Z[k][:, cols] for k in tr]); b = np.concatenate([D[k] for k in tr]); c = np.linalg.lstsq(A, b, rcond=None)[0]; e = {k: D[k] - Z[k][:, cols] @ c for k in D}; cor[tag] = e
    print(tag, "係数", c.round(2), "残りの誤差 rms µm", {k: round(rms(v), 2) for k, v in e.items()})
print("補正なしの rms", {k: round(rms(v), 2) for k, v in D.items()})
# ---- 7.6 FrontISTR ----
h1, h2, s1 = "014_machine_heat", "015_machine_warmup", "016_machine_disp"
for n in (h1, s1): (FR / n).mkdir(parents=True, exist_ok=True)
write_mesh(FR / h1 / "model.msh", X, el, [heat_mat("IRON", m)], ngrp=dict(FLOOR=g["bot"]), sgrp=dict(AIR=g["air"], SPINDLE=g["src"])); write_mesh(FR / s1 / "model.msh", X, el, [solid_mat("IRON", m)], ngrp=dict(FLOOR=g["bot"]))
bc = f"!SFLUX\nSPINDLE, {P / g['A']:.10g}\n!SFILM\nAIR, {h}, 20.\n!FIXTEMP\nFLOOR, 20."
heat_case(h1, "model.msh", bc); Tf = temp(h1, 1); heat_case(h2, f"../{h1}/model.msh", bc, dt, 28800., 1.0, 20., 30); Tw = np.array([temp(h2, i) for i in range(0, 241, 30)])
static_case(s1, "model.msh", "FLOOR, 1, 3, 0.0", h1, 1, fi=False); q = read_res(s1, 1)[0]["DISPLACEMENT"]; print("FrontISTR 最高", Tf.max(), "先端 µm", q[tip] * 1e6, "差 温度", abs(Tf - Ts).max(), "暖機の温度", abs(Tw - warm[:49:6]).max(), "変位 µm", abs(q - us).max() * 1e6)
for i, T in enumerate(Tw): write_vtu(ROOT / f"results/ch07/warm_{i}.vtu", X, el, dict(T=T, u=deform(g, T - 20)))
write_vtu(ROOT / "results/ch07/steady.vtu", X, el, dict(T=Tf, u=q))
vol = fem.add(el, np.full(el.shape, .05**3 / 8), len(X)); write_vtu(ROOT / "results/ch07/sens.vtu", X, el, dict(Sz=S[2] / vol * 1e6 / 1e3, Sy=S[1] / vol * 1e6 / 1e3)); print("影響の地図の範囲 [µm/℃ / 1000 cm³]", (S[2] / vol * 1e3).min(), (S[2] / vol * 1e3).max())
np.savez_compressed(ROOT / "results/ch07/for_02.npz", X=X, el=el, pt=g["pt"], bot=g["bot"], tip=tip, Ts=Ts, Sy=S[1], Sz=S[2], Sey=Se[1], Sez=Se[2], sn=sn, **{f"Z_{k}": v for k, v in Z.items()}, **{f"D_{k}": v for k, v in D.items()})   # ch07_02 で使う
save("ch07", where=np.array(list(where.values())), wname=np.array(list(where)), tw=tw, dw=dw, dr=dr, dm=dm, Tw=warm[:, sn], Tr=room[:, sn], roomT=np.array([rf(t) for t in tw]), names=np.array(list(sen)), **{f"c{i}_{k}": v for i, e in enumerate(cor.values()) for k, v in e.items()})
