"""5章の例題：材料の値、形、FrontISTR の入力"""
import numpy as np
import fem_ep as ep
import fem_mat as fm
from ch03_03_make_frontistr import hexa
from ch04_models import cylinder, free_dofs, A as RA, Bo as RB
from fistr_io import ROOT as FR, write_case, read_result

CYC = dict(E=205000.0, nu=0.3, sy=250.0, H=20000.0)                     # くり返し荷重
VIS = dict(E=10.0, nu=0.45, terms=[(0.3, 1.0), (0.4, 20.0)])            # 粘弾性（MPa、秒）
CRP = dict(E=150000.0, nu=0.3, A=1e-15, n=5.0)                          # クリープ（MPa、時間）

# 引張試験の例（説明用に作った値）：公称ひずみ [%]、公称応力 [MPa]
TEST = np.array([[.2, 300], [1, 335], [2, 368], [4, 412], [6, 440], [8, 458], [10, 470], [12, 477], [15, 481]])
E_T = 205000.0


def true_curve(t=TEST):
    """公称 → 真応力、対数ひずみ、塑性ひずみ"""
    e, s = t[:, 0] / 100, t[:, 1]
    sig, eps = s * (1 + e), np.log(1 + e)
    return sig, eps, eps - sig / E_T


def table():
    sig, _, pl = true_curve(); tab = np.column_stack([pl, sig]); tab[0, 0] = 0.0
    return tab


CUBE = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], float), np.arange(8)[None]


def sym(N):
    return [(i, k, 0.0) for k in range(3) for i in np.where(N[:, k] == 0)[0]]


def fcase(name, N, E, base, steps, matl, loads=(), form="BBAR", mat=dict(E=1.0, nu=0.3)):
    """steps：!STEP の行。(本文の行のリスト, 動かす変位のリスト, 荷重の番号のリスト)"""
    write_case(name, name[9:], N, E, 361, "SOLID", "", mat, base, [], solver="DIRECT", solution="NLSTATIC",
               out=["DISP, ON", "REACTION, ON", "NSTRESS, ON", "NMISES, ON", "ISTRESS, ON", "PL_ISTRAIN, ON"])
    t = ""
    for g, (_, bc, _) in enumerate(steps, 2):
        t += f"!BOUNDARY, GRPID={g}\n" + "".join(f"{i+1}, {k+1}, {k+1}, {v:.15g}\n" for i, k, v in bc) if bc else ""
    for g, ld in enumerate(loads, 1):
        t += f"!CLOAD, GRPID={g}\n" + "".join(f"{i+1}, {k+1}, {v:.15g}\n" for i, k, v in ld)
    t += f"!SECTION, SECNUM=1, FORM361={form}\n"
    for g, (head, bc, ls) in enumerate(steps, 2):
        t += head + "\nBOUNDARY, 1\n" + (f"BOUNDARY, {g}\n" if bc else "") + "".join(f"LOAD, {k}\n" for k in ls)
    p = FR / name / "model.cnt"; s = p.read_text().replace("!BOUNDARY\n", "!BOUNDARY, GRPID=1\n", 1)
    p.write_text(s.replace("!OUTPUT_RES", t + "!MATERIAL, NAME=MAT1\n" + matl + "\n!OUTPUT_RES"), newline="\n")


def fres(name, k):
    log = (FR / name / "solver.log").read_text(errors="replace"); assert "Completed" in log and "Fail" not in log, name
    n, e = read_result(FR / name / f"model.res.0.{k}")
    return n, np.stack([e[f"GaussSTRESS{q}"] for q in range(1, 9)], 1), e


def nres(name):
    return max(int(p.name.split(".")[-1]) for p in (FR / name).glob("model.res.0.*"))


# ---- 4点曲げ：右半分。x < 30 は曲げモーメントが一定 ----
BND = dict(E=205000.0, nu=0.3, sy=250.0, H=0.0)
HB, WB, X1, X2 = 10.0, 5.0, 30.0, 55.0                                  # 高さ、幅、押す位置、支える位置
MY = BND["sy"] * WB * HB**2 / 6                                         # 降伏が始まる曲げモーメント


def beam(nx=48, ny=20, nz=2):
    """節点、要素、拘束、曲げモーメントが 1 N mm になる節点力"""
    N, E = hexa(nx, ny, nz, 60.0, HB, WB); N = N - [0, HB / 2, 0]
    mid = [i for i in np.where(N[:, 0] == 0)[0] if abs(N[i, 1]) < 1e-9]
    bc = [(i, 0, 0.0) for i in np.where(N[:, 0] == 0)[0]] + [(i, 1, 0.0) for i in mid] + [(i, 2, 0.0) for i in np.where(N[:, 2] == 0)[0]]
    f = np.zeros_like(N)
    for x, s in ((X1, -1), (X2, 1)):
        on = np.where(np.isclose(N[:, 0], x))[0]
        assert len(on)                                                  # 力をかける位置に節点があること
        w = np.where(np.isclose(abs(N[on, 1]), HB / 2), .5, 1) * np.where(np.isclose(N[on, 2] % WB, 0), .5, 1)
        f[on, 1] = s * w / w.sum() / (X2 - X1)
    return N, E, bc, f


def kappa(m):
    """曲げモーメント m（M/MY）のときの曲率（降伏の始まりを 1 とする）。硬化なし"""
    return m if m <= 1 else 1 / np.sqrt(3 - 2 * m)


def bend_stress(y, m):
    """高さ y（中央が 0、上が圧縮）の応力"""
    return -np.clip(BND["sy"] * kappa(m) * y / (HB / 2), -BND["sy"], BND["sy"])


# ---- 円筒のクリープ ----
PC = 50.0                                                               # 内圧 [MPa]
TS = [(20, 5.0), (20, 45.0), (30, 100.0)]                               # (段階の数, 時間の刻み [h])


def creep_cyl(r):
    """十分に時間がたったときの応力（平面ひずみ）。半径方向、周方向"""
    k = 2 / CRP["n"]; q = PC / ((RB / RA)**k - 1); x = (RB / r)**k
    return q * (1 - x), q * (1 - (1 - k) * x)


def polar(s, X):
    r = np.hypot(X[..., 0], X[..., 1]); c, n = X[..., 0] / r, X[..., 1] / r
    return r, s[..., 0]*c*c + s[..., 1]*n*n + 2*s[..., 3]*c*n, s[..., 0]*n*n + s[..., 1]*c*c - 2*s[..., 3]*c*n


def gauss_x(N, E):
    from fem_tl import shape_dn
    return np.einsum("qa,eai->eqi", np.array([q for q, _ in shape_dn(3)]), N[E])
