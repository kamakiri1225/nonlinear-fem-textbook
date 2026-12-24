"""部品の点検：Python と FrontISTR で同じ問題を解き、温度・変位・応力が一致するかを見る"""
import numpy as np
from mesh import *; import fem; from fistr_io import *
E, nu, al, k, rho, c = 1.1e11, .27, 1e-5, 48., 7200., 460.
for dim, kind, ic in ((2, "plane_stress", 0), (2, "plane_strain", 0), (3, "solid", 0), (3, "solid", 1)):
    ax = [np.linspace(0, .1, 6), np.linspace(0, .04, 4)] + ([np.linspace(0, .03, 3)] if dim == 3 else [])
    X, el = grid(*ax); of = outer_faces(el); L = pick(X, of, lambda p: p[:, 0] < 1e-9); R = pick(X, of, lambda p: p[:, 1] > .04 - 1e-9)
    H, fh = fem.film(X, R[2], 50., 20.); Kc = fem.conduction(X, el, k); f = fem.flux(X, L[2], 2e4) + fh; C = fem.capacity(X, el, rho * c)
    T = fem.solve(Kc + H, f); Tt = fem.transient(C, Kc + H, f, np.full(len(X), 20.), 10., 20, 1.0)
    base = f"test/{kind}{ic}"; d = FR / base; d.mkdir(parents=True, exist_ok=True)
    write_mesh(d / "heat.msh", X, el, [("M", [(rho,), (c,), (k,)])], kind=kind, sgrp=dict(QIN=L, AIR=R))
    write_mesh(d / "model.msh", X, el, [("M", [(E, nu), (rho,), (al,)])], kind=kind, ngrp=dict(FIX=np.where(X[:, 0] < 1e-9)[0]))
    bc = "!SFLUX\nQIN, 20000.\n!SFILM\nAIR, 50., 20.\n!SOLVER, METHOD=CG, PRECOND=1, ITERLOG=NO, TIMELOG=NO\n10000, 1\n1e-10, 1.0, 0.0\n!WRITE, RESULT"
    write_case(base + "/h", "!SOLUTION, TYPE=HEAT\n!HEAT\n0.0\n" + bc, "../heat.msh"); run(base + "/h")
    write_case(base + "/t", "!SOLUTION, TYPE=HEAT\n!HEAT, BETA=1.0\n10.0, 200.0\n!INITIAL_CONDITION, TYPE=TEMPERATURE\nALL, 20.0\n" + bc, "../heat.msh"); run(base + "/t")
    fix = "\n".join(f"FIX, {i}, {i}, 0.0" for i in range(1, dim + 1))
    write_case(base + "/s", ("" if ic or dim == 2 else "!SECTION, SECNUM=1, FORM361=FI\n") + f"!SOLUTION, TYPE=STATIC\n!BOUNDARY\n{fix}\n!TEMPERATURE, READRESULT=1, SSTEP=1\n!REFTEMP\n20.0\n!INITIAL_CONDITION, TYPE=TEMPERATURE\nALL, 20.0\n!SOLVER, METHOD=DIRECT\n10000, 1\n1e-10, 1.0, 0.0\n!OUTPUT_RES\nISTRESS, ON\n!WRITE, RESULT",
               "../model.msh", [("fstrTEMP", "IN", "../h/model.res")]); run(base + "/s")
    m = fem.Elastic(X, el, [(E, nu, al)], kind=kind, ic=bool(ic)); fx = {n * dim + i: 0. for n in np.where(X[:, 0] < 1e-9)[0] for i in range(dim)}
    u = m.solve(m.thermal(T - 20), fx); s = m.stress(u, T - 20)
    a, _ = read_res(base + "/h", 1); b, _ = read_res(base + "/t", 20); q, e = read_res(base + "/s", 1)
    print(kind, ic, "定常", abs(a["TEMPERATURE"][:, 0] - T).max(), "非定常", abs(b["TEMPERATURE"][:, 0] - Tt[-1]).max(), T.max(), "変位 µm", abs(q["DISPLACEMENT"][:, :dim] - u).max() * 1e6, abs(u).max() * 1e6, list(e)[:3], end=" ")
    print("応力", abs(e["GaussSTRESS1"][:, 0] - s[:, 0, 0]).max() / 1e6, abs(s).max() / 1e6)
