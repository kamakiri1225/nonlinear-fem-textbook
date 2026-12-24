"""第3章 3.9：FrontISTR で計算したコンプライアンスの図（ch03_09 の結果を読む）"""
import numpy as np
from figstyle import *

d = np.load(ROOT / "results" / "ch03" / "compliance_fistr.npz"); fq = d["fq"]
compliance3(fq, [(d["many"], "#aaaaaa", 7, "-", "固有モード 60 本"), (d["modal"], BL, 2.5, "-", "固有モード 2 本"), (d["ritz"], OR, 2.5, "--", "Ritz 2 本")],
            ROOT / "fig" / "ch03" / "10_コンプライアンス_FrontISTR.png")
