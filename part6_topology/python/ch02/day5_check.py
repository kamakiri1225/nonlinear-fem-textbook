"""5日目：答えを疑い、作れる寸法に直して比べる"""
from arm import *
from day3_param_opt import optimize, LIMIT
from day4_shape_opt import outline

if __name__ == "__main__":
    hp = optimize(lambda h: taper(*h), [100, 60])[0]; hs = np.load("results/shape5.npy")
    print("網目を細かくする（形状最適化の答え）\n  要素      たわみ[mm]  いちばん大きい応力[N/mm^2]")
    for nx, ny in ((20, 4), (40, 6), (80, 12), (160, 24)):
        r = analyze(outline(hs), nx, ny, True); print(f"  {nx:3d} x {ny:2d}  {r['defl']:9.4f}  {r['mises'].max():10.1f}")
    print("寸法を 5 mm 刻みにして、高さが全体に 1 mm 低くできた場合も見る")
    print("  形                         質量[kg]  たわみ[mm]  1 mm 低いとき[mm]  固有振動数[Hz]")
    near = lambda h: 5 * np.round(np.array(h) / 5)
    up = lambda h: 5 * np.ceil(np.array(h) / 5 - 1e-3)                     # 1e-3 は、20.000001 を 25 にしないため
    cases = [("高さ一定 90", straight, 90.0), ("テーパ 最適値のまま", lambda h: taper(*h), hp),
             ("テーパ 近い5mmに丸める", lambda h: taper(*h), near(hp)), ("輪郭 最適値のまま", outline, hs),
             ("輪郭 近い5mmに丸める", outline, near(hs)), ("輪郭 5mm単位で切り上げ", outline, up(hs)),
             ("輪郭 さらに先端を25に", outline, np.array([*up(hs)[:-1], 25.0]))]
    for name, mk, h in cases:
        r = analyze(mk(h)); low = analyze(mk(h - 1))["defl"]
        print(f"  {name:<14s} {np.array2string(np.atleast_1d(h), precision=1, floatmode='fixed'):<32s} {r['mass']:.3f}   {r['defl']:.4f}{'  ' if r['defl'] <= LIMIT + 1e-6 else '超'}   {low:.4f}{'  ' if low <= LIMIT else '超'}   {r['freq']:.1f}")
