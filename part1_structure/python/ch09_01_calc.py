"""9 章：赤い所を読む。  python3 ch09_01_calc.py"""
import numpy as np
from bracket import bracket
from static3d import static
from fistr_solid import ROOT, write_vtu
F = 50.; X, C, G = bracket(3.); fix = lambda k: {(i, d): 0. for i in G[k] for d in range(3)}; load = {(i, 0): -F / len(G["rim"]) for i in G["rim"]}
def prin(s): T = s[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3); return np.linalg.eigvalsh(T)[:, ::-1]
for name, E, nu, how in (("091_steel_washer", 205000., .3, "washer"), ("092_steel_hole", 205000., .3, "hole"), ("093_pla_washer", 2500., .35, "washer")):
    u, r, s, m = static(name, X, C, E, nu, fix(how), load); p = prin(s); w = np.where(abs(p[:, 0]) > abs(p[:, 2]), p[:, 0], p[:, 2]); b = G["bend"]; i = b[m[b].argmax()]; print(name, f"軸の動き {u[G['rim'], 0].mean():.3f} mm"); print("   曲げの内側", X[i].round(1), "主応力", p[i].round(1), "ミーゼス", m[i].round(1))
    on = np.isclose(X[:, 2], 3) & (X[:, 0] > 15) & (X[:, 0] < 45); j = np.where(on)[0][m[on].argmax()]; print("   ボルト穴のまわり", X[j].round(1), "主応力", p[j].round(1), "ミーゼス", m[j].round(1)); out = np.isclose(X[:, 0], 0) & (X[:, 2] > 5); k = np.where(out)[0][m[out].argmax()]; print("   立てた板の外側", X[k].round(1), "主応力", p[k].round(1), "ミーゼス", m[k].round(1))
    up = np.where(np.hypot(X[:, 1], X[:, 2] - 30) < 6.01)[0]; up = up[X[up, 0] < 3.01]; k = up[m[up].argmax()]; print("   軸の穴のふち", X[k].round(1), "主応力", p[k].round(1), "ミーゼス", m[k].round(1)); write_vtu(ROOT / f"results/ch09/{name}.vtu", X, C, dict(u=u, mises=m, worst=w))
