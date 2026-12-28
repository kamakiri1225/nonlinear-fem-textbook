"""10 章：材料と形を変えて、金具の案を比べる。  python3 ch10_01_calc.py"""
import numpy as np
from lbox import lbox, W, ZM, HT, BX, RW
from static3d import static
from fistr_solid import ROOT, write_vtu
F, M = 50., .1; mat = dict(鋼=(205000., .3, 7.85e-6, 235.), アルミ=(70000., .33, 2.7e-6, 125.), PLA=(2500., .35, 1.24e-6, 40.)); rows = []
def case(name, mt, t, rib=0., h=1.25, nt=4):
    E, nu, rho, lim = mat[mt]; X, C, G = lbox(t, rib, h=h, nt=nt); u, r, s, m = static(name, X, C, E, nu, {(i, d): 0. for i in G["washer"] for d in range(3)}, {(i, 0): -F * w for i, w in zip(G["rim"], G["w"])})
    d = -(u[G["rim"], 0] * G["w"]).sum(); tilt = (-u[G["top"], 0].mean() - d) / (HT - ZM); f = np.sqrt(F / d * 1e3 / M) / 2 / np.pi; a, I = ZM - t / 2, W * t**3 / 12; hand = (F * a**3 / 3 + F * a * a * (BX - RW - t / 2)) / (E * I); far = np.hypot(X[:, 0] - t, X[:, 2] - t) > t / 2; q = m[far & (X[:, 0] < BX - RW - 1)].max(); flat = F * a / (W * t * t / 6)
    print(f"{name}  内角近傍だけ除外・座金固定端を含む {m[far].max():.2f} MPa  参考比 20 MPa/応力 {20/m[far].max():.2f}" if mt=="PLA" else name)
    print(f"{name}  {mt} t={t} リブ {rib}  節点 {len(X)}  軸の動き {d:.4f} mm  手計算 {hand:.4f}  傾き [rad/N] {tilt / F:.3e}  重さ {G['vol'] * rho * 1e3:.1f} g  ばね {F / d:.0f} N/mm  モーター 0.1 kg の揺れ {f:.0f} Hz  内角近傍除外・x<24.5 mm のミーゼス {q:.2f}  手計算の応力 {flat:.1f}  限定域の参考比 {lim / max(q, flat if not rib else 0):.1f}  反力 {r[:, 0].sum():.2f} N  1 kg つるすと 軸 {d / F * 9.81:.4f}  ストローの先 {(d + tilt * 320) / F * 9.81:.3f} mm")
    write_vtu(ROOT / f"results/ch10/{name}.vtu", X, C, dict(u=u, ux=-u[:, 0], mises=m)); rows.append((d, G["vol"] * rho * 1e3)); return d
case("101_steel_3", "鋼", 3.); case("102_alumi_3", "アルミ", 3.); case("103_alumi_5", "アルミ", 5.); case("104_pla_3", "PLA", 3.); case("105_pla_8", "PLA", 8.); case("106_pla_5_rib", "PLA", 5., 4.); case("107_pla_6_rib", "PLA", 6., 5.); case("108_pla_8_rib", "PLA", 8., 5.)
print("メッシュ"); [case("109_mesh_check", "PLA", 6., 5., h, nt) for h, nt in ((2.5, 2), (1.6, 3), (1.25, 4), (1., 6))]
np.savez(ROOT / "results/ch10/calc.npz", rows=np.array(rows[:8]))
