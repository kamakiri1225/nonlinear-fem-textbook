"""OpenFOAM の丸棒（長さ 300 mm、40 分割）と同じ式の 1 次元モデルと、カルマンフィルタ。
左端は温度勾配を指定、右端は 20 ℃、後退オイラー法。 python kf_rod.py <oi/results フォルダ>"""
import sys
from pathlib import Path
import numpy as np
N, DX, DT, KA = 40, .0075, 5., 6.6e-5; X = (np.arange(N) + .5) * DX; SEN = [4, 16]; SD = .05
heat = lambda k, g: g if k % 120 < 90 else 0.
L = np.zeros((N, N)); r = KA * DT / DX**2
for i in range(N):
    if i: L[i, i - 1] -= r; L[i, i] += r
    if i < N - 1: L[i, i + 1] -= r; L[i, i] += r
L[-1, -1] += 2 * r; M = np.linalg.inv(np.eye(N) + L)          # 次の温度 = M T + 右端の分 + g × 左端の加熱の分
BR = M @ (np.eye(N)[-1] * 2 * r * 20); BL_ = M @ (np.eye(N)[0] * KA * DT / DX)
H = np.eye(N)[SEN]; R = np.eye(2) * SD**2
gauss = lambda s, l: s**2 * np.exp(-(X[:, None] - X)**2 / 2 / l**2)


def noise(): return np.random.RandomState(42).randn(180, 2) * SD          # 入門の最適内挿法と同じ乱数


def run(mode, truth, g=80., sg=40., q=.02, P0=.1, y=None):
    """mode: model / oi / kf。sg は加熱の温度勾配の間違いの見積もり [℃/m]、q はほかのモデル誤差の標準偏差 [℃]"""
    T = np.full(N, 20.); P = gauss(P0, .05); out, sd, Ks = [], [], []; y = truth[:, SEN] + noise() if y is None else y; B = gauss(3., .05); Koi = B @ H.T @ np.linalg.inv(H @ B @ H.T + R)
    for k in range(180):
        T = M @ T + BR + BL_ * heat(k, g); s = sg if heat(k, 1.) else 0.; P = M @ P @ M.T + np.outer(BL_, BL_) * s**2 + gauss(q, .05)
        if mode != "model":
            K = Koi if mode == "oi" else P @ H.T @ np.linalg.inv(H @ P @ H.T + R); T = T + K @ (y[k] - T[SEN])
            if mode == "kf": P = (np.eye(N) - K @ H) @ P; P = (P + P.T) / 2
            Ks.append(K)
        out.append(T); sd.append(np.sqrt(np.diag(P)))
    return np.array(out), np.array(sd), Ks


if __name__ == "__main__":
    src = Path(sys.argv[1]); D = {k: np.loadtxt(src / k / "axial_temperature_history.csv", delimiter=",", skiprows=1)[:, 1:] for k in ("truth", "model_only", "with_da")}
    a = run("model", D["truth"])[0]; b = run("model", D["truth"], g=120.)[0]; print("OpenFOAM との最大差", abs(a - D["model_only"]).max(), abs(b - D["truth"]).max())
    t = D["truth"]; rm = lambda e: np.sqrt((e**2).mean())

    def show(n, x, sd=None): print(f"{n:22s} 0-450 {rm(x[:90]-t[:90]):.3f} 600-900 {rm(x[119:]-t[119:]):.3f} 900 s の差 左端 {x[-1,0]-t[-1,0]:+.2f} 79mm {x[-1,10]-t[-1,10]:+.2f} 214 {x[-1,28]-t[-1,28]:+.2f} 274 {x[-1,36]-t[-1,36]:+.2f}", "" if sd is None else f"標準偏差 左端 {sd[-1,0]:.2f} 214 {sd[-1,28]:.2f}")
    show("計算だけ", D["model_only"]); show("保存した OI", D["with_da"]); show("OI 1次元", run("oi", t)[0])
    for sg in (0, 20, 40, 80, 160):
        for q in (.005, .02, .1): x, sd, _ = run("kf", t, sg=sg, q=q); show(f"KF sg={sg} q={q}", x, sd)
