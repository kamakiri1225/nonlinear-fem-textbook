"""1・2・4・5・6 章で使う部品：立体のモード、周波数応答、FrontISTR の固有値解析と周波数応答。単位は m, kg, s, N"""
import re
import numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as spl
import fem
from mesh import grid, outer_faces, pick
from fistr_solid import FR, ROOT, write_mesh, write_case, run, read_res, write_vtu

STEEL = dict(E=2.05e11, nu=.3, rho=7850.)
IRON = dict(E=1.1e11, nu=.27, rho=7200.)          # 鋳鉄
mat = lambda n, m: (n, [(m["E"], m["nu"]), (m["rho"],)])
LU = "!SOLVER, METHOD=DIRECT, ITERLOG=NO, TIMELOG=NO\n20000, 1\n1e-8, 1.0, 0.0\n"


def modes(X, el, m, n, fix=(), shift=0.):
    """K φ = ω² M φ を低い方から n 個。φ^T M φ = 1。返すのは 固有振動数 [Hz]、形 (n, 節点, 3)、質量の配列、K"""
    e = fem.Elastic(X, el, [(m["E"], m["nu"], 0.)], ic=True); M = np.repeat(fem.capacity(X, el, m["rho"]), 3)
    fr = np.setdiff1d(np.arange(X.size), [3 * a + i for a in fix for i in range(3)])
    lam, v = spl.eigsh(e.K[fr][:, fr].tocsc(), n, sp.diags(M[fr]).tocsc(), sigma=shift); o = np.argsort(lam)
    ph = np.zeros((n, X.size)); ph[:, fr] = v[:, o].T; ph /= np.sqrt((ph**2 @ M))[:, None]
    return np.sqrt(np.maximum(lam[o], 0)) / 2 / np.pi, ph.reshape(n, -1, 3), M, e.K


def frf(f, fn, zeta, a, b):
    """モードの足し算で、点 b を 1 N で押したときの点 a の変位 [m/N]。a, b は各モードの値"""
    w, wn = 2 * np.pi * np.asarray(f)[:, None], 2 * np.pi * np.asarray(fn)
    return (a * b / (wn**2 - w**2 + 2j * np.asarray(zeta) * wn * w)).sum(1)


def fistr_eigen(name, X, el, m, n, fix=(), extra=""):
    """FrontISTR の固有値解析。返すのは 固有振動数 [Hz] と形（質量で大きさをそろえる）"""
    d = FR / name; d.mkdir(parents=True, exist_ok=True)
    write_mesh(d / "model.msh", X, el, [mat("MAT", m)], ngrp=dict(FIX=fix, ALLN=np.arange(len(X))) if len(fix) else dict(ALLN=np.arange(len(X))))
    bc = "!BOUNDARY\nFIX, 1, 3, 0.0\n" if len(fix) else ""
    write_case(name, f"!SOLUTION, TYPE=EIGEN\n!EIGEN\n{n}, 1.0E-8, 300\n" + bc + extra + LU + "!OUTPUT_RES\nDISP, ON\n!WRITE, RESULT"); run(name)
    f = [float(r[2]) for r in re.findall(r"^\s*(\d+)\s+(\S+)\s+\S+\s+(\S+)\s", (d / "0.log").read_text().split("NO.")[1], re.M)][:n]
    M = np.repeat(fem.capacity(X, el, m["rho"]), 3); ph = np.array([read_res(name, i + 1)[0]["DISPLACEMENT"].ravel() for i in range(n)])
    return np.array(f), (ph / np.sqrt(ph**2 @ M)[:, None]).reshape(n, -1, 3)


def mac(A, B):
    """2 組の形の似ている度合い（0〜1）。A, B は (モード, 測った点の値)"""
    return abs(A.conj() @ B.T)**2 / np.outer((abs(A)**2).sum(1), (abs(B)**2).sum(1))


def save(ch, **kw):
    p = ROOT / "results" / ch; p.mkdir(parents=True, exist_ok=True); np.savez_compressed(p / "calc.npz", **kw)


def load(ch):
    return np.load(ROOT / "results" / ch / "calc.npz", allow_pickle=True)


def at(X, *p):
    return int(np.argmin(((X - np.array(p))**2).sum(1)))
