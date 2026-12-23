"""4章：FrontISTR の入力を作る（031〜034）"""
import numpy as np
from ch04_models import *
from ch03_03_make_frontistr import patch
from fistr_io import write_case


def case(name, N, E, bc, f, mat, form, steps, unload=False, infinitesimal=True):
    """steps：荷重の分割数。unload なら、同じ分割数で力を抜く"""
    ld = [(i, k, f[i, k]) for i in range(len(N)) for k in range(3) if abs(f[i, k]) > 1e-12]
    write_case(name, name[9:], N, E, 361, "SOLID", "", mat, bc, ld, out=["DISP, ON", "NSTRESS, ON", "NMISES, ON", "ISTRESS, ON", "PL_ISTRAIN, ON"],
               solver="DIRECT", solution="NLSTATIC")
    st = f"!STEP, SUBSTEPS={steps}, CONVERG=1.0e-9, MAXITER=50\nBOUNDARY, 1\nLOAD, 1\n"
    un = ""
    if unload:                                       # 最初の 1/600 だけ先に抜いて、接線を弾性に戻してから、残りを抜く
        for g, c in ((2, 1 / 600), (3, 1 - 1 / 600)):
            un += f"!CLOAD, GRPID={g}\n" + "".join(f"{i+1}, {k+1}, {-c*v:.15g}\n" for i, k, v in ld)
        st += "!STEP, SUBSTEPS=1, CONVERG=1.0e-9, MAXITER=50\nBOUNDARY, 1\nLOAD, 1\nLOAD, 2\n"
        st += f"!STEP, SUBSTEPS={steps}, CONVERG=1.0e-9, MAXITER=50\nBOUNDARY, 1\nLOAD, 1\nLOAD, 2\nLOAD, 3\n"
    flag = ", INFINITESIMAL" if infinitesimal else ""
    patch(name, [("!CLOAD\n", "!CLOAD, GRPID=1\n"), ("!BOUNDARY\n", "!BOUNDARY, GRPID=1\n"),
                 ("!OUTPUT_RES", un + f"!SECTION, SECNUM=1, FORM361={form}\n" + st + f"!MATERIAL, NAME=MAT1\n!ELASTIC{flag}\n{mat['E']}, {mat['nu']}\n"
                  f"!PLASTIC, YIELD=MISES, HARDEN=BILINEAR{flag}\n{mat['sy']}, {mat['H']}\n!OUTPUT_RES")])


if __name__ == "__main__":
    N, E, bc, f = cylinder()
    case("20261222_031_ep_cylinder_bbar", N, E, bc, 185 * f, CYL, "BBAR", 37)
    case("20261222_032_ep_cylinder_full", N, E, bc, 185 * f, CYL, "FI", 37)
    N, E, bc, f = plate()
    case("20261222_033_ep_plate_unload", N, E, bc, 150 * f, PLT, "BBAR", 15, unload=True)
    case("20261222_034_ep_plate_large_strain", N, E, bc, 150 * f, PLT, "BBAR", 15, unload=True, infinitesimal=False)
