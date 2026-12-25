"""丸棒の 1 次元モデルで、温度 40 点と加熱の温度勾配 g を一緒に推定する EnKF。  python en_rod.py <oi/results フォルダ>"""
import sys
from kf_rod import *
from en_calc import enkf
LQ = np.linalg.cholesky(gauss(1., .05) + 1e-9 * np.eye(N))


def start(n, rng, g0=80., sg=40.): return np.hstack([20 + .1 * rng.normal(size=(n, N)) @ LQ.T, g0 + sg * rng.normal(size=(n, 1))])


def run_en(truth, n=20, seed=0, q=.02, y=None, step=None, infl=1., fc=None):
    """step(k, X) は全メンバーを 5 秒進める関数。省略すると行列 M を使う。戻り値：平均、標準偏差（41 列目が g）、メンバー"""
    rng = np.random.default_rng(seed); X = start(n, rng); y = truth[:, SEN] + noise() if y is None else y; hist = []
    for k in range(180):
        X = X.copy(); X[:, :N] = step(k, X) if step else X[:, :N] @ M.T + BR + np.outer([heat(k, g) for g in X[:, N]], BL_)
        X[:, :N] += q * rng.normal(size=(n, N)) @ LQ.T; X = X.mean(0) + infl * (X - X.mean(0))
        if fc is not None: fc.append(X)
        X, K = enkf(X, X[:, SEN], y[k], R, rng); hist.append(X)
    H_ = np.array(hist); return H_.mean(1), H_.std(1, ddof=1), H_


def kf_aug(truth, q=.02, y=None):
    """同じ問題を、行列で厳密に解くカルマンフィルタ（比べる相手）"""
    x = np.r_[np.full(N, 20.), 80.]; P = np.zeros((N + 1, N + 1)); P[:N, :N] = gauss(.1, .05); P[N, N] = 1600; Hh = np.eye(N + 1)[SEN]; y = truth[:, SEN] + noise() if y is None else y; o, s = [], []
    for k in range(180):
        A = np.eye(N + 1); A[:N, :N] = M; A[:N, N] = BL_ * heat(k, 1.); x = A @ x; x[:N] += BR; P = A @ P @ A.T; P[:N, :N] += gauss(q, .05); K = P @ Hh.T @ np.linalg.inv(Hh @ P @ Hh.T + R); x = x + K @ (y[k] - x[SEN]); P = P - K @ Hh @ P; o.append(x); s.append(np.sqrt(np.diag(P)))
    return np.array(o), np.array(s)


if __name__ == "__main__":
    t = np.loadtxt(sys.argv[1] + "/truth/axial_temperature_history.csv", delimiter=",", skiprows=1)[:, 1:]; rm = lambda e: np.sqrt((e**2).mean())
    a, s = kf_aug(t); print("KF（g も推定） RMSE", rm(a[119:, :N] - t[119:]), "g", a[[0, 5, 11, 23, 89, 179], N], "±", s[[0, 5, 11, 23, 89, 179], N], "左端の差", a[-1, 0] - t[-1, 0])
    for infl in (1., 1.02, 1.05):
        for n in (5, 10, 20, 40, 100):
            v = [run_en(t, n, sd, infl=infl) for sd in range(20)]; print("膨張", infl, "メンバー", n, "RMSE 中央値", np.median([rm(m[119:, :N] - t[119:]) for m, _, _ in v]).round(3), "最大", max(rm(m[119:, :N] - t[119:]) for m, _, _ in v).round(3), "g", np.mean([m[-1, N] for m, _, _ in v]).round(1), "ばらつき", np.std([m[-1, N] for m, _, _ in v]).round(2), "予想", np.mean([s[-1, N] for _, s, _ in v]).round(2))
    m, s, _ = run_en(t, 20); print("20 本", m[[0, 5, 11, 23, 89, 179], N], s[[0, 5, 11, 23, 89, 179], N])
    ys = [t[:, SEN] + np.random.default_rng(1000 + i).normal(size=(180, 2)) * SD for i in range(200)]          # 温度計の誤差も 200 通りに変える
    for infl in (1., 1.02):
        v = [run_en(t, 20, i, y=y, infl=infl)[:2] for i, y in enumerate(ys)]; print("200 通り 膨張", infl, "g の外れ", rm(np.array([m[-1, N] for m, _ in v]) - 120).round(2), "予想", np.mean([s[-1, N] for _, s in v]).round(2))
    print("200 通り KF g の外れ", rm(np.array([kf_aug(t, y=y)[0][-1, N] for y in ys]) - 120).round(2))
