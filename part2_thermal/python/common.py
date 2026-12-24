"""各章で使う短い部品：材料、FrontISTR の書き出しのまとめ、結果の保存"""
import json
from pathlib import Path
import numpy as np
import fem
from mesh import grid, outer_faces, pick
from fistr_io import FR, ROOT, write_mesh, write_case, run, read_res, write_vtu

STEEL = dict(E=2.05e11, nu=.3, rho=7850., al=1.2e-5, k=50., c=480.)
ALUMI = dict(E=7.0e10, nu=.33, rho=2700., al=2.3e-5, k=200., c=900.)
IRON = dict(E=1.1e11, nu=.27, rho=7200., al=1.0e-5, k=48., c=460.)          # 鋳鉄
heat_mat = lambda n, m: (n, [(m["rho"],), (m["c"],), (m["k"],)])            # 熱：密度、比熱、熱伝導率
solid_mat = lambda n, m: (n, [(m["E"], m["nu"]), (m["rho"],), (m["al"],)])  # 構造：E と ν、密度、線膨張係数
CG = "!SOLVER, METHOD=CG, PRECOND=1, ITERLOG=NO, TIMELOG=NO\n20000, 1\n1e-10, 1.0, 0.0\n"
LU = "!SOLVER, METHOD=DIRECT\n20000, 1\n1e-10, 1.0, 0.0\n"


def heat_case(name, mesh, bc, dt=0., end=None, beta=1.0, T0=None, every=1, extra=""):
    """熱伝導の計算。dt=0 は定常。T0 は初期温度"""
    c = "!SOLUTION, TYPE=HEAT\n" + (f"!HEAT{f', BETA={beta}' if beta else ''}\n{dt}, {end}\n" if dt else "!HEAT\n0.0\n") + extra
    if T0 is not None:
        c += f"!INITIAL_CONDITION, TYPE=TEMPERATURE\nALL, {T0}\n"
    write_case(name, c + bc + "\n" + CG + f"!WRITE, RESULT, FREQUENCY={every}", mesh); run(name)


def temp(name, step):
    return read_res(name, step)[0]["TEMPERATURE"][:, 0]


def static_case(name, mesh, bc, heat=None, step=1, Tref=20., fi=True, load=""):
    """熱応力の計算。heat の step 番目の温度を読む。fi=True は 8 点積分（Python と同じ要素）"""
    c = ("!SECTION, SECNUM=1, FORM361=FI\n" if fi else "") + "!SOLUTION, TYPE=STATIC\n!BOUNDARY\n" + bc + "\n" + load
    if heat:
        c += f"!TEMPERATURE, READRESULT={step}, SSTEP={step}\n!REFTEMP\n{Tref}\n!INITIAL_CONDITION, TYPE=TEMPERATURE\nALL, {Tref}\n"
    write_case(name, c + LU + "!OUTPUT_RES\nDISP, ON\nISTRESS, ON\nNSTRESS, ON\nNMISES, ON\n!WRITE, RESULT", mesh,
               [("fstrTEMP", "IN", f"../{heat}/model.res")] if heat else []); run(name)


def save(ch, **kw):
    """results/chNN/calc.npz に数字を残す"""
    p = ROOT / "results" / ch; p.mkdir(parents=True, exist_ok=True); np.savez_compressed(p / "calc.npz", **kw)


def load(ch):
    return np.load(ROOT / "results" / ch / "calc.npz", allow_pickle=True)


def at(nodes, *p):
    """座標 p にいちばん近い節点"""
    return int(np.argmin(((nodes - np.array(p))**2).sum(1)))
