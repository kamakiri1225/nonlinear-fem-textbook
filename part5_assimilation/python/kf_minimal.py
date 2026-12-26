"""カルマンフィルタの章に載せたプログラム。python kf_minimal.py"""
import numpy as np


def scalar():
    # --- 1 変数（3 節） ---
    T_air, c = 20.0, 0.9      # 空気の温度、温度差の減衰係数
    Q, R = 1.0, 4.0           # モデル誤差分散、観測誤差分散
    T, P = 60.0, 16.0         # 解析値と解析誤差分散の初期値

    for n, y in enumerate([50.0, 46.0, 45.0], start=1):   # y は観測値
        T = T_air + c * (T - T_air)    # 式①　予測値
        P = c**2 * P + Q               # 式②　予測誤差分散
        K = P / (P + R)                # 式③　カルマンゲイン
        T = T + K * (y - T)            # 式④　解析値
        P = (1 - K) * P                # 式⑤　解析誤差分散
        print(f"{n} 回目  K={K:.3f}  解析値 {T:.1f} ℃  分散 {P:.2f} ℃²")


def bar():
    # --- 6 点の棒（5 節の式、6 節の条件） ---
    M = np.zeros((6, 6))                  # 状態遷移行列
    M[0, 0] = M[5, 5] = 1                 # 両端は 20 ℃ のまま
    for i in range(1, 5):
        M[i, i-1:i+2] = [0.2, 0.6, 0.2]
    H = np.array([[0, 0, 0, 1, 0, 0]])    # 位置 3 だけを観測する
    Q = np.diag([0, 0.5, 0.5, 0.5, 0.5, 0])
    R = np.array([[4.0]])

    def correct(x, P, y):
        K = P @ H.T @ np.linalg.inv(H @ P @ H.T + R)    # 式③
        x = x + K @ (y - H @ x)                         # 式④
        P = (np.eye(6) - K @ H) @ P                     # 式⑤
        return x, P

    # 1 回目の予測値と予測誤差共分散行列
    x = np.array([20.0, 26, 35, 40, 31, 20])
    P = np.zeros((6, 6))
    P[1:5, 1:5] = [[4, 1, 2, 0.75], [1, 9, 8, 3], [2, 8, 16, 6], [0.75, 3, 6, 9]]

    x, P = correct(x, P, 45.0)            # 1 回目の観測値 45 ℃
    print("1 回目の解析値", x.round(1))
    x = M @ x                             # 式①
    P = M @ P @ M.T + Q                   # 式②
    print("2 秒後の予測値", x.round(1))
    x, P = correct(x, P, 43.0)            # 2 回目の観測値 43 ℃
    print("2 回目の解析値", x.round(1))
    print("標準偏差      ", np.sqrt(np.diag(P)).round(2))


if __name__ == "__main__":
    scalar()
    bar()
