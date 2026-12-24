"""第4章の例題：材料の値、形、理論、FrontISTR の入力"""
import numpy as np
from ch01_models import grid, merge
from ch02_models import CUBE, sym, fres, nres
from fistr_io import ROOT as FR, write_case
from fem_hyper import Hyper, newton

D_ = 0.002; KV = 2 / D_                                                 # 体積の変わりにくさ。K = 2/D = 1000 MPa
NEO, MR = (0.5, 0.0, KV), (0.4, 0.1, KV)                                # C10, C01, K。どちらも μ = 2(C10 + C01) = 1 MPa


def nominal(l, c10, c01, mode):
    """体積が変わらないゴムの公称応力（力 ÷ 元の面積）。l：伸び率"""
    a, b = {"uni": (l - l**-2, 1 / l), "bi": (l - l**-5, l**2), "ps": (l - l**-3, 1)}[mode]
    return 2 * a * (c10 + c01 * b)


# ---- 穴あきゴム板（1/8）：半幅 25、半長 50、穴の半径 10、厚さ 2 の半分 ----
R, WD, LN, TH = 10.0, 25.0, 50.0, 1.0


def plate(nr=10, nt=16, nz=1, nx=10):
    z = np.linspace(0, TH, nz + 1); s = np.linspace(0, 1, nr + 1)**1.5
    P = np.zeros((nr + 1, nt + 1, nz + 1, 3))
    for j, t in enumerate(np.linspace(0, np.pi / 2, nt + 1)):
        q = 2 * j / nt; out = np.array([WD, WD * q]) if q <= 1 else np.array([WD * (2 - q), WD]); a = R * np.array([np.cos(t), np.sin(t)])
        P[:, j, :, :2] = (a + s[:, None] * (out - a))[:, None]
    P[..., 2] = z; P[np.abs(P) < 1e-10] = 0
    Q = np.array([[[[x, y, c] for c in z] for y in np.linspace(0, WD, nt // 2 + 1)] for x in np.linspace(WD, LN, nx + 1)])
    N, E = merge([grid(P), grid(Q)]); end = np.where(np.isclose(N[:, 0], LN))[0]
    bc = [(i, k, 0.0) for k in range(3) for i in np.where((N[:, k] == 0) | ((k > 0) & np.isclose(N[:, 0], LN)))[0]]        # 端はつかんで、縮まない
    return N, E, bc, end


# ---- 上下を鋼板に接着したゴムブロック（1/8）：1 辺 50、厚さ T ----
def pad(T=20.0, n=10, nz=6, side=50.0):
    x = side / 2 * (1 - (1 - np.linspace(0, 1, n + 1))**1.3); z = T / 2 * np.linspace(0, 1, nz + 1)                        # 外側ほど細かく
    N, E = grid(np.array([[[[a, b, c] for c in z] for b in x] for a in x])); top = np.where(np.isclose(N[:, 2], T / 2))[0]
    bc = [(i, k, 0.0) for k in range(3) for i in np.where((N[:, k] == 0) | ((k < 2) & np.isclose(N[:, 2], T / 2)))[0]]
    return N, E, bc, top


def hcase(name, N, E, base, move, steps, mat, form="FBAR", conv="1.0e-6"):
    """超弾性の入力。steps：段階の数、mat：C10, C01, K"""
    out = ["DISP, ON", "REACTION, ON", "NSTRESS, ON", "NMISES, ON", "ISTRESS, ON"]
    write_case(name, name[9:], N, E, 361, "SOLID", "", dict(E=3.0, nu=.4995), base, [], solver="DIRECT", solution="NLSTATIC", out=out)
    law = f"!HYPERELASTIC, TYPE=NEOHOOKE\n{mat[0]}, {2/mat[2]}" if mat[1] == 0 else f"!HYPERELASTIC, TYPE=MOONEY-RIVLIN\n{mat[0]}, {mat[1]}, {2/mat[2]}"
    t = "!BOUNDARY, GRPID=2\n" + "".join(f"{i+1}, {k+1}, {k+1}, {v:.15g}\n" for i, k, v in move) + f"!SECTION, SECNUM=1, FORM361={form}\n!STEP, SUBSTEPS={steps}, CONVERG={conv}, MAXITER=200\nBOUNDARY, 1\nBOUNDARY, 2\n!MATERIAL, NAME=MAT1\n{law}\n"
    p = FR / name / "model.cnt"; p.write_text(p.read_text().replace("!BOUNDARY\n", "!BOUNDARY, GRPID=1\n", 1).replace("!OUTPUT_RES", t + "!OUTPUT_RES"), newline="\n")


def march(mo, N, base, move, steps, **kw):
    """move の変位を steps 回に分けて与える。各段階の (変位, 節点力, 真応力, 残差) を返す"""
    d = np.zeros(N.size); d[[3*i + k for i, k, _ in move]] = [v for *_, v in move]
    fr = np.setdiff1d(np.arange(N.size), [3*i + k for i, k, _ in [*base, *move]]); u, out = np.zeros(N.size), []
    for _ in range(steps):
        u, f, h = newton(mo, u, fr, d / steps, **kw); out.append((u.reshape(-1, 3), f.reshape(-1, 3), mo.cauchy(), h))
    return out
