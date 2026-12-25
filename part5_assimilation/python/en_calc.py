"""アンサンブルカルマンフィルタの章に出てくる数字を計算する。  python en_calc.py"""
import numpy as np
from kf_calc import M, IN, update, forecast
np.set_printoptions(precision=3, suppress=True, linewidth=170)
MEM = np.array([[34, 38], [37, 42], [35, 40], [38, 44.]]); EPS = np.array([1.7, -1.7, -1.7, 1.7])      # 4 本のメンバーの位置 2、3 と、温度計の読みに足す乱数


def hand(y=45., r=4., eps=EPS):
    """4 本の手計算。戻り値は、平均、偏差、共分散、K、直した後のメンバー"""
    m = MEM.mean(0); d = MEM - m; C = d.T @ d / 3; K = C[:, 1] / (C[1, 1] + r); return m, d, C, K, MEM + np.outer(y + eps - MEM[:, 1], K)


def enkf(X, Y, y, R, rng, perturb=True):
    """X：メンバー × 状態、Y：メンバー × 温度計の予測。共分散行列 P は作らない"""
    N = len(X); dX, dY = X - X.mean(0), Y - Y.mean(0); K = np.linalg.solve(dY.T @ dY / (N - 1) + R, dY.T @ dX / (N - 1)).T
    e = rng.multivariate_normal(np.zeros(len(R)), R, N) if perturb else 0.
    return X + (y + e - Y) @ K.T, K


def twin(N, trials=400, steps=30, q=.3, perturb=True, seed=1):
    """6 点の棒。本当の棒を変えて trials 回試し、最後の 10 回の修正後について、位置 1〜4 の誤差とメンバーの散らばりを返す"""
    rng = np.random.default_rng(seed); x0 = np.array([20, 30, 40, 50, 35, 20.]); D = np.diag(IN); E, S = [], []
    for _ in range(trials):
        t = x0 + rng.normal(0, 4, 6) * D; X = x0 + rng.normal(0, 4, (N, 6)) * D
        for n in range(steps):
            t = M @ t + rng.normal(0, q**.5, 6) * D; X = X @ M.T + rng.normal(0, q**.5, (N, 6)) * D; X, _k = enkf(X, X[:, 3:4], t[3] + rng.normal(0, 2), np.array([[4.]]), rng, perturb)
            if n >= steps - 10: E.append((X.mean(0) - t)[1:5]); S.append(X.var(0, ddof=1)[1:5])
    return np.sqrt((np.array(E)**2).mean()), np.sqrt(np.mean(S))


def kf_sd(steps=30, q=.3):
    P = 16 * IN; v = []
    for n in range(steps):
        P = forecast(np.zeros(6), P, q * IN)[1]; P = update(np.zeros(6), P, 0.)[1]
        if n >= steps - 10: v.append(np.diag(P)[1:5])
    return np.sqrt(np.mean(v))


if __name__ == "__main__":
    for e in (EPS, np.zeros(4)):
        m, d, C, K, A = hand(eps=e); print("平均", m, "\n偏差\n", d, "\nC\n", C, "K", K, "\n直した後\n", A, "平均", A.mean(0), "分散", A.var(0, ddof=1), "理論", C[1, 1] * (1 - K[1]), C[0, 0] - K[0] * C[0, 1])
    print("乱数の分散", EPS.var(ddof=1)); rng = np.random.default_rng(0)
    for N in (5, 20, 100, 1000): c = [np.cov(rng.normal(0, 4, (N, 2)).T)[0, 1] / 16 for _ in range(4000)]; print("関係のない 2 点の見かけの相関", N, np.std([np.corrcoef(rng.normal(size=(N, 2)).T)[0, 1] for _ in range(4000)]))
    print("KF", kf_sd())
    for N in (3, 5, 10, 20, 50, 100, 300): print(N, "誤差・散らばり", *twin(N), " 乱数なし", *twin(N, perturb=False))
