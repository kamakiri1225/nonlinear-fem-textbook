"""章をまたいで使う部品：疎行列での組み立てと、拘束つきの連立方程式"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl


def dofs(conn, m):
    """節点番号 → 自由度番号。1節点あたり m 個"""
    return (np.asarray(conn)[:, None] * m + np.arange(m)).ravel()


def assemble(elems, ke_list, n_node, m):
    """要素の行列を全体へ足し込む。0 の場所は記憶しない（疎行列）"""
    I, J, V = [], [], []
    for conn, ke in zip(elems, ke_list):
        d = dofs(conn, m)
        I.append(np.repeat(d, len(d))); J.append(np.tile(d, len(d))); V.append(ke.ravel())
    n = n_node * m
    return sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n))


def solve(K, f, fixed):
    """K u = f を解く。fixed は {自由度番号: 決めた変位}。返すのは変位と反力"""
    u = np.zeros(len(f))
    c = np.array(sorted(fixed), dtype=int)
    u[c] = [fixed[i] for i in c]
    a = np.setdiff1d(np.arange(len(f)), c)
    u[a] = spl.spsolve(K[a][:, a], f[a] - K[a][:, c] @ u[c])
    return u, K @ u - f
