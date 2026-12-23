"""3章：Python と FrontISTR の答え合わせ。ParaView 用の .vtu も作る"""
import json
import re
from pathlib import Path
import numpy as np
import fistr_io as fio
from ch03_models import *
from ch03_01_linear import AL, BE, OUT, PI2, material_damping

ROOT, res = fio.ROOT, {}


def freqs(name, n):
    rows = re.findall(r"^\s+(\d+)  (\S+)  (\S+)  (\S+) +[-\d]", (ROOT / name / "0.log").read_text(errors="replace"), re.M)
    return np.array([[float(r[1]), float(r[3])] for r in rows[:n]])


def monitor(name, col=1):
    f = next((ROOT / name).glob("dyna_disp_*.txt"))
    a = [l.split() for l in open(f)]
    nd = 2 if "_3d" not in name else 3
    return np.array([float(l[-nd - 2]) for l in a]), np.array([float(l[-nd + col]) for l in a])


# 固有値
b = Beam(); wn, phi = dy.modes(b.K, b.M, 6)
lam = freqs("20261222_012_eigen_2d", 6)[:, 0]
res["eigen2d"] = dict(python=(wn / PI2).tolist(), fistr=(np.sqrt(lam) / PI2).tolist(), rel=float(abs(wn**2 / lam - 1).max()))
f3 = freqs("20261222_013_eigen_3d", 8)[:, 1]; res["eigen3d"] = f3.tolist()
mac = []
for i in range(6):
    nd, _ = fio.read_result(ROOT / f"20261222_012_eigen_2d/model.res.0.{i+1}")
    p = b.full(phi.T)[i]; q = nd["DISPLACEMENT"].ravel(); mac.append(float((p @ q)**2 / (p @ p) / (q @ q)))
res["mode_match"] = mac

# 周波数応答：FrontISTR の固有モードを読み、同じ式で Python でも足し合わせる
nodes, el, et = fio.read_mesh(ROOT / "20261222_013_eigen_3d/model.msh")
from ch03_03_make_frontistr import face_load
import fem_tl as tl
M3 = tl.TL(nodes, el, tl.d_solid(E, nu), 1.0, RHO).mass
Ph = []
for i in range(8):
    nd, _ = fio.read_result(ROOT / f"20261222_013_eigen_3d/model.res.0.{i+1}"); q = nd["DISPLACEMENT"]
    fio.write_vtu(OUT / f"mode{i+1}.vtu", nodes, el, et, {"u": q / abs(q).max(), "mag": np.linalg.norm(q, axis=1) / np.linalg.norm(q, axis=1).max()})
    v = q.ravel(); Ph.append(v / np.sqrt(v @ (M3 * v)))
Ph = np.array(Ph).T
F = np.zeros(M3.size)
for i, k, v in face_load(nodes, 100.0, 100.0): F[3*i + k] = v
log = (ROOT / "20261222_014_frequency_response/0.log").read_text(errors="replace")
hz = np.array([[float(a), float(c)] for a, c in re.findall(r"^\s*(\S+)\s+\[Hz\] :\s+(\d\S*)\s*$", log, re.M) if "." in c])
w3 = np.sqrt(freqs("20261222_013_eigen_3d", 8)[:, 0]); tip = int(np.argmin(abs(nodes - [100, 5, 10]).sum(1)))
H = dy.frf_modal(w3, Ph, F, PI2 * hz[:, 0], zeta=AL/2/w3 + BE*w3/2)[:, 3*tip:3*tip+3]
mag = np.linalg.norm(abs(H), axis=1)
res["frf"] = dict(n=len(hz), rel=float(abs(mag / hz[:, 1] - 1).max()), peak_fistr=float(hz[:, 1].max()), peak_hz=float(hz[hz[:, 1].argmax(), 0]))
np.savez(OUT / "frf_fistr.npz", hz=hz, py=mag)

# 時刻歴（線形）
F2 = b.load(b.L, 100.0)[b.free]; it = b.at(b.L, b.H / 2); amp = half_sine(5e-4); dt, n = 1e-5, 600
x = np.array([b.nodes[c, 0].mean() for c in b.elems])
Cm, z = material_damping(b, wn[:3], phi[:, :3], np.where(x < 50, 1e-6, 2e-5))
wave = {}
for name, C in (("20261222_015_transient_rayleigh", AL * b.M + BE * b.K), ("20261222_016_transient_material_damping", Cm)):
    u = dy.newmark(b.M, C, b.K, lambda t: F2 * amp(t), dt, n)[:, it]; t, v = monitor(name)
    res[name] = dict(max=float(abs(v).max()), diff=float(abs(u - v).max())); wave[name[9:12]] = v; wave["t"] = t; wave["py" + name[9:12]] = u
np.savez(OUT / "transient_fistr.npz", **wave)

# 大変形（立体）
# 監視点のファイル（dyna_disp_*.txt）は、この計算では 0 しか書かれないので、結果ファイル .res を読む
d = ROOT / "20261222_017_nonlinear_transient_3d"; nodes, el, et = fio.read_mesh(d / "model.msh")
mid = int(np.argmin(abs(nodes - [50, 1, 0]).sum(1))); v = []
for k in range(0, 251, 5):
    nd, _ = fio.read_result(d / f"model.res.0.{k}"); v.append(nd["DISPLACEMENT"][mid, 1])
    fio.write_vtu(OUT / f"nl_{k:03d}.vtu", nodes, el, et, {"u": nd["DISPLACEMENT"], "uy": nd["DISPLACEMENT"][:, 1]})
p, q, v, t = np.load(OUT / "nonlinear3d_python.npz"), np.load(OUT / "nonlinear.npz"), np.array(v), np.arange(0, 251, 5) * 1e-5
res["nonlinear3d"] = dict(max=float(abs(v).max()), diff=float(abs(p["u"][::5] - v).max()))
res["nonlinear_2d_vs_3d"] = float(abs(np.interp(t, q["t"], q["u"]) - v).max() / abs(v).max())
np.savez(OUT / "nonlinear_fistr.npz", t=t, u=v)
for k, v in res.items(): print(k, v)
(OUT / "compare.json").write_text(json.dumps(res, indent=1))
