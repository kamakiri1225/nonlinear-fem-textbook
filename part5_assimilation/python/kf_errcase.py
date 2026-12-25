"""正解との温度の差の大きさ |T − 正解| を、OpenFOAM の形で書き出す（ParaView で色を付けるため）。 python kf_errcase.py <正解> <結果> <出力>"""
import shutil, sys
from pathlib import Path
import numpy as np
from of_interface import OFInterface, _parse_internal_field as rd
a, b, o = map(Path, sys.argv[1:]); o.mkdir(parents=True); shutil.copytree(a / "constant", o / "constant"); shutil.copytree(a / "system", o / "system"); (o / "case.foam").touch(); w = OFInterface(o, 480, 5., 0.)
for t in [5] + list(range(30, 901, 30)): w.write_field(t, abs(rd((a / f"{t}/T").read_text(), 480) - rd((b / f"{t}/T").read_text(), 480)), gradient=0.)
