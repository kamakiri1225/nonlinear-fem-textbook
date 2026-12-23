"""8章の例題：形、理論、FrontISTR の入力。幅 10、厚さ 2、ν = 0（理論と比べやすくするため）"""
import numpy as np
import fem2d as fe
from fem_tl import TL
from ch03_03_make_frontistr import hexa
from ch05_models import fcase, nres
from fistr_io import ROOT as FR, read_result

EM, L, H, W = 205000.0, 100.0, 2.0, 10.0
EI = EM * W * H**3 / 12; PCR = np.pi**2 * EI / (4 * L**2)               # 片持ちの柱の座屈荷重
D2 = np.diag([EM, EM, EM / 2])                                          # ν = 0 の平面


def beam(nx=400, ny=4):
    """片持ちはり（y は厚さの中央が 0）。モデル、節点、自由な自由度、先端の節点、中央の先端"""
    N, E = fe.rect_mesh(L, H, nx, ny); N = N - [0, H / 2]; fix = np.where(N[:, 0] == 0)[0]
    tip = np.where(np.isclose(N[:, 0], L))[0]; w = np.ones(len(tip)); w[[0, -1]] = .5
    return TL(N, E, D2, W), N, E, np.setdiff1d(np.arange(N.size), np.r_[2 * fix, 2 * fix + 1]), tip, w / w.sum()


SPAN, RISE = 200.0, 10.0


def arch(nx=200, ny=4, half=True, rise=RISE):
    """両端を固定した浅いアーチ（円弧）。half なら右半分。0 が頂点"""
    N, E = fe.rect_mesh(1, 1, nx, ny); R = (SPAN**2 / 4 + rise**2) / (2 * rise); a = np.arcsin(SPAN / 2 / R)
    t = N[:, 0] * a if half else (2 * N[:, 0] - 1) * a; r = R + (N[:, 1] - .5) * H; X = np.column_stack([r * np.sin(t), r * np.cos(t) - (R - rise)]); X[np.abs(X) < 1e-10] = 0
    end = np.where(np.isclose(np.abs(t), a))[0]; mid = np.where(np.isclose(t, 0))[0]; fix = np.r_[2 * end, 2 * end + 1, 2 * mid] if half else np.r_[2 * end, 2 * end + 1]
    top = mid[np.argmax(X[mid, 1])]; return TL(X, E, D2, W), X, E, np.setdiff1d(np.arange(X.size), fix), end, mid, top


# ---- 理論：伸びないはりの大たわみ（エラスティカ）----
def elastica(q, ang, n=4000):
    """q = P L²/EI、ang：荷重の向き（はりの軸から測った角度）。先端の (x, y) / L。根元が固定、先端が自由"""
    s = 1 / n
    def shoot(th1):                                                     # 先端（曲率 0、角度 th1）から根元へ
        th, k, x, y = th1, 0.0, 0.0, 0.0; g = lambda t: q * np.sin(ang - t)
        for _ in range(n):
            a1, b1 = -k, g(th); a2, b2 = -(k + s/2*b1), g(th + s/2*a1); a3, b3 = -(k + s/2*b2), g(th + s/2*a2); a4, b4 = -(k + s*b3), g(th + s*a3)
            t2 = th + s/6*(a1 + 2*a2 + 2*a3 + a4); m = th + s/2*a2; x += s/6*(np.cos(th) + 4*np.cos(m) + np.cos(t2)); y += s/6*(np.sin(th) + 4*np.sin(m) + np.sin(t2)); th = t2; k += s/6*(b1 + 2*b2 + 2*b3 + b4)
        return th, x, y
    lo, hi = 1e-6, ang - 1e-9
    f = lambda t: shoot(t)[0]
    c = np.linspace(lo, hi, 25); v = [f(t) for t in c]
    j = [i for i in range(24) if v[i] * v[i+1] < 0]
    if not j: return 1.0, 0.0
    lo, hi = c[j[-1]], c[j[-1] + 1]; s0 = np.sign(f(lo))
    for _ in range(45):
        m = (lo + hi) / 2; lo, hi = (m, hi) if np.sign(f(m)) == s0 else (lo, m)
    return shoot(lo)[1:]


def lateral(r):
    """軸の力が r（座屈荷重との比、圧縮が正）のときの、横の硬さの比（理論）"""
    if abs(r) < 1e-9: return 1.0
    k = np.pi / 2 * np.sqrt(abs(r)); return k**3 / (3 * (np.tan(k) - k)) if r > 0 else k**3 / (3 * (k - np.tanh(k)))


# ---- FrontISTR：平面のモデルを、奥行き 1 要素の立体にする ----
def solid(N, E):
    n = len(N); return np.vstack([np.column_stack([N, np.zeros(n)]), np.column_stack([N, np.full(n, W)])]), np.hstack([E, E + n])


def gcase(name, N, E, bc2, steps, loads=()):
    """bc2, 荷重：平面の (節点, 向き, 値)。荷重は手前と奥に半分ずつ"""
    X, H8 = solid(N, E); n = len(N); two = lambda b, c=1.0: [(i + j, k, c * v) for i, k, v in b for j in (0, n)]
    fcase(name, X, H8, two(bc2) + [(i, 2, 0.0) for i in range(2 * n)], [(h, two(m), ls) for h, m, ls in steps], f"!ELASTIC\n{EM}, 0.0", [two(l, .5) for l in loads], form="FI", mat=dict(E=EM, nu=0.0))


def gres(name, k, n):
    log = (FR / name / "solver.log").read_text(errors="replace"); return read_result(FR / name / f"model.res.0.{k}")[0]["DISPLACEMENT"][:n, :2]
