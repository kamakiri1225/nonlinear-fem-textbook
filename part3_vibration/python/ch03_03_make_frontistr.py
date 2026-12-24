"""3章：FrontISTR の入力を作る（012〜017）"""
import numpy as np
from ch03_models import *
from fistr_io import ROOT, write_case

mat = dict(E=E, nu=nu, rho=RHO)
L, H, W = 100.0, 10.0, 20.0
CTRL = ("!MESH, NAME=fstrMSH, TYPE=HECMW-ENTIRE\nmodel.msh\n!CONTROL, NAME=fstrCNT\nmodel.cnt\n"
        "!RESULT, NAME=fstrRES, IO=OUT\nmodel.res\n!RESULT, NAME=vis_out, IO=OUT\nmodel_vis\n")


def patch(name, cnt=None, amp=None, extra_msh=()):
    """write_case が作ったファイルに、動解析の行を足す"""
    d = ROOT / name
    if cnt:
        s = (d / "model.cnt").read_text()
        for a, b in cnt:
            assert a in s, a
            s = s.replace(a, b)
        (d / "model.cnt").write_text(s, newline="\n")
    if amp:
        s = (d / "model.msh").read_text().replace("!END\n", "")
        s += "!AMPLITUDE, NAME=AMP1\n" + "".join(f"{v:.12g}, {t:.12g}\n" for t, v in amp) + "!END\n"
        (d / "model.msh").write_text(s, newline="\n")


def hexa(nx, ny, nz, L, H, W):
    k = lambda i, j, m: m * (ny + 1) * (nx + 1) + j * (nx + 1) + i
    N = np.array([[L*i/nx, H*j/ny, W*m/nz] for m in range(nz+1) for j in range(ny+1) for i in range(nx+1)])
    E = np.array([[k(i,j,m), k(i+1,j,m), k(i+1,j+1,m), k(i,j+1,m), k(i,j,m+1), k(i+1,j,m+1), k(i+1,j+1,m+1), k(i,j+1,m+1)]
                  for m in range(nz) for j in range(ny) for i in range(nx)])
    return N, E


def face_load(nodes, x, total, axis=1):
    """x の断面に、下向きの力を面積の割合で分ける"""
    idx = np.where(np.isclose(nodes[:, 0], x))[0]
    w = np.ones(len(idx))
    for a in range(1, nodes.shape[1]):
        c = nodes[idx, a]
        w *= np.where(np.isclose(c, c.min()) | np.isclose(c, c.max()), .5, 1)
    return [(i, axis, -total * v / w.sum()) for i, v in zip(idx, w)]


DYN = """!DYNAMIC, TYPE={kind}
1, 1
0.0, {tend:.10g}, {n}, {dt:.10g}
0.5, 0.25
1, 1, {rm:.12g}, {rk:.12g}
{every}, {node}, 1
1, 1, 1, 1, 1, 1"""

if __name__ == "__main__":
    b = Beam()
    bc = [(i, k, 0.0) for i in b.fixed for k in range(2)]
    # 012：2次元の固有値
    write_case("20261222_012_eigen_2d", "eigen, cantilever, plane stress", b.nodes, b.elems, 241, "SOLID, SECOPT=0", f"{W}",
               mat, bc, [], out=["DISP, ON"], solver="DIRECT", solution="EIGEN", steps=["!EIGEN", "6, 1.0E-8, 60"])
    # 013：立体の固有値
    N3, E3 = hexa(40, 4, 8, L, H, W)
    bc3 = [(i, k, 0.0) for i in np.where(N3[:, 0] == 0)[0] for k in range(3)]
    write_case("20261222_013_eigen_3d", "eigen, cantilever, hex8", N3, E3, 361, "SOLID", "", mat, bc3, [],
               out=["DISP, ON"], solver="DIRECT", solution="EIGEN", steps=["!EIGEN", "8, 1.0E-8, 60"])
    # 014：周波数応答（013 の結果を読む）
    al, be = dy.rayleigh(2*np.pi*800, 2*np.pi*5000, .02, .02)
    tip = int(np.argmin(abs(N3 - [L, H/2, W/2]).sum(1))) + 1
    name = "20261222_014_frequency_response"
    write_case(name, "frequency response, modal", N3, E3, 361, "SOLID", "", mat, bc3, [], out=["DISP, ON"], solver="DIRECT",
               solution="DYNAMIC", steps=[f"!DYNAMIC\n11, 2\n0.0, 6000.0, 240, 800.0\n0.0, 0.00125\n1, 1, {al:.10g}, {be:.10g}\n1, {{M}}, {tip}\n1, 1, 1, 1, 1, 1",
                                          "!EIGENREAD\neigen_0.log\n1, 8"])
    fl = "\n".join(f"{n+1}, {k+1}, {v:.12g}" for n, k, v in face_load(N3, L, 100.0))
    patch(name, [("!WRITE, RESULT\n", ""), ("{M}", "1"), ("!OUTPUT_RES", "!FLOAD, LOAD CASE=1\n" + fl + "\n!OUTPUT_RES")])
    (ROOT / name / "hecmw_ctrl.dat").write_text(CTRL + "!RESULT, NAME=fstrDYNA, IO=OUT\nmodel_dyna.res\n!RESULT, NAME=result-in, IO=IN\n"
                                                "../20261222_013_eigen_3d/model.res\n", newline="\n")
    # 015：時刻歴（線形、レイリー減衰）、016：材料ごとの減衰
    dt, n, T = 1e-5, 600, 5e-4
    tip2 = b.node(L, H/2) + 1
    amp = [(i*dt, np.sin(np.pi*i*dt/T) if i*dt < T else 0.0) for i in range(n + 1)]
    for no, kind, rm, rk in (("015_transient_rayleigh", "LINEAR", al, be), ("016_transient_material_damping", "LINEAR", 0, 0)):
        name = "20261222_" + no
        write_case(name, no, b.nodes, b.elems, 241, "SOLID, SECOPT=0", f"{W}", mat, bc,
                   [(i, k, v) for i, k, v in face_load(b.nodes, L, 100.0)], out=["DISP, ON"], solver="CG", solution="DYNAMIC",
                   steps=[DYN.format(kind=kind, tend=dt*n, n=n, dt=dt, rm=rm, rk=rk, every=n, node=tip2)])
        patch(name, [("!CLOAD", "!CLOAD, AMP=AMP1"), ("!WRITE, RESULT", f"!WRITE, RESULT, FREQUENCY={n}")], amp)
    # 016 は、右半分だけ減衰の大きい材料にする
    d = ROOT / "20261222_016_transient_material_damping"
    s = (d / "model.msh").read_text()
    left, right = [i+1 for i, c in enumerate(b.elems) if b.nodes[c, 0].mean() < L/2], [i+1 for i, c in enumerate(b.elems) if b.nodes[c, 0].mean() > L/2]
    a0, a1 = s.index("!SECTION"), s.index("!AMPLITUDE")
    sec = "".join(f"!EGROUP, EGRP={g}\n" + "\n".join(map(str, ids)) + "\n" for g, ids in (("LEFT", left), ("RIGHT", right)))
    for g, m in (("LEFT", "MAT1"), ("RIGHT", "MAT2")):
        sec += f"!SECTION, TYPE=SOLID, EGRP={g}, MATERIAL={m}, SECOPT=0\n{W}\n"
    for m in ("MAT1", "MAT2"):
        sec += f"!MATERIAL, NAME={m}, ITEM=2\n!ITEM=1, SUBITEM=2\n{E}, {nu}\n!ITEM=2, SUBITEM=1\n{RHO}\n"
    (d / "model.msh").write_text(s[:a0] + sec + s[a1:], newline="\n")
    patch(d.name, [("!OUTPUT_RES", "!MATERIAL, NAME=MAT1\n!DAMPING, RM=0.0, RK=1.0e-6\n"
                                   "!MATERIAL, NAME=MAT2\n!DAMPING, RM=0.0, RK=2.0e-5\n!OUTPUT_RES")])
    # 017：大変形の時刻歴（両端固定、立体）
    dt, n, T, P = 1e-5, 250, 5e-4, 250.0
    amp = [(i*dt, np.sin(np.pi*i*dt/T) if i*dt < T else 0.0) for i in range(n + 1)]
    N3, E3 = hexa(100, 4, 1, 100.0, 2.0, 5.0)
    # 2次元要素（241）は、大変形の時刻歴に対応していない（FrontISTR 5.9 はエラーで止まる）
    name, dim = "20261222_017_nonlinear_transient_3d", 3
    on = np.where((N3[:, 0] == 0) | (N3[:, 0] == 100))[0]
    mid = int(np.argmin(abs(N3 - [50, 1, 0]).sum(1))) + 1
    write_case(name, "large deflection", N3, E3, 361, "SOLID", "", mat, [(i, k, 0.0) for i in on for k in range(dim)],
               face_load(N3, 50.0, P), out=["DISP, ON"], solver="CG", solution="DYNAMIC",
               steps=[DYN.format(kind="NONLINEAR", tend=dt*n, n=n, dt=dt, rm=0, rk=0, every=n, node=mid)])
    patch(name, [("!CLOAD\n", "!CLOAD, GRPID=1, AMP=AMP1\n"), ("!BOUNDARY\n", "!BOUNDARY, GRPID=1\n"),
                 ("!WRITE, RESULT", f"!WRITE, RESULT, FREQUENCY=5"),
                 ("!OUTPUT_RES", "!SECTION, SECNUM=1, FORM361=FI\n"
                  "!STEP, CONVERG=1.0e-8\nBOUNDARY, 1\nLOAD, 1\n!OUTPUT_RES")], amp)
