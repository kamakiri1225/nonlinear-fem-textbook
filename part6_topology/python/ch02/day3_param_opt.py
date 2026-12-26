"""3日目：パラメータ最適化（根元と先端の高さを、計算に決めてもらう）"""
from scipy.optimize import minimize, brentq
from arm import *

LIMIT = 0.100          # 制約：たわみ [mm] 以下
LOW, HIGH = 20, 140    # 設計変数の下限と上限 [mm]
SCALE = 100.0          # 変数を 1 くらいの大きさにそろえるための割り算


def optimize(make_shape, start, show=False):
    """make_shape：寸法の並びから高さの関数を作る。start：出発点 [mm]"""
    count = [0]; log = []
    def run(z): count[0] += 1; return analyze(make_shape(z * SCALE))
    def note(z):
        r = analyze(make_shape(z * SCALE)); log.append((z * SCALE, r["mass"], r["defl"]))
    x0 = np.array(start, float) / SCALE; note(x0)
    res = minimize(lambda z: run(z)["mass"],                                # 目的関数：質量
                   x0, method="SLSQP",
                   bounds=[(LOW / SCALE, HIGH / SCALE)] * len(start),       # 上下限
                   constraints={"type": "ineq", "fun": lambda z: 1 - run(z)["defl"] / LIMIT},   # 0 以上なら合格
                   options={"eps": 1e-4, "ftol": 1e-7, "maxiter": 60}, callback=note)
    assert res.success, res.message
    if show:
        for i, (h, m, d) in enumerate(log): print(f"  {i:2d}  " + " ".join(f"{v:6.1f}" for v in h) + f"   {m:6.3f} kg  {d:.4f} mm")
    return res.x * SCALE, analyze(make_shape(res.x * SCALE)), count[0], log


if __name__ == "__main__":
    print("回数  根元   先端    質量      たわみ")
    optimize(lambda h: taper(*h), [100, 60], show=True)
    print("出発点を変えて、同じ答えになるか")
    for s in ([100, 60], [140, 100], [60, 20]):
        h, r, n, _ = optimize(lambda h: taper(*h), s)
        print(f"  出発点 {s} → 根元 {h[0]:.1f}  先端 {h[1]:.1f}  質量 {r['mass']:.3f} kg  たわみ {r['defl']:.4f} mm  解析 {n} 回")
    print("別の方法での確認：根元を 1 mm ずつ変え、たわみが上限ちょうどになる先端の高さを探す")
    found = []
    for a in range(100, HIGH + 1):
        over = lambda q: analyze(taper(a, q))["defl"] - LIMIT        # 0 以下なら合格
        if over(HIGH) > 0: continue                                  # 先端を上限まで高くしても不合格
        b = LOW if over(LOW) <= 0 else brentq(over, LOW, HIGH, xtol=1e-3)
        found.append((analyze(taper(a, b))["mass"], a, b))
    best = min(found)
    print(f"  いちばん軽いのは 根元 {best[1]}  先端 {best[2]:.1f}  質量 {best[0]:.3f} kg")
    h0 = brentq(lambda q: analyze(straight(q))["defl"] - LIMIT, 40, 200); r0 = analyze(straight(h0))
    print(f"高さ一定のアームを上限ちょうどに合わせると 高さ {h0:.1f} mm  質量 {r0['mass']:.3f} kg  {r0['freq']:.1f} Hz")
