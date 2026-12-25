"""OpenFOAM（laplacianFoam）をメンバーの数だけ流す EnKF。温度と、加熱の温度勾配 g を一緒に推定する。行列 M は使わない。
  python en_openfoam.py <oi/results フォルダ> <出力フォルダ> [メンバー数] [同時に流す本数] [膨張]"""
import shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from en_rod import *
from of_interface import OFInterface
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2]); n, cpu = (int(a) for a in (sys.argv[3:5] or ("20", "10"))); ROOT = Path(__file__).resolve().parents[1]; out.mkdir()
base = out / "member_00"; shutil.copytree(ROOT / "openfoam/round_bar", base); (base / "case.foam").touch()
subprocess.run(f"source /usr/lib/openfoam/openfoam2512/etc/bashrc; blockMesh -case {base} > {base}/log.blockMesh", shell=True, executable="/bin/bash", check=True)
for i in range(1, n): shutil.copytree(base, out / f"member_{i:02d}")
ofs = [OFInterface(out / f"member_{i:02d}", 480, 5., 20.) for i in range(n)]; [o.reset(20.) for o in ofs]
ax = np.r_[np.repeat(np.arange(40), 4), np.tile(np.repeat(np.arange(40), 2), 4)]


def one(i, k, x): o = ofs[i]; o.write_field(k * 5., x[ax], gradient=heat(k, x[N])); o.run_step(k * 5., (k + 1) * 5.); return np.bincount(ax, o.read_field((k + 1) * 5.)) / 12


def step(k, X):
    with ThreadPoolExecutor(cpu) as p: return np.array(list(p.map(lambda i: one(i, k, X[i]), range(n))))


infl = float(sys.argv[5]) if len(sys.argv) > 5 else 1.02; t0 = time.time(); truth = np.loadtxt(src / "truth/axial_temperature_history.csv", delimiter=",", skiprows=1)[:, 1:]; m, s, H_ = run_en(truth, n, step=step, infl=infl)
for i, o in enumerate(ofs): o.write_field(900., H_[-1, i, ax], gradient=0.)
np.savez_compressed(out / "enkf.npz", members=H_, mean=m, sd=s); ref = run_en(truth, n, infl=infl)[2]; e = m[:, :N] - truth
print(f"{n} 本 {time.time() - t0:.0f} 秒　1 次元との最大差 温度 {abs(H_ - ref)[..., :N].max():.2g} g {abs(H_ - ref)[..., N].max():.2g}　RMSE 600–900 {np.sqrt((e[119:]**2).mean()):.4f}　g {m[-1, N]:.2f} ± {s[-1, N]:.2f}")
