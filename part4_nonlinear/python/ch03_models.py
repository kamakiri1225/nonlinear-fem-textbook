"""第3章の例題：形、拘束、FrontISTR の入力"""
import numpy as np
from ch01_models import grid
from fistr_io import ROOT as FR, write_case, read_result
import fem_contact as fc

EM, NU = 205000.0, 0.3
FACE = {1: (0, 1, 2, 3), 2: (4, 5, 6, 7), 3: (0, 1, 5, 4), 4: (1, 2, 6, 5), 5: (2, 3, 7, 6), 6: (3, 0, 4, 7)}      # FrontISTR の面の番号
OUTW = {3: (0, 1, 5, 4), 4: (1, 2, 6, 5), 5: (2, 3, 7, 6), 6: (3, 0, 4, 7)}


def pair(a, b):
    """2 つの物体を、節点をつなげずに並べる"""
    return np.vstack([a[0], b[0]]), np.vstack([a[1], b[1] + len(a[0])]), len(a[0]), len(a[1])


def faces(E, ids, no):
    return E[ids][:, FACE[no]]


# ---- すき間のある二重円筒 ----
GAP, RA, RM, RB = 0.05, 100.0, 150.0, 200.0


def ring(r0, r1, nr=6, nt=16, w=10.0):
    r, t = np.linspace(r0, r1, nr + 1), np.linspace(0, np.pi / 2, nt + 1)
    P = np.array([[[[a * np.cos(b), a * np.sin(b), z] for z in (0, w)] for b in t] for a in r]); P[np.abs(P) < 1e-10] = 0
    return grid(P)


def two_rings(g=GAP):
    """g：すき間。負にすると、外側の円筒が小さい（焼きばめ）"""
    A, B = ring(RA, RM), ring(RM + g, RB + g); N, E, n1, e1 = pair(A, B)
    nr, nt = 6, 16; hi = [j * nr + nr - 1 for j in range(nt)]; lo = [e1 + j * nr for j in range(nt)]
    bc = [(i, 0, 0.0) for i in np.where(N[:, 0] == 0)[0]] + [(i, 1, 0.0) for i in np.where(N[:, 1] == 0)[0]] + [(i, 2, 0.0) for i in range(len(N))]
    f = np.zeros_like(N)
    for j in range(nt):                                                 # 内圧 1 MPa
        q = E[j * nr][[0, 3, 7, 4]]; X = N[q]; s, t = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1])
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b = a / 3**.5, b / 3**.5; w = (1 + s*a) * (1 + t*b) / 4; n = np.cross((s * (1 + t*b) / 4) @ X, (t * (1 + s*a) / 4) @ X); n *= np.sign(n @ (X.mean(0) * [1, 1, 0])); f[q] += w[:, None] * n
    return N, E, bc, f, (hi, 4), (lo, 6)


def lame(p1, p2, a, b, r):
    """内圧 p1、外圧 p2 の円筒の、半径方向の変位（平面ひずみ）と周方向の応力"""
    A, B = (p1 * a**2 - p2 * b**2) / (b**2 - a**2), (p1 - p2) * a**2 * b**2 / (b**2 - a**2)
    return (1 + NU) / EM * ((1 - 2*NU) * A * r + B / r), A + B / r**2


def ring_pc(p):
    """内圧 p のときの接触圧力（すき間が閉じる前は 0）"""
    a = lame(1, 0, RA, RM, RM)[0]; b = -lame(0, 1, RA, RM, RM)[0] + lame(1, 0, RM + GAP, RB + GAP, RM + GAP)[0]
    return max((a * p - GAP) / b, 0.0)


# ---- ヘルツ接触：円柱（半径 50）を平らな板に押す。右半分、平面ひずみ、奥行き 1 mm ----
RH = 50.0


def spaced(h=.2, n=20, L=20.0, m=14):
    """0 から n 個は間隔 h、そこから L まで m 個でだんだん粗く"""
    lo, hi = 1.0, 3.0
    for _ in range(100):
        q = (lo + hi) / 2; lo, hi = (q, hi) if h * sum(q**k for k in range(1, m + 1)) < L - h * n else (lo, q)
    return np.r_[np.arange(n + 1) * h, h * n + h * np.cumsum(q ** np.arange(1, m + 1))]


def hertz(h=.2, n=20, m=14):
    x = spaced(h, n, 20.0, m); t = x / x[-1]; s = RH - np.sqrt(RH**2 - x**2); k = len(x) - 1
    up = grid(np.array([[[[a, c + (20 - c) * b, z] for z in (0, 1.)] for b in t] for a, c in zip(x, s)]))
    lo = grid(np.array([[[[a, -b, z] for z in (0, 1.)] for b in x[::-1]] for a in x]))
    N, E, n1, e1 = pair(up, lo); N[np.abs(N) < 1e-12] = 0
    top, bot = np.where(N[:n1, 1] > 20 - 1e-9)[0], np.where(N[:, 1] < -20 + 1e-9)[0]
    bc = [(i, 0, 0.0) for i in np.where(N[:, 0] == 0)[0]] + [(i, 2, 0.0) for i in range(len(N))] + [(i, 1, 0.0) for i in bot]
    return N, E, bc, top, (list(range(k)), 3), ([e1 + (k - 1) * k + i for i in range(k)], 5), x


def hertz_theory(P):
    """1 mm あたりの力 P [N/mm]（両側の合計）→ 接触の半幅、最大圧力"""
    Es = EM / (2 * (1 - NU**2)); a = np.sqrt(4 * P * RH / (np.pi * Es)); return a, 2 * P / (np.pi * a)


# ---- 摩擦：ブロック（幅 20、高さ 10）を台に押しつけて、横に動かす ----
MU, PB = 0.3, 50.0


def block():
    g = lambda x0, x1, y0, y1: grid(np.array([[[[a, b, z] for z in (0, 1.)] for b in np.linspace(y0, y1, int(y1 - y0) + 1)] for a in np.linspace(x0, x1, int(x1 - x0) + 1)]))
    N, E, n1, e1 = pair(g(10, 30, 0, 10), g(0, 40, -10, 0))
    top, bot = np.where(N[:, 1] == 10)[0], np.where(N[:, 1] == -10)[0]
    bc = [(i, 2, 0.0) for i in range(len(N))] + [(i, k, 0.0) for i in bot for k in (0, 1)]
    f = np.zeros_like(N); w = np.where((N[top, 0] == 10) | (N[top, 0] == 30), .5, 1) * .5; f[top, 1] = -w * PB
    return N, E, bc, f, top, (list(range(20)), 3), ([e1 + 9 * 40 + i for i in range(40)], 5)


def ccase(name, N, E, base, steps, sl, ma, mu, loads=(), inter="SSLID", param=None, tpen=None, algo="SLAGRANGE", extra=""):
    """接触の入力。steps：(!STEP の行, 動かす変位, 荷重の番号)"""
    out = ["DISP, ON", "REACTION, ON", "NSTRESS, ON", "NMISES, ON", "ISTRESS, ON", "CONTACT_NFORCE, ON", "CONTACT_FRICTION, ON", "CONTACT_STATE, ON"]
    write_case(name, name[9:], N, E, 361, "SOLID", "", dict(E=EM, nu=NU), base, [], solver="GMRES", solution="NLSTATIC", out=out)
    m = FR / name / "model.msh"; s = m.read_text().replace("!END\n", "")
    for g, (ids, no) in (("SLAVE", sl), ("MASTER", ma)): s += f"!SGROUP, SGRP={g}\n" + "".join(f"{i+1}, {no}\n" for i in ids)
    m.write_text(s + "!CONTACT PAIR, NAME=CP1, TYPE=SURF-SURF\nSLAVE, MASTER\n!END\n", newline="\n")
    t = ""
    for g, (_, bc, _) in enumerate(steps, 2): t += f"!BOUNDARY, GRPID={g}\n" + "".join(f"{i+1}, {k+1}, {k+1}, {v:.15g}\n" for i, k, v in bc) if bc else ""
    for g, ld in enumerate(loads, 1): t += f"!CLOAD, GRPID={g}\n" + "".join(f"{i+1}, {k+1}, {v:.15g}\n" for i, k, v in ld)
    if param: t += "!CONTACT_PARAM, NAME=CPARAM1\n" + param + "\n"
    t += f"!CONTACT_ALGO, TYPE={algo}\n!CONTACT, GRPID=1, INTERACTION={inter}" + (", CONTACTPARAM=CPARAM1" if param else "") + extra + f"\nCP1, {mu}" + (f", {tpen}" if tpen else "") + "\n!SECTION, SECNUM=1, FORM361=FI\n"
    held = []
    for g, (head, bc, ls) in enumerate(steps, 2):
        t += head + "\nBOUNDARY, 1\n" + (f"BOUNDARY, {g}\n" if bc else "") + "".join(f"LOAD, {k}\n" for k in ls) + "CONTACT, 1\n"
    p = FR / name / "model.cnt"; s = p.read_text().replace("!BOUNDARY\n", "!BOUNDARY, GRPID=1\n", 1).replace("50000, 1\n1.0e-8, 1.0, 0.0", "50000, 1\n1.0e-10, 1.0, 0.0")
    p.write_text(s.replace("!OUTPUT_RES", t + f"!MATERIAL, NAME=MAT1\n!ELASTIC, INFINITESIMAL\n{EM}, {NU}\n!OUTPUT_RES"), newline="\n")


def cres(name, k):
    log = (FR / name / "solver.log").read_text(errors="replace"); assert "Completed" in log and "Fail" not in log, name
    return read_result(FR / name / f"model.res.0.{k}")
