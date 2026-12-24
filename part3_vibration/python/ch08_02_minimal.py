"""ノッチフィルターを自分で作る（numpy だけで動く）。50 Hz の動きに 536 Hz の揺れが混ざった信号から、536 Hz だけを小さくする"""
import numpy as np

ts = 2.5e-4                                   # 信号を取る間隔 [s]
fn, zeta, depth = 536., 0.5, 0.1              # 真ん中の振動数、幅、深さ（真ん中で何倍にするか）

c = 1 / np.tan(np.pi * fn * ts)               # 連続の式を、とびとびの時刻の式に直すための数
a0 = c * c + 2 * zeta * c + 1
b0 = (c * c + 2 * zeta * depth * c + 1) / a0
b1 = a1 = 2 * (1 - c * c) / a0
b2 = (c * c - 2 * zeta * depth * c + 1) / a0
a2 = (c * c - 2 * zeta * c + 1) / a0
print("b0, b1, b2 =", round(b0, 4), round(b1, 4), round(b2, 4))
print("a1, a2     =", round(a1, 4), round(a2, 4))

t = np.arange(0, 0.2, ts)
slow, fast = np.sin(2 * np.pi * 50 * t), np.sin(2 * np.pi * 536 * t)


def run(u):
    y = np.zeros_like(u)
    u1 = u2 = y1 = y2 = 0.                    # 1 つ前と 2 つ前の、入力と出力
    for i in range(len(u)):
        y[i] = b0 * u[i] + b1 * u1 + b2 * u2 - a1 * y1 - a2 * y2
        u2, u1, y2, y1 = u1, u[i], y1, y[i]
    return y


end = t > 0.1                                 # 動き始めの乱れが消えたあと
for name, u in (("50 Hz", slow), ("536 Hz", fast)):
    y = run(u)
    print(name, "は", round(np.sqrt(np.mean(y[end]**2) / np.mean(u[end]**2)), 3), "倍")
print("混ざった信号の最大", round(abs(slow + fast)[end].max(), 2), "→", round(abs(run(slow + fast))[end].max(), 2))
