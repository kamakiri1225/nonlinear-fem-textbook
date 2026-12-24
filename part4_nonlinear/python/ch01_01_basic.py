"""第1章 4.2〜4.7：ニュートン法、飛び移り、1 次元の塑性、ラジアルリターンの確かめ"""
import json
import numpy as np
import fem_ep as ep
from figstyle import ROOT
OUT = ROOT / "results" / "ch01"; OUT.mkdir(exist_ok=True)
res = {}

# 4.2 だんだん柔らかくなるばね：f(u) = 300 u / (1 + u)、P = 200（答えは u = 2）
fi, kt = lambda u: 300 * u / (1 + u), lambda u: 300 / (1 + u)**2
for name, K in (("newton", kt), ("modified", lambda u: 300.0)):
    u = [0.0]
    while abs(200 - fi(u[-1])) / 200 > 1e-10 and len(u) < 400:
        u.append(u[-1] + (200 - fi(u[-1])) / K(u[-1]))
    res[name] = u; print(name, len(u) - 1, "回", u[:7])

# 4.4 浅い 2 本トラスの飛び移り：荷重制御では進めない
EA, a, h = 1e5, 100.0, 10.0
L0 = np.hypot(a, h)
truss = lambda w: 2 * EA * (L0 - np.hypot(a, h - w)) / L0 * (h - w) / np.hypot(a, h - w)      # w は下向きの変位
w = np.linspace(0, 22, 2201); P = truss(w); i = np.argmax(P[:1000])
print("極大の荷重", P[i], "w", w[i], "極小", P[(w > 5) & (w < 20)].min())
x, path = 0.0, []
for load in np.arange(5, 400, 5.0):                                      # 荷重を 5 N ずつ増やす
    y = x
    for it in range(50):
        r = load - truss(y)
        if abs(r) < 1e-8 * load: break
        y += r / ((truss(y + 1e-6) - truss(y - 1e-6)) / 2e-6)
    path.append((load, y, it)); x = y
    if len(path) > 1 and y - path[-2][1] > 5:
        print("飛んだ：", path[-2], path[-1]); break
res["truss"] = dict(Pmax=float(P[i]), wmax=float(w[i]), Pmin=float(P[(w > 5) & (w < 20)].min()), path=[list(map(float, q)) for q in path])

# 4.5 1 次元の塑性：引張りと圧縮をくり返す
E, sy, H = 205000.0, 250.0, 20000.0


def bar(eps, Hi, Hk):
    e_p = p = al = 0.0; out = []
    for e in eps:
        s = E * (e - e_p); f = abs(s - al) - (sy + Hi * p)
        if f > 0:
            d = f / (E + Hi + Hk); g = np.sign(s - al)
            s -= E * d * g; e_p += d * g; p += d; al += Hk * d * g
        out.append((s, e_p, p))
    return np.array(out)


seg = [0, .006, -.006, .006]
eps = np.concatenate([np.linspace(p, q, 200, endpoint=False) for p, q in zip(seg, seg[1:])] + [[seg[-1]]])
iso, kin = bar(eps, H, 0), bar(eps, 0, H)
first = lambda r: float(r[200:400][np.argmax(np.diff(r[200:401, 1]) != 0), 0])
print("引張りの最大", iso[200, 0], "逆向きの降伏 等方", first(iso), "移動", first(kin))
res["bar"] = dict(top=float(iso[200, 0]), rev_iso=first(iso), rev_kin=first(kin), ep_top=float(iso[200, 1]))
np.savez(OUT / "basic.npz", w=w, P=P, eps=eps, iso=iso, kin=kin)

# 4.6 接線の確かめ：数値微分と比べる
rng = np.random.default_rng(1); m = ep.J2(205000, .3, 250, 2000, 5000)
e0 = rng.normal(0, 4e-3, 6); st = m(e0 * .6, m.start(()))[2]
num = np.column_stack([(m(e0 + d, st)[0] - m(e0 - d, st)[0]) / 2e-8 for d in np.eye(6) * 1e-8])
D = m(e0, st)[1]; Dc = m(e0, st, False)[1]
res["tangent"] = dict(consistent=float(abs(num - D).max() / abs(num).max()), continuum=float(abs(num - Dc).max() / abs(num).max()))
s, _, s2 = m(e0, st); print("接線の差", res["tangent"], "降伏面との差", ep.mises(s - s2[2]) - (250 + 2000 * s2[1]))
# 単軸引張りで、1 次元の式と比べる（立体 1 要素、x 方向に引く）
N = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], float); Ee = np.arange(8)[None]
mod = ep.Solid(N, Ee, ep.J2(E, .3, sy, H)); fix = [3*i + k for k in range(3) for i in np.where(N[:, k] == 0)[0]]; pull = 3 * np.where(N[:, 0] == 1)[0]
fr = np.setdiff1d(np.arange(24), np.r_[fix, pull]); u, dif = np.zeros(24), []
one = bar(np.linspace(0, .006, 31)[1:], H, 0)
for k in range(30):
    d0 = np.zeros(24); d0[pull] = .0002; u, _, hh = ep.newton(mod, u, np.zeros(24), fr, du0=d0); dif.append(abs(mod.sig[0, :, 0] - one[k, 0]).max())
res["uniaxial_diff"] = float(max(dif)); print("単軸引張りの差 [MPa]", max(dif))
(OUT / "basic.json").write_text(json.dumps(res, indent=1))
