"""局所化の章の計算（1 次元の棒、Python だけで動く）
  python lo_calc.py          手計算の確かめと、200 通りの棒での比較（数分）
  python lo_calc.py hand     手計算の確かめだけ"""
import sys
import numpy as np
from rod import Rod, gauss, pick, ROOT

# --- 重み（2 節） ---


def gc(r):
    """ガスパリ・コーンの関数。r = 0 で 1、r = 2 で 0"""
    r = np.abs(np.asarray(r, float))
    w = np.zeros_like(r)
    a, b = r <= 1, (r > 1) & (r < 2)
    q = r[a]; w[a] = -q**5/4 + q**4/2 + 5*q**3/8 - 5*q**2/3 + 1
    q = r[b]; w[b] = q**5/12 - q**4/2 + 5*q**3/8 + 5*q**2/3 - 5*q + 4 - 2/(3*q)
    return w


def weight(d, cut):
    """距離 d の重み。cut より遠い所は 0。cut = None なら局所化しない"""
    return np.ones_like(d) if cut is None else gc(2*d/cut)


# --- 1 節の 4 本の計算 ---
MEM = np.array([[34, 38, 28], [37, 42, 30], [35, 40, 29], [38, 44, 33.]])     # 列は 地点 A、温度計、地点 B
DIST = np.array([50, 0, 600.])                                                # 温度計からの距離 [mm]


def hand(cut=None, y=45., R=4.):
    d = MEM - MEM.mean(0)
    C = d.T @ d[:, 1] / 3                                    # 温度計の位置との共分散
    K = weight(DIST, cut) * C / (C[1] + R)
    return C, K, MEM.mean(0) + K*(y - MEM[:, 1].mean())


# --- 3 節の長さ 1 m の棒 ---
mo = Rod(L=1., n=101)                                        # 101 点、10 秒刻み
x, n, STEPS, SO = mo.x, mo.n, 60, .5                         # 600 秒まで、温度計の誤差 0.5 ℃
u0 = np.full(n, 50.)
B, Q = gauss(x, 15., .04), gauss(x, .1, .04)                 # 初めの誤差とモデル誤差の共分散
LB, LQ = (np.linalg.cholesky(v + 1e-8*np.eye(n)) for v in (B, Q))
S = pick(x, (.1, .26, .42, .58, .74, .9))                    # 温度計 6 本
DD = np.abs(x[:, None] - x[None])                            # 点どうしの距離 [m]


def truth(j):
    """j 番目の本当の棒と、温度計の読み"""
    r = np.random.default_rng(10000 + j)
    o = [u0 + LB @ r.normal(size=n)]
    for _ in range(STEPS):
        o.append(mo.step(o[-1]) + LQ @ r.normal(size=n))
    U = np.array(o)
    return U, U[:, S] + r.normal(0, SO, (STEPS + 1, len(S)))


def enkf(Y, N, cut=None, infl=1., seed=0, log=None):
    """アンサンブルカルマンフィルタ。30 秒ごとに直す。平均と、散らばりから予想した標準偏差を返す"""
    r = np.random.default_rng(seed)
    rho = weight(DD, cut)[:, S]
    E = u0[:, None] + LB @ r.normal(size=(n, N))             # 1 列が 1 本のメンバー
    m, sd = [E.mean(1)], [E.std(1, ddof=1)]
    for k in range(1, STEPS + 1):
        E = mo.step(E) + LQ @ r.normal(size=(n, N))          # 予測
        if log is not None: log.append((k, "予測", E.copy()))
        if k % 3 == 0:                                       # 修正
            mean = E.mean(1, keepdims=True)
            X = infl*(E - mean); E = mean + X                # 膨張
            PHt = rho * (X @ X[S].T/(N - 1))                 # 共分散に、距離の重みを掛ける
            K = PHt @ np.linalg.inv(PHt[S] + SO**2*np.eye(len(S)))
            E = E + K @ (Y[k][:, None] + r.normal(0, SO, (len(S), N)) - E[S])
            if log is not None: log.append((k, "修正", E.copy()))
        m.append(E.mean(1)); sd.append(E.std(1, ddof=1))
    return np.array(m), np.array(sd)


def kf(Y):
    """比べる相手。共分散を行列で計算するカルマンフィルタ"""
    u, P = u0.copy(), B.copy()
    m, sd = [u], [np.sqrt(np.diag(P))]
    for k in range(1, STEPS + 1):
        u, P = mo.step(u), mo.M @ P @ mo.M.T + Q
        if k % 3 == 0:
            K = np.linalg.solve(P[np.ix_(S, S)] + SO**2*np.eye(len(S)), P[S]).T
            u, P = u + K @ (Y[k] - u[S]), P - K @ P[S]
            P = (P + P.T)/2
        m.append(u); sd.append(np.sqrt(np.diag(P)))
    return np.array(m), np.array(sd)


def gain(N=None, cut=None, seed=1, at=.3):
    """温度計が 1 本（左端から 300 mm）のときの、1 回目のカルマンゲイン。N = None は共分散行列から計算"""
    s = pick(x, (at,))[0]
    if N is None:
        P = B
        for _ in range(3): P = mo.M @ P @ mo.M.T + Q
        c = P[:, s]
    else:
        r = np.random.default_rng(seed); E = u0[:, None] + LB @ r.normal(size=(n, N))
        for _ in range(3): E = mo.step(E) + LQ @ r.normal(size=(n, N))
        X = E - E.mean(1, keepdims=True); c = weight(DD, cut)[:, s]*(X @ X[s])/(N - 1)
    return c/(c[s] + SO**2)


if __name__ == "__main__":
    for cut in (None, 200):
        C, K, a = hand(cut); print("局所化", cut, " 共分散", C.round(3), " 重み", weight(DIST, cut).round(3), " 割合", K.round(4), " 直した平均", a.round(2))
    d = MEM - MEM.mean(0); print("相関係数 A, B", [(d[:, i] @ d[:, 1]/np.sqrt((d[:, i]**2).sum()*(d[:, 1]**2).sum())).round(3) for i in (0, 2)])
    print("重み r = 0, 0.5, 1, 1.5, 2 ", gc([0, .5, 1, 1.5, 2]).round(3))
    print("最小の固有値　なめらかな重み", np.linalg.eigvalsh(weight(DD, .2)).min().round(4), "　急に 0 にする重み", np.linalg.eigvalsh((DD <= .1).astype(float)).min().round(2))
    if sys.argv[1:] == ["hand"]: sys.exit()

    J = 200; T = [truth(j) for j in range(J)]; ix = [3, 12, 30, 60]; res = {}

    def score(name, f):
        e, s, each = [], [], []
        for j, (U, Y) in enumerate(T):
            m, sd = f(Y, j); e.append(((m - U)**2).mean(1)); s.append((sd**2).mean(1))
        e = np.array(e); res[name] = np.sqrt(e.mean(0)); res[name + "_sd"] = np.sqrt(np.mean(s, 0))
        b = np.random.default_rng(0).integers(0, J, (1000, J)); err = np.sqrt(e[b].mean(1)).std(0)      # 200 通りの選び方による誤差のぶれ
        print(f"{name:14}", "誤差", res[name][ix].round(2), "±", err[ix].round(2), " 予想", res[name + "_sd"][ix].round(2), flush=True)
    print("時刻 [秒]", [10*i for i in ix])
    free = np.array([u0]*(STEPS + 1)); 
    for k in range(STEPS): free[k + 1] = mo.step(free[k])
    score("free", lambda Y, j: (free, free*0)); score("kf", lambda Y, j: kf(Y))
    for N in (10, 20, 50, 100): score(f"n{N}", lambda Y, j: enkf(Y, N, seed=j)); score(f"n{N}_c200", lambda Y, j: enkf(Y, N, .2, seed=j))
    for N in (10, 50):
        for c in (.05, .1, .3, .4, .6, .8, 1.2): score(f"n{N}_c{round(c*1000)}", lambda Y, j: enkf(Y, N, c, seed=j))
    for i in (1.02, 1.05, 1.1, 1.2): score(f"n10_c200_i{i}", lambda Y, j: enkf(Y, 10, .2, i, j))
    for i in (1.05, 1.1, 1.2, 1.5): score(f"n10_i{i}", lambda Y, j: enkf(Y, 10, None, i, j))
    (ROOT/"results/lo").mkdir(parents=True, exist_ok=True); np.savez_compressed(ROOT/"results/lo/calc.npz", **res)
