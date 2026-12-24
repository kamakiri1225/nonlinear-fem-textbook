"""1/2、1/4 のモデルを鏡映しにする（図のため）"""
import numpy as np


def mirror(N, U, E, data, axes):
    for k in axes:
        s = np.ones(3); s[k] = -1
        E = np.vstack([E, E[:, [1, 0, 3, 2, 5, 4, 7, 6]] + len(N)]); N, U = np.vstack([N, N * s]), np.vstack([U, U * s]); data = {n: np.tile(v, 2) for n, v in data.items()}
    return N, U, E, data
