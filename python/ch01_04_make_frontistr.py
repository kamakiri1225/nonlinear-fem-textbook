"""1章：FrontISTR の入力ファイルを作る（frontistr/日付_連番_名前/）"""
from pathlib import Path
import numpy as np
import fem2d as fe

ROOT = Path(__file__).resolve().parents[1] / "frontistr"
E, nu = 205000.0, 0.3

CTRL = """!MESH, NAME=fstrMSH, TYPE=HECMW-ENTIRE
model.msh
!CONTROL, NAME=fstrCNT
model.cnt
!RESULT, NAME=fstrRES, IO=OUT
model.res
!RESULT, NAME=vis_out, IO=OUT
model_vis
"""


def write_case(name, title, nodes, elems, etype, bc, load, thick, dim=2, tol="1.0e-8"):
    d = ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    m = ["!HEADER", " " + title, "!NODE"]
    for i, p in enumerate(nodes, 1):
        z = p[2] if dim == 3 else 0.0
        m.append(f"{i}, {p[0]:.8g}, {p[1]:.8g}, {z:.8g}")
    m.append(f"!ELEMENT, TYPE={etype}, EGRP=EALL")
    for i, c in enumerate(elems, 1):
        m.append(f"{i}, " + ", ".join(str(n + 1) for n in c))
    opt = ", SECOPT=0" if dim == 2 else ""        # SECOPT=0 は平面応力
    m += [f"!SECTION, TYPE=SOLID, EGRP=EALL, MATERIAL=STEEL{opt}", f"{thick}",
          "!MATERIAL, NAME=STEEL, ITEM=1", "!ITEM=1, SUBITEM=2", f"{E}, {nu}", "!END"]
    c = ["!VERSION", "3", "!SOLUTION, TYPE=STATIC", "!WRITE, RESULT", "!BOUNDARY"]
    c += [f"{n + 1}, {k + 1}, {k + 1}, {v}" for n, k, v in bc]
    c += ["!CLOAD"] + [f"{n + 1}, {k + 1}, {v:.12g}" for n, k, v in load]
    c += ["!OUTPUT_RES", "DISP, ON", "REACTION, ON", "NSTRAIN, ON", "NSTRESS, ON", "NMISES, ON",
          "ISTRAIN, ON", "ISTRESS, ON",
          "!SOLVER, METHOD=CG, PRECOND=1, ITERLOG=NO, TIMELOG=NO",
          # 許容誤差を 1e-12 など厳しくしすぎると届かず、答えが壊れることがある
          "50000, 1", f"{tol}, 1.0, 0.0", "!END"]
    (d / "model.msh").write_text("\n".join(m) + "\n", newline="\n")
    (d / "model.cnt").write_text("\n".join(c) + "\n", newline="\n")
    (d / "hecmw_ctrl.dat").write_text(CTRL, newline="\n")
    print(name, len(nodes), "節点", len(elems), "要素")


def to_load(f):
    return [(i // 2, i % 2, v) for i, v in enumerate(f) if v != 0]


# 001：1要素の引張り
xy = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], float)
write_case("20261222_001_one_element_tension", "one Q4 element, uniaxial tension",
           xy, [[0, 1, 2, 3]], 241,
           [(0, 0, 0.0), (0, 1, 0.0), (1, 1, 0.0), (3, 0, 0.0)],
           [(1, 0, 1025.0), (2, 0, 1025.0)], 1.0)

# 002, 003：片持ちはり（4節点要素）
L, H, P = 100.0, 10.0, 10.0
for no, (nx, ny) in [("002", (40, 4)), ("003", (160, 16))]:
    nodes, elems = fe.rect_mesh(L, H, nx, ny)
    left = np.where(nodes[:, 0] == 0)[0]
    write_case(f"20261222_{no}_cantilever_q4_{nx}x{ny}", f"cantilever Q4 {nx}x{ny}",
               nodes, elems, 241, [(i, k, 0.0) for i in left for k in range(2)],
               to_load(fe.edge_load(nodes, L, H, ny, -P)), 1.0)

# 004：片持ちはり（8節点の2次要素、10×1）
nx, ny = 10, 1
ids, nodes = {}, []
for j in range(2 * ny + 1):
    for i in range(2 * nx + 1):
        if i % 2 and j % 2:
            continue                                # 8節点要素は真ん中の節点を持たない
        ids[i, j] = len(nodes)
        nodes.append([L * i / (2 * nx), H * j / (2 * ny)])
elems = []
for j in range(ny):
    for i in range(nx):
        a, b = 2 * i, 2 * j
        elems.append([ids[a, b], ids[a+2, b], ids[a+2, b+2], ids[a, b+2],
                      ids[a+1, b], ids[a+2, b+1], ids[a+1, b+2], ids[a, b+1]])
left = [n for (i, j), n in ids.items() if i == 0]
load = [(ids[2*nx, 0], 1, -P/6), (ids[2*nx, 1], 1, -P*4/6), (ids[2*nx, 2], 1, -P/6)]
write_case("20261222_004_cantilever_q8_10x1", "cantilever Q8 10x1", np.array(nodes), elems, 242,
           [(i, k, 0.0) for i in left for k in range(2)], load, 1.0)

# 005：片持ちはり（立体、8節点六面体、幅10 mm、荷重も10倍）
nx, ny, nz, W = 40, 4, 4, 10.0
nid = lambda i, j, k: k * (ny + 1) * (nx + 1) + j * (nx + 1) + i
nodes = np.array([[L*i/nx, H*j/ny, W*k/nz] for k in range(nz+1) for j in range(ny+1) for i in range(nx+1)])
elems = [[nid(i,j,k), nid(i+1,j,k), nid(i+1,j+1,k), nid(i,j+1,k),
          nid(i,j,k+1), nid(i+1,j,k+1), nid(i+1,j+1,k+1), nid(i,j+1,k+1)]
         for k in range(nz) for j in range(ny) for i in range(nx)]
half = lambda a, n: 0.5 if a in (0, n) else 1.0
load = [(nid(nx, j, k), 1, -P * W / (ny * nz) * half(j, ny) * half(k, nz))
        for k in range(nz+1) for j in range(ny+1)]
bc = [(nid(0, j, k), c, 0.0) for k in range(nz+1) for j in range(ny+1) for c in range(3)]
write_case("20261222_005_cantilever_3d_hex8", "cantilever 3D hex8", nodes, elems, 361, bc, load, "", dim=3)
