"""4日目：形状最適化（輪郭の線を、5 つの点の高さで動かす）"""
from scipy.interpolate import PchipInterpolator
from arm import *
from day3_param_opt import optimize, LIMIT


def outline(h):
    """等間隔に置いた点の高さ h を、なめらかにつないだ輪郭"""
    return PchipInterpolator(np.linspace(0, L, len(h)), h)


if __name__ == "__main__":
    for start in ([90] * 5, [110, 95, 80, 65, 50]):
        h, r, n, _ = optimize(outline, start)
        print(f"出発点 {start}\n  高さ " + " ".join(f"{v:.1f}" for v in h) + f"  質量 {r['mass']:.3f} kg  たわみ {r['defl']:.4f} mm  {r['freq']:.1f} Hz  解析 {n} 回")
    np.save("results/shape5.npy", h)
    c = (8 * F * L ** 3 / (E * T * LIMIT)) ** (1 / 3)
    print("手計算 高さ " + " ".join(f"{c * np.sqrt(1 - s):.1f}" for s in np.linspace(0, 1, 5)))
    h9, r9, n9, _ = optimize(outline, [90] * 9)
    print("点を 9 個に増やす\n  高さ " + " ".join(f"{v:.1f}" for v in h9) + f"  質量 {r9['mass']:.3f} kg  解析 {n9} 回")
