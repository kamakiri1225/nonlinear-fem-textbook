"""カルマンフィルタの章に出てくる数字を計算する。  python kf_calc.py"""
import numpy as np
np.set_printoptions(precision=3, suppress=True, linewidth=170)


def one(T=60., p=16., ys=(50., 46., 45.), a=.9, q=1., r=4.):
    """部品 1 個。空気は 20 ℃ で、空気との差が 1 刻みで a 倍になる。戻り値の列は、予測、予測の分散、K、解析、解析の分散"""
    out = []
    for y in ys:
        Tf, pf = 20 + a * (T - 20), a * a * p + q; k = pf / (pf + r); T = Tf + k * (y - Tf); p = (1 - k) * pf; out.append((Tf, pf, k, T, p))
    return np.array(out)


# 6 点の棒（データ同化入門の続き）
M = np.eye(6)
for i in range(1, 5): M[i, i - 1:i + 2] = .2, .6, .2
H, R, IN = np.eye(6)[3:4], np.array([[4.]]), np.diag([0, 1, 1, 1, 1, 0.])
XF = np.array([20, 26, 35, 40, 31, 20.]); PF = np.outer([0, 2, 8, 16, 6, 0], [0, 2, 8, 16, 6, 0]) / 16 + np.diag([0, 3.75, 5, 0, 6.75, 0])


def update(x, P, y):
    K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R); return x + K @ (np.atleast_1d(y) - H @ x), (np.eye(len(x)) - K @ H) @ P, K[:, 0]


def forecast(x, P, Q): return M @ x, M @ P @ M.T + Q


def twin(q=.3, steps=30, N=2000, seed=1, P0=16., qf=None):
    """同じ条件で本当の棒を N 本作り、直し方ごとに誤差の二乗平均の平方根を求める。qf はフィルタに教える q"""
    rng = np.random.default_rng(seed); x0 = np.array([20, 30, 40, 50, 35, 20.]); X = x0 + rng.normal(0, P0**.5, (N, 6)) * np.diag(IN); P = P0 * IN; S = {k: [np.sqrt(((x0 - X)**2).mean(0))] for k in ("none", "fixed", "kf")}
    xs = {k: np.tile(x0, (N, 1)) for k in S}; sd, Ks = [np.sqrt(np.diag(P))], []; Kfix = (P0 * IN)[:, 3] / (P0 + 4); qf = q if qf is None else qf
    for n in range(steps):
        X = X @ M.T + rng.normal(0, q**.5, (N, 6)) * np.diag(IN); y = X[:, 3] + rng.normal(0, 2, N); P = M @ P @ M.T + qf * IN; Kk = P[:, 3] / (P[3, 3] + 4)
        for k in S:
            x = xs[k] @ M.T
            if k != "none": x = x + np.outer(y - x[:, 3], Kk if k == "kf" else Kfix)
            xs[k] = x; S[k].append(np.sqrt(((x - X)**2).mean(0)))
        P = (np.eye(6) - np.outer(Kk, H[0])) @ P; sd.append(np.sqrt(np.diag(P))); Ks.append(Kk)
    return {k: np.array(v) for k, v in S.items()}, np.array(sd), np.array(Ks)


if __name__ == "__main__":
    print("部品 1 個\n", one()); z = one(ys=[50.] * 60); z0 = one(ys=[50.] * 60, q=0); print("K の行き先", z[-1, 2], "予測の分散", z[-1, 1], "解析の分散", z[-1, 4], " q=0 の K", z0[[0, 1, 4, 9, 19], 2])
    xa, Pa, K = update(XF, PF, 45); xf, Pf = forecast(xa, Pa, .5 * IN); print("入門の解析", xa, "K", K, "\nPa\n", Pa, "\n2 秒後の予測", xf, "\nM Pa Mt\n", M @ Pa @ M.T, "\nPf (q=0.5)\n", Pf, "\n標準偏差 解析", np.sqrt(np.diag(Pa)), "予測", np.sqrt(np.diag(Pf)))
    xb, Pb, K = update(xf, Pf, 43.); print("次の読み 43 ℃: K", K, "解析", xb, "標準偏差", np.sqrt(np.diag(Pb)))
    P = 16 * IN
    for k in range(1, 6): P = M @ P @ M.T; print("関係なしで始めて", k * 2, "秒: 位置 3 との共分散", P[:, 3], "K", P[:, 3] / (P[3, 3] + 4))
    for q in (.3, 1.):
        S, sd, Ks = twin(q); print("双子実験 q =", q)
        for j in (0, 1, 5, 10, 30): print(f"  {2*j:3d} 秒", *[f"{k} {v[j, 1:5]}" for k, v in S.items()], "フィルタの標準偏差", sd[j, 1:5])
        print("  K", Ks[[0, 1, 4, 9, 29]])
