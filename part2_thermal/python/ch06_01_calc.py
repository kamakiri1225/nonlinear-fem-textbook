"""第6章：熱い流体を急に流した管。温度の変化 → 応力の変化。いちばん危ない時刻を探す"""
from common import *
m_ = STEEL; ri, ro, Ti, hi, ho = .05, .08, 300., 5000., 10.; E, nu, a = m_["E"], m_["nu"], m_["al"]
def model(nr, nt=12, z=.002):
    s = np.linspace(0, 1, nr + 1); X, el = grid(ri + (ro - ri) * s**1.3, np.linspace(0, np.pi / 2, nt + 1), np.array([0, z])); r, t = X[:, 0].copy(), X[:, 1].copy()
    return np.column_stack([r * np.cos(t), r * np.sin(t), X[:, 2]]), el, r
def heat(X, el, r):
    of = outer_faces(el); c = np.hypot(X[of[2]].mean(1)[:, 0], X[of[2]].mean(1)[:, 1]); nz = np.ptp(X[of[2]][..., 2], axis=1) > 1e-9
    rr = r[of[2]]; I = tuple(v[nz & (rr.max(1) < ri + 1e-9)] for v in of); O = tuple(v[nz & (rr.min(1) > ro - 1e-9)] for v in of)
    Hi, f1 = fem.film(X, I[2], hi, Ti); Ho, f2 = fem.film(X, O[2], ho, 20.); return I, O, fem.capacity(X, el, m_["rho"] * m_["c"]), fem.conduction(X, el, m_["k"]) + Hi + Ho, f1 + f2
def struct(X, el):
    M = fem.Elastic(X, el, [(E, nu, a)]); on = lambda c: np.where(c)[0]
    fx = {**{3 * n: 0. for n in on(X[:, 0] < 1e-9)}, **{3 * n + 1: 0. for n in on(X[:, 1] < 1e-9)}, **{3 * n + 2: 0. for n in range(len(X))}}; return M, fx     # z は全部止める（長い管）
def hoop(X, el, s):
    """要素の中の積分点の応力を、周方向 σθ に直す。返すのは半径と σθ, σz"""
    xg = np.stack([X[el].transpose(0, 2, 1) @ fem.shape(p)[0] for p in fem.gauss(3)], 1); t = np.arctan2(xg[..., 1], xg[..., 0]); c, q = np.cos(t), np.sin(t)
    return np.hypot(xg[..., 0], xg[..., 1]), s[..., 0] * q**2 + s[..., 1] * c**2 - 2 * s[..., 3] * q * c, s[..., 2]
# ---- 6.2 定常：理論（平面ひずみの厚肉円筒）----
def theory(r, T, rg):
    """半径 rg での温度 T から、つり合いで決まる σθ（積分は台形則）。内外の面に圧力はない"""
    d = T - 20.; I = np.concatenate([[0], np.cumsum((d[1:] * rg[1:] + d[:-1] * rg[:-1]) / 2 * np.diff(rg))]); Ir = np.interp(r, rg, I); t = np.interp(r, rg, d)
    return E * a / (1 - nu) / r**2 * ((r**2 + ri**2) / (ro**2 - ri**2) * I[-1] + Ir - t * r**2)
X, el, r = model(20); I, O, C, K, f = heat(X, el, r); Ts = fem.solve(K, f); M, fx = struct(X, el); st = lambda T: M.stress(M.solve(M.thermal(T - 20.), fx), T - 20.)
rg, sg, sz = hoop(X, el, st(Ts)); rr = np.linspace(ri, ro, 2001)
R = 1 / hi / ri + np.log(ro / ri) / m_["k"] + 1 / ho / ro; Q = (Ti - 20) / R; Te = Ti - Q / hi / ri - Q * np.log(rr / ri) / m_["k"]; print("定常 内面", Te[0], "外面", Te[-1], "有限要素", Ts.max(), Ts.min(), "σθ 最大の差 MPa", abs(sg - theory(rg, Te, rr)).max() / 1e6, "定常の σθ の範囲", sg.min() / 1e6, sg.max() / 1e6)
# ---- 6.3 非定常 ----
dt, n = .5, 240; T = fem.transient(C, K, f, np.full(len(X), 20.), dt, n, 1.0); t = np.arange(n + 1) * dt; one = np.argsort(rg.ravel()); e_in, e_out = rg.min(), rg.max(); H = []
for Tk in T:
    g, s, z = hoop(X, el, st(Tk)); H.append((s[g < e_in + 1e-6].mean(), s[g > e_out - 1e-6].mean(), z[g < e_in + 1e-6].mean()))
H = np.array(H) / 1e6; i, o = int(H[:, 0].argmin()), int(H[:, 1].argmax()); print("内面の σθ がいちばん低い時刻", t[i], "s", H[i, 0], "MPa  外面の最大", t[o], "s", H[o, 1], "MPa  120 s", H[-1], "その時の内外の温度", T[i].max(), T[i].min())
line = np.where((X[:, 1] < 1e-9) & (X[:, 2] < 1e-9))[0]; line = line[np.argsort(X[line, 0])]
ck = theory(rg, T[i][line], X[line, 0]); print("その時刻の理論（温度は有限要素）との差（要素の平均どうし）", abs((hoop(X, el, st(T[i]))[1] - ck).mean(1)).max() / 1e6)
for nr in (5, 10, 20, 40):
    x_, e_, r_ = model(nr); _, _, C_, K_, f_ = heat(x_, e_, r_); T_ = fem.transient(C_, K_, f_, np.full(len(x_), 20.), dt, i, 1.0)[-1]; M_, fx_ = struct(x_, e_); g_, s_, _ = hoop(x_, e_, M_.stress(M_.solve(M_.thermal(T_ - 20), fx_), T_ - 20))
    l_ = np.where((x_[:, 1] < 1e-9) & (x_[:, 2] < 1e-9))[0]; l_ = l_[np.argsort(x_[l_, 0])]; print("半径方向", nr, "分割：内面の温度", T_[l_[0]], "積分点の最小", s_.min() / 1e6, "内面の理論式", theory(np.array([ri]), T_[l_], x_[l_, 0]) / 1e6)
# 流す温度をゆっくり上げると
def ramp(tr):
    g = lambda s: f0 + f1 * min(s / tr, 1); If, Of = I, O; _, a1 = fem.film(X, If[2], hi, 1.); _, a2 = fem.film(X, Of[2], ho, 20.); f0 = a1 * 20. + a2; f1 = a1 * (Ti - 20.); N = int((tr + 40) / .5)
    q = fem.transient(C, K, g, np.full(len(X), 20.), .5, N, 1.0, every=2); return min(theory(np.array([ri]), v[line], X[line, 0])[0] for v in q) / 1e6
rp = [(tr, ramp(tr)) for tr in (.5, 10, 30, 60, 120, 300)]; print("昇温にかける時間と、内面の σθ の最小 [MPa]", np.round(rp, 1).tolist())
# ---- 6.5 FrontISTR ----
h, s_ = "012_pipe_heat", "013_pipe_stress"
for d in (h, s_): (FR / d).mkdir(parents=True, exist_ok=True)
write_mesh(FR / h / "model.msh", X, el, [heat_mat("STEEL", m_)], sgrp=dict(HOT=I, AIR=O)); on = lambda c: np.where(c)[0]
write_mesh(FR / s_ / "model.msh", X, el, [solid_mat("STEEL", m_)], ngrp=dict(SX=on(X[:, 0] < 1e-9), SY=on(X[:, 1] < 1e-9), SZ=np.arange(len(X))))
heat_case(h, "model.msh", f"!SFILM\nHOT, {hi}, {Ti}\nAIR, {ho}, 20.", dt, 120., 1.0, 20.); print("FrontISTR 温度の差の最大", max(abs(temp(h, k) - T[k]).max() for k in range(0, 241, 10)))
static_case(s_, "model.msh", "SX, 1, 1, 0.0\nSY, 2, 2, 0.0\nSZ, 3, 3, 0.0", h, i); q, e = read_res(s_, 1); ss = np.stack([e[f"GaussSTRESS{k}"] for k in range(1, 9)], 1); print("応力の差", abs(ss - st(T[i])).max(), "Pa")
for k, nm in ((i, "peak"), (240, "end")):
    g, s, z = hoop(X, el, st(T[k])); write_vtu(ROOT / f"results/ch06/{nm}.vtu", X * [1, 1, 5], el, dict(T=T[k], hoop=fem.to_nodes(el, s[..., None], len(X))[:, 0] / 1e6))
P_ = {f"p{k}": np.array([X[line, 0], T[k][line], theory(X[line, 0], T[k][line], X[line, 0]) / 1e6]) for k in (2, 6, i, 60, 240)}
save("ch06", t=t, H=H, Tin=T[:, line[0]], Tout=T[:, line[-1]], ramp=rp, ip=i, **P_)
