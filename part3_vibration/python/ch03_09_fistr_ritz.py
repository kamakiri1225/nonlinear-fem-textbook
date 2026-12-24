"""第3章 3.9：FrontISTR で、固有モードと Ritz ベクトルのコンプライアンスを比べる（WSL の python3 で動かす）

FrontISTR に Ritz 法の機能はない。周波数応答がファイルの固有モードを読んで足し合わせることを利用し、
FrontISTR の静解析で作った Ritz ベクトルを、固有モードの代わりに読ませる。
"""
import json
import os
import re
import subprocess
from pathlib import Path
import numpy as np
import scipy.linalg as la
import fistr_io as fio, fem_dyn as dy, fem_tl as tl
from ch03_models import E, nu, RHO
from ch03_03_make_frontistr import CTRL, face_load, hexa, patch

ROOT, OUT = fio.ROOT, Path(__file__).resolve().parents[1] / "results" / "ch03"
FISTR = os.environ.get("FISTR", str(Path.home() / "local/frontistr/bin/fistr1"))
PI2 = 2 * np.pi
AL, BE = dy.rayleigh(PI2 * 800, PI2 * 5000, .02, .02)
mat = dict(E=E, nu=nu, rho=RHO)
N, EL = hexa(40, 4, 8, 100.0, 10.0, 20.0)
bc = [(i, k, 0.0) for i in np.where(N[:, 0] == 0)[0] for k in range(3)]
load = face_load(N, 30.0, 1.0)                                    # x = 30 mm の断面を、合計 1 N で下へ
mon = int(np.argmin(abs(N - [30, 5, 10]).sum(1)))
M = tl.TL(N, EL, tl.d_solid(E, nu), 1.0, RHO).mass                # 集中質量（FrontISTR と同じ作り方）


def run(name):
    with open(ROOT / name / "solver.log", "w") as f:
        subprocess.run([FISTR], cwd=ROOT / name, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, "OMP_NUM_THREADS": "1"}, check=True)
    log = (ROOT / name / "solver.log").read_text(errors="replace")
    assert "Completed" in log and "SOLVER-W" not in log, name


def disp(name, k=1):
    return fio.read_result(ROOT / name / f"model.res.0.{k}")[0]["DISPLACEMENT"].ravel()


def static(name, f):
    fio.write_case(name, name[9:], N, EL, 361, "SOLID", "", mat, bc, f, out=["DISP, ON"], solver="DIRECT")
    run(name)
    return disp(name)


def eigen(name, n):
    fio.write_case(name, name[9:], N, EL, 361, "SOLID", "", mat, bc, [], out=["DISP, ON"], solver="DIRECT", solution="EIGEN",
                   steps=["!EIGEN", f"{n}, 1.0E-8, {4*n}"])
    run(name)


def frf(name, basis, n, n_f=800, f_end=8000.0, f_start=0.0):
    """basis フォルダの eigen_0.log と model.res.0.1〜n を読んで、周波数応答を計算する"""
    fio.write_case(name, name[9:], N, EL, 361, "SOLID", "", mat, bc, [], out=["DISP, ON"], solver="DIRECT", solution="DYNAMIC",
                   steps=[f"!DYNAMIC\n11, 2\n{f_start}, {f_end}, {n_f}, 800.0\n0.0, 0.00125\n1, 1, {AL:.10g}, {BE:.10g}\n1, 1, {mon+1}\n1, 1, 1, 1, 1, 1",
                          f"!EIGENREAD\neigen_0.log\n1, {n}"])
    fl = "\n".join(f"{i+1}, {k+1}, {v:.12g}" for i, k, v in load)
    patch(name, [("!WRITE, RESULT\n", ""), ("!OUTPUT_RES", "!FLOAD, LOAD CASE=1\n" + fl + "\n!OUTPUT_RES")])
    d = ROOT / name
    (d / "eigen_0.log").write_bytes((ROOT / basis / ("eigen_0.log" if "ritz" in basis else "0.log")).read_bytes())
    (d / "hecmw_ctrl.dat").write_text(CTRL + f"!RESULT, NAME=fstrDYNA, IO=OUT\nmodel_dyna.res\n!RESULT, NAME=result-in, IO=IN\n../{basis}/model.res\n")
    run(name)
    log = (d / "0.log").read_text(errors="replace")
    return np.array([[float(a), float(c)] for a, c in re.findall(r"^\s*(\S+)\s+\[Hz\] :\s+(\d\S*)\s*$", log, re.M) if "." in c])


def write_basis(name, wn, phi, like="20261222_013_eigen_3d"):
    """Ritz ベクトルを、FrontISTR の固有値解析の結果と同じ形式で書く"""
    d = ROOT / name; d.mkdir(exist_ok=True)
    log = (ROOT / like / "0.log").read_text(errors="replace")
    a = log.index("  NO.  EIGENVALUE"); head = "\n".join(log[a:].split("\n")[:2])
    rows = "".join(f"{i+1:5d}{w*w:12.4E}{w:12.4E}{w/PI2:12.4E}" + "  0.0000E+00" * 6 + "\n" for i, w in enumerate(wn))
    (d / "eigen_0.log").write_text(head + "\n" + rows)
    for i in range(len(wn)):
        s = (ROOT / like / f"model.res.0.{i+1}").read_text().split("*data")[0]
        s += f"*data\n{len(N)} {len(EL)}\n1 0\n3 \nDISPLACEMENT\n"
        s += "".join(f"{k+1} \n{p[0]:.16E} {p[1]:.16E} {p[2]:.16E} \n" for k, p in enumerate(phi[:, i].reshape(-1, 3)))
        (d / f"model.res.0.{i+1}").write_text(s)


if __name__ == "__main__":
    # Ritz ベクトル：1 本目は荷重による静解析、2 本目は慣性力 M x1 による静解析
    f = np.zeros(M.size)
    for i, k, v in load: f[3*i + k] = v
    x1 = static("20261222_018_static_x30", load); us = -x1[3*mon + 1]
    q1 = x1 / np.sqrt(x1 @ (M * x1)); g = M * q1
    fixed = {3*i + k for i, k, _ in bc}
    x2 = static("20261222_019_static_inertia", [(j // 3, j % 3, g[j]) for j in range(g.size) if j not in fixed and g[j]])
    # K x1 = f, K x2 = M q1 なので、K を取り出さなくても、縮めた剛性を計算できる
    X, KX = np.column_stack([q1, x2]), np.column_stack([f / np.sqrt(x1 @ (M * x1)), g])
    Kr, Mr = X.T @ KX, X.T @ (M[:, None] * X); print("対称性の確認", abs(Kr - Kr.T).max() / abs(Kr).max())
    lam, z = la.eigh((Kr + Kr.T) / 2, Mr); wr, pr = np.sqrt(lam), X @ z
    write_basis("20261222_020_ritz_basis", wr, pr)
    eigen("20261222_021_eigen_60modes", 60)
    H = dict(modal=frf("20261222_022_frf_modes", "20261222_021_eigen_60modes", 3),       # 3 本のうち、上下の曲げは 2 本
             ritz=frf("20261222_023_frf_ritz", "20261222_020_ritz_basis", 2),
             many=frf("20261222_024_frf_60modes", "20261222_021_eigen_60modes", 60))
    fq = H["many"][:, 0]
    res = dict(static=float(us), f_ritz=(wr / PI2).tolist())
    for k, h in H.items():
        m = (fq > 1000) & (fq < 4600)
        res[k] = dict(low=float(h[0, 1] / us), anti=float(fq[m][h[m, 1].argmin()]), peak2=float(fq[fq > 4000][h[fq > 4000, 1].argmax()]), n=len(h))
        print(k, res[k])
    print("Ritz の振動数", res["f_ritz"], "静たわみ", us)
    # Python で同じ Ritz ベクトルを足し合わせて、FrontISTR の読み込みが正しいことを確かめる
    p = -dy.frf_modal(wr, pr, f, PI2 * fq, zeta=AL/2/wr + BE*wr/2)[:, 3*mon:3*mon+3]
    res["py_diff"] = float(abs(np.linalg.norm(abs(p), axis=1) / H["ritz"][:, 1] - 1).max()); print("Python との差", res["py_diff"])
    np.savez(OUT / "compliance_fistr.npz", fq=fq, us=us, **{k: h[:, 1] for k, h in H.items()})
    (OUT / "compliance_fistr.json").write_text(json.dumps(res, indent=1))
