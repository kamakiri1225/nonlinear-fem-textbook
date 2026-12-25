"""OpenFOAM（laplacianFoam）で 5 秒先の温度を予測し、カルマンフィルタで直す。誤差の共分散は、同じ式の 1 次元の行列 M で進める。
  python kf_openfoam.py <oi/results フォルダ> <出力フォルダ> <加熱の間違いの見積もり ℃/m> <ほかのモデル誤差 ℃>"""
import shutil, subprocess, sys
from pathlib import Path
import numpy as np
from kf_rod import *
from of_interface import OFInterface
src, out, sg, q = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
ROOT = Path(__file__).resolve().parents[1]; shutil.copytree(ROOT / "openfoam/round_bar", out); (out / "case.foam").touch()
subprocess.run(f"source /usr/lib/openfoam/openfoam2512/etc/bashrc; blockMesh -case {out} > {out}/log.blockMesh", shell=True, executable="/bin/bash", check=True)
ax = np.r_[np.repeat(np.arange(40), 4), np.tile(np.repeat(np.arange(40), 2), 4)]       # セル番号 → 長さ方向の番号
prof = lambda T: np.bincount(ax, T) / 12
truth = np.loadtxt(src / "truth/axial_temperature_history.csv", delimiter=",", skiprows=1)[:, 1:]; y = truth[:, SEN] + noise()
of = OFInterface(out, 480, 5., 20.); of.reset(20.); T = np.full(480, 20.); P = gauss(.1, .05); hist = []; sd = []
for k in range(180):
    of.write_field(k * 5., T, gradient=heat(k, 80.)); of.run_step(k * 5., (k + 1) * 5.); T = of.read_field((k + 1) * 5.)       # 温度の予測
    P = M @ P @ M.T + np.outer(BL_, BL_) * heat(k, sg)**2 + gauss(q, .05)                                                 # 誤差の予測
    K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R); T = T + (K @ (y[k] - prof(T)[SEN]))[ax]; P = (np.eye(40) - K @ H) @ P; P = (P + P.T) / 2
    hist.append(prof(T)); sd.append(np.sqrt(np.diag(P)))
of.write_field(900., T, gradient=0.)
t = np.arange(1, 181)[:, None] * 5; np.savetxt(out / "T.csv", np.hstack([t, hist]), delimiter=",", fmt="%.6g"); np.savetxt(out / "sd.csv", np.hstack([t, sd]), delimiter=",", fmt="%.6g")
ref = run("kf", truth, sg=sg, q=q)[0]; e = np.array(hist) - truth; print("1 次元との最大差", abs(np.array(hist) - ref).max(), "RMSE 600–900", np.sqrt((e[119:]**2).mean()), "900 秒の左端", e[-1, 0])
