"""第7章：4DVar。後の測定から、はじめの温度に戻る。随伴モデル、勾配の確かめ、窓の長さ、カルマンフィルタとの一致、放射のある棒"""
from rod import *
from scipy.optimize import minimize
# ---- 7.2 手計算：1 点。1 刻みで 20 ℃ からの上がりが 0.8 倍になる ----
a, ub, sb, so, y = .8, 40., 10., 1., (44., 37.)          # 上がりで書く。測定は 1 刻み目と 2 刻み目
J = lambda u: (u - ub)**2 / 2 / sb**2 + sum((a**(k + 1) * u - v)**2 for k, v in enumerate(y)) / 2 / so**2
u1, u2 = a * ub, a * a * ub; d1, d2 = u1 - y[0], u2 - y[1]; l2 = d2 / so**2; l1 = a * l2 + d1 / so**2; l0 = a * l1; print("前へ", u1, u2, "ずれ", d1, d2, "後ろへ λ2, λ1, λ0", l2, l1, l0, "差分", (J(ub + 1e-4) - J(ub - 1e-4)) / 2e-4); H = 1 / sb**2 + a**2 + a**4; print("2 階微分", H, "答え", ub - l0 / H, "J 前後", J(ub), J(ub - l0 / H))
# ---- 棒 ----
class Win:
    """窓の中の評価関数。obs = {刻み番号: 測定}。u0 = ub + L v"""
    def __init__(s, mo, ub, L, pos, obs, so): s.mo, s.ub, s.L, s.s, s.obs, s.so, s.m = mo, ub, L, pick(mo.x, pos), obs, so, max(obs)
    def cost(s, v, full=False):
        u = [s.ub + s.L @ v]; J = v @ v / 2
        for k in range(s.m): u.append(s.mo.step(u[-1]))                        # 前へ：予想を作って覚えておく
        lam = np.zeros(s.mo.n)
        for k in range(s.m, -1, -1):                                         # 後ろへ：ずれを積もらせながら戻る
            if k < s.m: lam = s.mo.jac(u[k]).T @ lam
            if k in s.obs: d = (u[k][s.s] - s.obs[k]) / s.so**2; J += d @ d * s.so**2 / 2; np.add.at(lam, s.s, d)
        g = v + s.L.T @ lam; return (J, g, lam) if full else (J, g)
    def solve(s, it=300): h = []; r = minimize(s.cost, np.zeros(s.mo.n), jac=True, method="L-BFGS-B", callback=lambda v: h.append(v.copy()), options=dict(maxiter=it, ftol=1e-14, gtol=1e-8)); return s.ub + s.L @ r.x, r, [s.ub + s.L @ v for v in h]
mo = Rod(); x, n = mo.x, mo.n; ub = np.full(n, 40.); B = gauss(x, 20., .03) + 1e-6 * np.eye(n); L = np.linalg.cholesky(B); ut = hump(x); U = mo.run(ut, 240); so = .5; Y = U + np.random.default_rng(4).normal(0, so, U.shape); pos = (.05, .15, .25); sp = pick(x, pos)
W = Win(mo, ub, L, pos, {k: Y[k, sp] for k in range(6, 31, 3)}, so); print("測定の時刻 s", [k * 10 for k in W.obs])
v0 = np.random.default_rng(0).normal(size=n); w = np.random.default_rng(1).normal(size=n); J0, g0 = W.cost(v0); chk = [(e, abs((W.cost(v0 + e * w)[0] - J0) / e / (g0 @ w) - 1)) for e in 10.**-np.arange(0, 9)]; print("勾配の確かめ：ずれ e と |比 - 1|", [(f"{e:.0e}", f"{c:.1e}") for e, c in chk])
p, q = np.random.default_rng(2).normal(size=(2, n)); f, bk = p.copy(), q.copy()
for _ in range(30): f, bk = mo.M @ f, mo.M.T @ bk
print("随伴の確かめ (M³⁰p)·q, p·(M³⁰)ᵀq", f @ q, p @ bk)
ua, r, h = W.solve(); print("くり返し", r.nit, "J", W.cost(np.zeros(n))[0], "→", r.fun, "モデルを動かした回数（前＋後ろ）", 2 * r.nfev, "差分で勾配を作ると", (n + 1) * r.nfev); print("はじめの温度の誤差 計算", rms(ub - ut), "4DVar", rms(ua - ut), "いちばん熱い所 本当", ut.max(), x[ut.argmax()], "4DVar", ua.max(), x[ua.argmax()]); print("途中 J と誤差", [(i + 1, round(float(W.cost(np.linalg.solve(L, h[i] - ub))[0]), 1), round(float(rms(h[i] - ut)), 2)) for i in (0, 1, 2, 4, 9, len(h) - 1) if i < len(h)])
# 温度計を増やすと、山の高さは戻るか（測定の時刻とばらつきは同じ）
for nm, ps in (("3 本", pos), ("200 mm を足して 4 本", (.05, .15, .2, .25)), ("31 点全部", tuple(x))): q4 = pick(x, ps); v = Win(mo, ub, L, ps, {k: Y[k, q4] for k in W.obs}, so).solve()[0]; print("温度計", nm, "最高温度", round(float(v.max()), 1), "誤差", round(float(rms(v - ut)), 1))
# 答えのばらつき：2 階微分の逆行列
def post(obs, L=L, sp=sp):
    A = np.eye(n); Mk = np.eye(n)
    for k in range(1, max(obs) + 1):
        Mk = mo.M @ Mk
        if k in obs: G = Mk[sp] @ L; A = A + G.T @ G / so**2
    return np.sqrt(np.diag(L @ np.linalg.inv(A) @ L.T))
sa = post(W.obs); print("言うばらつき 平均", sa.mean(), "0.2 m", sa[20], "端", sa[0])
# 窓の終わりでカルマンフィルタと同じか（まちがいのないモデル、Q=0）
u, P = ub.copy(), B.copy()
for k in range(1, 31):
    u = mo.step(u); P = mo.M @ P @ mo.M.T
    if k in W.obs: K = np.linalg.solve(P[np.ix_(sp, sp)] + so**2 * np.eye(3), P[sp]).T; u = u + K @ (Y[k, sp] - u[sp]); P = P - K @ P[sp]; P = (P + P.T) / 2
e4 = mo.run(ua, 30)[-1]; print("300 s の温度：KF と 4DVar の差の最大", abs(u - e4).max(), "℃  誤差", rms(u - U[30]), rms(e4 - U[30]))
# 測定を始める時刻：遅いほど戻れない。9 回の測定
late = []
for st in (3, 6, 12, 30, 60, 120): o = {k: Y[k, sp] for k in range(st, st + 25, 3)}; v = Win(mo, ub, L, pos, o, so).solve()[0]; late.append((st * 10, rms(v - ut), post(o).mean(), v)); print("測定の始まり s", st * 10, "はじめの温度の誤差", round(float(late[-1][1]), 2), "言うばらつき", round(float(late[-1][2]), 2), "最高温度", round(float(v.max()), 1))
av = {}
for st in (3, 6, 12, 30, 60, 120):
    e = []
    for j in range(40): rr = np.random.default_rng(900 + j); w0 = ub + L @ rr.normal(size=n); V = mo.run(w0, st + 24); o = {k: V[k, sp] + rr.normal(0, so, 3) for k in range(st, st + 25, 3)}; e.append(((Win(mo, ub, L, pos, o, so).solve()[0] - w0)**2).mean())
    av[st * 10] = np.sqrt(np.mean(e))
print("40 通りの平均", {k: round(float(v), 2) for k, v in av.items()})
al = KC / RC; print("波の長さと消える速さ：波長 mm → 60 s, 300 s 後に残る割合", [(int(l * 1e3), round(float(np.exp(-al * (2 * np.pi / l)**2 * 60)), 4), round(float(np.exp(-al * (2 * np.pi / l)**2 * 300)), 4)) for l in (.05, .1, .2, .3, .6)])
# 放射のある棒：直線でないモデル
mr = Rod(h=20., eps=.8, dt=5.); utr = hump(x, 750., .2, .04); ubr = np.full(n, 300.); Lr = np.linalg.cholesky(gauss(x, 200., .03) + 1e-3 * np.eye(n)); Ur = mr.run(utr, 60); Yr = Ur + np.random.default_rng(5).normal(0, 2., Ur.shape); Wr = Win(mr, ubr, Lr, pos, {k: Yr[k, sp] for k in range(6, 61, 6)}, 2.); J0, g0 = Wr.cost(v0 * .3); print("放射：勾配の確かめ", [(f"{e:.0e}", f"{abs((Wr.cost(v0 * .3 + e * w)[0] - J0) / e / (g0 @ w) - 1):.1e}") for e in (1e-2, 1e-4, 1e-6)]); uar, rr_, _ = Wr.solve(200); print("放射：誤差 計算", rms(ubr - utr), "4DVar", rms(uar - utr), "最高", utr.max(), uar.max(), x[uar.argmax()], "回数", rr_.nit)
ml = Rod(h=20., eps=0., dt=5.); Wl = Win(ml, ubr, Lr, pos, Wr.obs, 2.); ul = Wl.solve(200)[0]; print("放射を忘れたモデル：誤差", rms(ul - utr), "最高・最低", ul.max(), ul.min(), "J の最小", Wl.solve(200)[1].fun, "正しいモデル", rr_.fun, "測定の数", 3 * len(Wr.obs))
# 増分法：外側で直線に引き直し、内側は 1 次式の最小二乗を正確に解く
def outer(W, n_out=8):
    v = np.zeros(W.mo.n); o = []
    for _ in range(n_out):
        u = [W.ub + W.L @ v]; G = W.L.copy(); A = np.eye(W.mo.n); b = -v
        for k in range(1, W.m + 1):
            G = W.mo.jac(u[-1]) @ G; u.append(W.mo.step(u[-1]))
            if k in W.obs: Gs = G[W.s]; A = A + Gs.T @ Gs / W.so**2; b = b + Gs.T @ (W.obs[k] - u[k][W.s]) / W.so**2
        o.append((W.cost(v)[0], v)); v = v + np.linalg.solve(A, b)
    return o
oo = outer(Wr); print("増分法：外側のくり返しと J", [round(float(a), 1) for a, _ in oo], "誤差", [round(float(rms(Wr.ub + Wr.L @ v - utr)), 1) for _, v in oo])
# 熱伝達率も一緒に当てる：制御変数に ln h を 1 つ足す。本当は 12、はじめの見積もり 8（ばらつき 0.35）
class WinH(Win):
    def cost(s, z):
        v, e = z[:-1], z[-1]; h = 8 * np.exp(.35 * e); mo = Rod(h=h); u = [s.ub + s.L @ v]; J = z @ z / 2; gh = 0.
        for k in range(s.m): u.append(mo.step(u[-1]))
        lam = np.zeros(mo.n)
        for k in range(s.m, -1, -1):
            if k < s.m: gh += lam @ (mo.Ai @ (mo.p * (TA - u[k + 1]))); lam = mo.jac(u[k]).T @ lam
            if k in s.obs: d = (u[k][s.s] - s.obs[k]) / s.so**2; J += d @ d * s.so**2 / 2; np.add.at(lam, s.s, d)
        return J, np.r_[v + s.L.T @ lam, e + gh * h * .35]
U12 = Rod(h=12.).run(ut, 120); Y12 = U12 + np.random.default_rng(6).normal(0, so, U12.shape); hh = []
for end in (30, 60, 120):
    Wh = WinH(mo, ub, L, pos, {k: Y12[k, sp] for k in range(6, end + 1, 3)}, so); z0 = np.random.default_rng(3).normal(size=n + 1) * .3; e_ = np.zeros(n + 1); e_[-1] = 1e-5; num = (Wh.cost(z0 + e_)[0] - Wh.cost(z0 - e_)[0]) / 2e-5; r = minimize(Wh.cost, np.zeros(n + 1), jac=True, method="L-BFGS-B", options=dict(maxiter=500, ftol=1e-14, gtol=1e-8)); hh.append(8 * np.exp(.35 * r.x[-1])); print("h の推定 窓", end * 10, "s", round(float(hh[-1]), 2), "はじめの温度の誤差", round(float(rms(ub + L @ r.x[:-1] - ut)), 2), "h の勾配 差分", num, "随伴", Wh.cost(z0)[1][-1])
save("ch07", x=x, U=U, Y=Y, s=sp, ub=ub, ua=ua, sa=sa, ut=ut, h=np.array(h), k=np.array(list(W.obs)), late=np.array([l[3] for l in late]), lt=np.array([l[0] for l in late]), le=np.array([l[1] for l in late]), av=np.array(list(av.values())), chk=np.array(chk), utr=utr, uar=uar, ul=ul, ubr=ubr, Ja=np.array([W.cost(np.linalg.solve(L, v - ub))[0] for v in h]), J0=W.cost(np.zeros(n))[0])
