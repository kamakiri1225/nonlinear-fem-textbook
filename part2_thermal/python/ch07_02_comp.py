"""第7章：FrontISTR の応力から作る熱感度の地図と、温度センサーの補正の計算過程。先に ch07_01_calc.py を流す"""
from common import *
m = IRON; q = np.load(ROOT / "results/ch07/for_02.npz"); X, el, pt, tip, bot, Ts, sn = (q[k] for k in ("X", "el", "pt", "tip", "bot", "Ts", "sn")); tip = int(tip); dT = Ts - 20
names = ["ベッド", "コラム", "主軸頭", "主軸"]; V = np.prod(X[el[0]].max(0) - X[el[0]].min(0)); print("要素", len(el), "1 個の体積 cm³", V * 1e6)
# ---- 7.4 主軸の先に 1 N をかけ、応力から感度を作る ----
src = "../016_machine_disp/model.msh"; FIX = "FLOOR, 1, 3, 0.0"; Sf, Se, Sn = {}, {}, {}
s3 = 1 / np.sqrt(3); gp = np.array([(x, y, z) for z in (-s3, s3) for y in (-s3, s3) for x in (-s3, s3)]); loc = np.sign(X[el[0]] - X[el[0]].mean(0)); N = np.prod(1 + gp[:, None] * loc[None], axis=2) / 8   # 積分点での形状関数
for i, ax in ((2, "y"), (3, "z")):
    n = f"04{i}_machine_unit_{ax}"; (FR / n).mkdir(parents=True, exist_ok=True); static_case(n, src, FIX, fi=False, load=f"!CLOAD\n{tip + 1}, {i}, 1.0\n")
    nd, ed = read_res(n, 1)
    if i == 2: print("節点の量", {k: v.shape for k, v in nd.items()}, "要素の量", {k: v.shape for k, v in ed.items()})
    tg = np.stack([ed[f"GaussSTRESS{j + 1}"][:, :3].sum(1) for j in range(8)], 1); tr = tg.mean(1)                  # 積分点の σx + σy + σz [Pa]（1 N あたり）と、その平均
    Se[ax] = m["al"] * tg @ N * V / 8; Sn[ax] = np.bincount(el.ravel(), Se[ax].ravel(), len(X)); Sf[ax] = Se[ax].sum(1); ref = q[f"Se{ax}"].sum(1); d1 = Sn[ax] @ dT * 1e6; d2 = q[f"S{ax}"] @ dT * 1e6; d3 = Sf[ax] @ dT[el].mean(1) * 1e6
    print(ax, "1 N の変位 µm", nd["DISPLACEMENT"][tip, i - 1] * 1e6, "応力から求めた動き µm", d1, "平均だけを使うと", d3, "随伴法", d2, "要素ごとの感度の差の最大 / 最大", abs(Sf[ax] - ref).max() / abs(ref).max())
    print("   部品ごと µm", {names[p]: round(float((Se[ax] * dT[el]).sum(1)[pt == p].sum() * 1e6), 1) for p in range(4)}, "1 ℃ あたり µm/℃", {names[p]: round(float(Sf[ax][pt == p].sum() * 1e6), 2) for p in range(4)})
    if ax == "z":
        k = abs(X[el].mean(1) - [.525, .525, .625]).sum(1).argmin(); print("   手計算用の要素：中心", X[el[k]].mean(0), "応力の和 Pa", tr[k], "感度 µm/℃", Sf[ax][k] * 1e6, "温度上昇 ℃", dT[el[k]].mean(), "動き µm", Sf[ax][k] * dT[el[k]].mean() * 1e6)
# 確かめ：箱の中だけ 1 ℃ 温める計算を、そのまま FrontISTR で流す
for k, (nm, lo, hi) in enumerate((("コラムの前", (.4, .5, .5), (.6, .6, .7)), ("コラムの後ろ", (.4, .7, .5), (.6, .8, .7)), ("主軸", (.4, .2, .7), (.6, .4, .95)))):
    T = np.all((X > np.array(lo) - 1e-9) & (X < np.array(hi) + 1e-9), axis=1) * 1.; c = f"04{4 + k}_machine_box{k + 1}"; (FR / c).mkdir(parents=True, exist_ok=True)
    static_case(c, src, FIX, fi=False, load="!TEMPERATURE\n" + "\n".join(f"{a + 1}, 1.0" for a in np.where(T > 0)[0]) + "\n!REFTEMP\n0.0\n"); u = read_res(c, 1)[0]["DISPLACEMENT"][tip] * 1e6
    print("1 ℃ 温める", nm, "FrontISTR y, z µm", u[1:].round(4), "地図 y, z", [round(float(Sn[a] @ T * 1e6), 4) for a in "yz"], "随伴法", [round(float(q[f"S{a}"] @ T * 1e6), 4) for a in "yz"])
vol = np.bincount(el.ravel(), np.full(el.size, V / 8), len(X)); r = Sn["z"] * 1e6 / (vol * 1e3); w = r * dT      # 1000 cm³ あたり
write_vtu(ROOT / "results/ch07/contrib.vtu", X, el, dict(Sz=r, dT=dT, W=w)); print("地図の範囲", r.min(), r.max(), "寄与の範囲", w.min(), w.max(), "温度上昇", dT.min(), dT.max())
# ---- 7.6 補正の計算過程 ----
s = ["主軸", "主軸頭", "コラム前", "コラム後", "ベッド"]; Z = {k: q["Z_" + k] for k in ("warm", "room", "mix")}; D = {k: q["D_" + k] for k in Z}; rms = lambda e: float(np.sqrt((e**2).mean())); print("データの数", {k: len(v) for k, v in Z.items()})
for k in ("warm", "room"):
    print(k, "時刻 h | 温度の上がり", s, "| 上下 µm")
    for h in (.5, 1, 2, 4, 8, 12): print("  ", h, Z[k][int(h * 6)].round(1), D[k][int(h * 6)].round(1))
i = [int(h * 6) for h in (.5, 1, 2, 4, 8)]; a, b = Z["warm"][i, 0].round(1), D["warm"][i].round(1); print("手計算 5 点 ΣTz", (a * b).sum(), "ΣT²", (a * a).sum(), "c", (a * b).sum() / (a * a).sum())
ab = dict(warm=(Z["warm"], D["warm"]), both=(np.r_[Z["warm"], Z["room"]], np.r_[D["warm"], D["room"]])); C = {}
C["1 点"] = np.r_[(Z["warm"][:, 0] @ D["warm"]) / (Z["warm"][:, 0] @ Z["warm"][:, 0]), 0, 0, 0, 0]
for n, k in (("5 点 暖機", "warm"), ("5 点 両方", "both")): A, y = ab[k]; print(n, "正規方程式 AᵀA\n", (A.T @ A).round(0), "\n Aᵀz", (A.T @ y).round(0), "条件数", np.linalg.cond(A)); C[n] = np.linalg.solve(A.T @ A, A.T @ y)
yc = X[el].mean(1)[:, 1]; grp = [pt == 3, pt == 2, (pt == 1) & (yc < .65), (pt == 1) & (yc > .65), pt == 0]; C["感度の地図"] = np.array([Sf["z"][g].sum() * 1e6 for g in grp])
for n, c in C.items(): print(n, "係数 µm/℃", c.round(3), "誤差 rms", {k: round(rms(D[k] - Z[k] @ c), 2) for k in Z}, "最大", {k: round(float(abs(D[k] - Z[k] @ c).max()), 1) for k in Z}, "ばらつき 0.1 ℃ の影響 µm", round(float(.1 * np.linalg.norm(c)), 2))
print("補正なし", {k: (round(rms(v), 2), round(float(abs(v).max()), 1)) for k, v in D.items()})
c = C["5 点 両方"]
for h in (2, 8): j = int(h * 6); print("混ざった条件", h, "h 温度", Z["mix"][j].round(1), "積", (Z["mix"][j] * c).round(1), "予想", (Z["mix"][j] @ c).round(1), "本当", D["mix"][j].round(1))
j = 24; print("室温 4 h 主軸 1 点の予想", Z["room"][j, 0].round(1), C["1 点"][0].round(3), (Z["room"][j, 0] * C["1 点"][0]).round(1), "本当", D["room"][j].round(1))
np.savez_compressed(ROOT / "results/ch07/calc_02.npz", names=np.array(list(C)), coef=np.array(list(C.values())), sens=np.array(s), Zmix=Z["mix"], **{f"D_{k}": v for k, v in D.items()}, **{f"P{n}_{k}": Z[k] @ c for n, c in enumerate(C.values()) for k in Z})
