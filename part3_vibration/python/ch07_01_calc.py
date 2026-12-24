"""第7章：サーボ制御。送り軸を動かして止める計算"""
from servo import *
from vib import save
from servo_cmd import V, AC, D, T1, T2, trap as ref
MM = R * 1e3                                              # 角度 [rad] → テーブルの位置 [mm]
print(f"R = {R * 1e3:.4f} mm/rad  J: 回転子 {JM:.3e} ねじ {JS:.3e} テーブル {MT * R * R:.3e} 合計 {J:.4e} kg m²")
print("加速", T1, "s 全体", T1 + T2, "s 加速のトルク N m", J * AC / R)
rg, ax = Axis(rigid=True), Axis(); out = {}
# ---- 7.3 位置だけを見る（制御の遅れなし、かたい軸）----
f0 = 5.; k = J * (2 * np.pi * f0)**2; w = 2 * np.pi * f0; t = np.linspace(0, .5, 2001); out["p_t"] = t; out["p_only"] = 1 - np.cos(w * t); print("位置だけ：ばね", k, "N m/rad")
for z in (.2, 1.): wd = w * np.sqrt(max(1 - z * z, 0)); out[f"pd{z}"] = 1 - np.exp(-z * w * t) * (np.cos(wd * t) + (z * w / wd * np.sin(wd * t) if wd else w * t)); print("減衰比", z, "速さのゲイン", 2 * z * w * J, "行きすぎ %", (out[f"pd{z}"].max() - 1) * 100)
# ---- 7.4 速さのループ ----
for kv in (.4, .8):
    s = Servo(rg, kv); s_ = s.run(.05, lambda t: (0, 0)); s.ff = 1.; r = s.run(.05, lambda t: (0, 1.)); out[f"v{kv}"] = r[[0, 2]]; i = np.argmax(r[2] > 1 - np.exp(-1)); print("kv", kv, "ωc", kv / J, "rad/s", kv / J / 2 / np.pi, "Hz 時定数 ms", J / kv * 1e3, "63% ms", r[0][i] * 1e3)
# ---- 7.5 位置のループ ----
kv = .8; wc = kv / J; print("ωc", wc, "ωc/4", wc / 4)
for kp in (40, 75, 150, 300):
    s = Servo(rg, kv, kp); r = s.run(.2, lambda t: (1., 0)); out[f"step{kp}"] = r[[0, 1]]; print("Kp", kp, "行きすぎ %", (r[1].max() - 1) * 100, "式", (np.exp(-np.pi * .5 * np.sqrt(wc / kp) / np.sqrt(1 - .25 * wc / kp)) * 100 if kp > wc / 4 else 0), "radius", s.radius()[0], "本物の軸", Servo(ax, kv, kp).radius()[0])
t = np.arange(0, .3, TS); out["cmd"] = np.array([ref(v)[0] * MM for v in t]); out["cmdv"] = np.array([ref(v)[1] * MM for v in t]); out["cmdt"] = t
for n, kp, ff in (("a", 40, 0.), ("b", 75, 0.), ("c", 40, 1.), ("d", 40, 1.)):
    s = Servo(ax, kv, kp, ff=ff, tff=float(n == "d")); r = s.run(.3, ref); out["mv" + n] = r; e = out["cmd"] - r[3] * 1e3; bad = np.where(abs(e) > .01)[0]
    print("Kp", kp, "FF", ff, "トルクも", n == "d", "遅れ最大 mm", abs(e).max(), "式 v/Kp", V / kp * 1e3, "止まる指令のあと ±10 µm に入るまで ms", (t[bad[-1]] - T1 - T2) * 1e3, "行きすぎ µm", (r[3].max() - D) * 1e6, "トルク最大", abs(r[4]).max())
# ---- 7.6 削る力で押す ----
F = 1000.
for n, ti in (("p", None), ("i", .02)):
    s = Servo(ax, kv, 40, ti); r = s.run(.4, force=lambda t: -F * (t > .02)); out["F" + n] = r; print("Ti", ti, "モーター側 µm", r[1][-1] * MM * 1e3, "テーブル µm", r[3][-1] * 1e6, "最大 µm", r[3].min() * 1e6, "半径", s.radius()[0])
print("式：モーター側", F * R / (kv * 40) * R * 1e6, "µm  ねじの伸び", F / KA * 1e6, "µm")
for ti in (.005, .01, .02, .04): print("Ti", ti, "行きすぎ（階段の指令）%", (Servo(rg, kv, 40, ti).run(.3, lambda t: (1., 0))[1].max() - 1) * 100, "半径", Servo(ax, kv, 40, ti).radius()[0])
# ---- 7.7 遅れと余裕 ----
f = np.arange(2, 1999, .05); P = rg.plant(f); Td = 1.5 * TS + TAU; print("遅れの合計 ms", Td * 1e3, "90° 遅れる Hz", 1 / 4 / Td, "式の限界 kv", J * np.pi / 2 / Td)
lim = limit(lambda k: Servo(rg, k), .01, 60); print("かたい軸の限界 kv", lim, Servo(rg, lim * 1.001).radius()[1], "Hz")
for kv_ in (.8, 4., 8., 9.): print("kv", kv_, "余裕 倍, Hz, 度, Hz", margins(kv_ * P, f)); s = Servo(rg, kv_, ff=1.); out[f"lag{kv_}"] = s.run(.03, lambda t: (0, 1.))[[0, 2]]
s_ = slice(None, None, 20); out.update(f=f[s_], L=(.8 * P)[s_], L4=(4 * P)[s_]); save("ch07", **out)
