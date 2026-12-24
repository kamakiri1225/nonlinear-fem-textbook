"""2章：FrontISTR の入力を作る（006〜011）"""
import numpy as np
from ch06_models import *
from ch06_01_plane import hole, cyl_strain, cyl_axi
from fistr_io import write_case


def bc2(a):
    return [(i // 2, i % 2, v) for i, v in a["bc"].items()]


def cl2(a):
    return [(i // 2, i % 2, v) for i, v in enumerate(a["f"]) if v]


mat = dict(E=E, nu=nu)
a = hole(16)
write_case("20261222_006_hole_plate", "plate with a hole, plane stress", a["nodes"], a["elems"], 241,
           "SOLID, SECOPT=0", "1.0", mat, bc2(a), cl2(a))
a = cyl_strain(16, 16)
write_case("20261222_007_cylinder_plane_strain", "thick cylinder, plane strain", a["nodes"], a["elems"], 241,
           "SOLID, SECOPT=1", "1.0", mat, bc2(a), cl2(a))
a = cyl_axi(16)
write_case("20261222_008_cylinder_axisymmetric", "thick cylinder, axisymmetric", a["nodes"], a["elems"], 241,
           "SOLID, SECOPT=2", "1.0", mat, bc2(a), cl2(a))

SHELL_OUT = ["DISP, ON", "ROT, ON", "REACTION, ON", "NSTRESS, ON", "NMISES, ON", "SHELL_LAYER, ON"]
nodes, el = square_plate(16)
write_case("20261222_009_plate_shell", "clamped square plate, shell MITC4", nodes, el, 741,
           "SHELL", "1.0, 2", mat, [(i // 6, i % 6, v) for i, v in clamped_bc(nodes).items()], [],
           dload=["EALL, P0, -0.01"], out=SHELL_OUT, solver="DIRECT")

# 010：同じ板を立体要素で（40×40×2）
n, nz, L = 40, 2, 100.0
k = lambda i, j, m: m * (n+1)**2 + j * (n+1) + i
N3 = np.array([[L*i/n, L*j/n, m/nz - .5] for m in range(nz+1) for j in range(n+1) for i in range(n+1)])
E3 = [[k(i,j,m), k(i+1,j,m), k(i+1,j+1,m), k(i,j+1,m), k(i,j,m+1), k(i+1,j,m+1), k(i+1,j+1,m+1), k(i,j+1,m+1)]
      for m in range(nz) for j in range(n) for i in range(n)]
side = np.where(np.isclose(N3[:, :2], 0).any(1) | np.isclose(N3[:, :2], L).any(1))[0]
h = lambda i: 0.5 if i in (0, n) else 1.0
load = [(k(i, j, nz), 2, -0.01 * (L/n)**2 * h(i) * h(j)) for j in range(n+1) for i in range(n+1)]
write_case("20261222_010_plate_solid", "clamped square plate, hex8", N3, E3, 361, "SOLID", "", mat,
           [(i, c, 0.0) for i in side for c in range(3)], load, solver="DIRECT")

c = ROOF
nodes, el, bc, _ = roof(16)
write_case("20261222_011_roof_shell", "Scordelis-Lo roof, shell MITC4", nodes, el, 741, "SHELL",
           f"{c['t']}, 2", dict(E=c["E"], nu=c["nu"]), [(i // 6, i % 6, v) for i, v in bc.items()], [],
           dload=[f"EALL, BZ, {-c['q'] / c['t']}"], out=SHELL_OUT, solver="DIRECT")
