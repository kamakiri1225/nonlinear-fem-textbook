"""7章：FrontISTR の入力を作る（049〜）"""
from ch07_models import *
D = "20261222_"
N, E = CUBE; x1, y1 = (np.where(N[:, k] == 1)[0] for k in (0, 1))
hcase(D + "049_rubber_uniaxial_neo", N, E, sym(N), [(i, 0, 2.0) for i in x1], 40, NEO)
hcase(D + "050_rubber_uniaxial_mooney", N, E, sym(N), [(i, 0, 2.0) for i in x1], 40, MR)
hcase(D + "051_rubber_biaxial_mooney", N, E, sym(N), [(i, 0, 2.0) for i in x1] + [(i, 1, 2.0) for i in y1], 40, MR)
N, E, bc, end = plate(); hcase(D + "052_rubber_plate_hole", N, E, bc, [(i, 0, 50.0) for i in end], 100, MR)
N, E, bc, top = pad()
for no, form in (("053_rubber_pad_fbar", "FBAR"), ("054_rubber_pad_full", "FI")): hcase(D + no, N, E, bc, [(i, 2, -1.0) for i in top], 10, NEO, form)
