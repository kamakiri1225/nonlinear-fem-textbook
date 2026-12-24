"""第3章 3.9：固有モードと Ritz ベクトルで、コンプライアンス（変位/力）を比べる"""
import json
import numpy as np
from figstyle import *
from ch03_models import Beam, dy
from ch03_01_linear import AL, BE, PI2

FIG, RES = ROOT / "fig" / "ch03", ROOT / "results" / "ch03"
b = Beam(); f = b.load(30., 1.)[b.free]; i = b.at(30, 5)                 # x=30 mm を 1 N で揺らし、同じ場所を見る
fq = np.unique(np.r_[0, np.geomspace(20, 20000, 500), np.linspace(760, 890, 80), np.linspace(4600, 5900, 120), np.linspace(1000, 4600, 200)])
w = PI2 * fq
z = lambda wn: AL / 2 / wn + BE * wn / 2
full = -dy.frf_direct(b.K, b.M, f, w, C=AL * b.M + BE * b.K)[:, i]
wn, ph = dy.modes(b.K, b.M, 12)
bend = [k for k in range(12) if abs(ph[:, k] @ f) > 1e-6 * abs(ph[:, 0] @ f)]   # 軸方向のモードは、この力では動かない
us = -dy.spl.spsolve(b.K, f)[i]
out, res = dict(fq=fq, full=full), dict(static=float(us), rows=[])


def anti(h):
    m = (fq > 1000) & (fq < 4600); a = abs(h[m]); k = a.argmin()
    return float(fq[m][k]) if 0 < k < len(a) - 1 else None


for n in (2, 3):
    k = bend[:n]; m = -dy.frf_modal(wn[k], ph[:, k], f, w, zeta=z(wn[k]))[:, i]
    wr, pr = dy.ritz(b.K, b.M, f, n); r = -dy.frf_modal(wr, pr, f, w, zeta=z(wr))[:, i]
    out[f"modal{n}"], out[f"ritz{n}"], out[f"corr{n}"] = m, r, m + (us - m[0].real)
    for name, h, fr in (("固有モード", m, wn[k]), ("Ritz", r, wr), ("固有モード+静的補正", out[f"corr{n}"], wn[k])):
        e = abs(h / full - 1)
        res["rows"].append(dict(n=n, name=name, zero=float(abs(h[0]) / abs(full[0])), anti=anti(h), f=(fr / PI2).tolist(),
                                err_400=float(e[fq <= 400].max()), at2nd=float(abs(h[np.argmin(abs(fq - 4938))]) / abs(full[np.argmin(abs(fq - 4938))]))))
        print(res["rows"][-1])
res["anti_full"] = anti(full); print("反共振（全自由度）", res["anti_full"], "静", us)
np.savez(RES / "compliance.npz", **out); (RES / "compliance.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf8")

compliance3(fq, [(abs(full), "#aaaaaa", 7, "-", "全部の自由度"), (abs(out["modal2"]), BL, 2.5, "-", "固有モード 2 本"), (abs(out["ritz2"]), OR, 2.5, "--", "Ritz 2 本")],
            FIG / "09_コンプライアンスの比較.png")
