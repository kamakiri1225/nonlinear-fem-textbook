"""箱を組み合わせた形の格子。節点・要素・外側の面を作る（長さは m）"""
import numpy as np

# 面の番号は FrontISTR と同じ（1 から数える）
FACE = {4: [(0, 1), (1, 2), (2, 3), (3, 0)],
        8: [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]}


def grid(*axes, keep=None):
    """座標の列 xs, ys(, zs) から四角形／6面体の格子を作る。keep(要素の中心) が False の要素は捨てる"""
    dim = len(axes); n = [len(a) for a in axes]
    nodes = np.stack([g.ravel(order="F") for g in np.meshgrid(*axes, indexing="ij")], 1)
    cells = np.stack([g.ravel(order="F") for g in np.meshgrid(*[np.arange(k - 1) for k in n], indexing="ij")], 1)
    off = np.array([(0, 0), (1, 0), (1, 1), (0, 1)] if dim == 2 else
                   [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)])
    step = np.cumprod([1] + n[:-1])
    elems = (cells[:, None, :] + off) @ step
    if keep is not None:
        elems = elems[keep(nodes[elems].mean(1))]
    used, inv = np.unique(elems, return_inverse=True)      # 使わない節点を捨てる
    return nodes[used], inv.reshape(elems.shape)


def outer_faces(elems):
    """外側の面。返すのは 要素番号, 面の番号(1〜), 面の節点"""
    E, F, N = [], [], []
    for k, loc in enumerate(FACE[elems.shape[1]], 1):
        E.append(np.arange(len(elems))); F.append(np.full(len(elems), k)); N.append(elems[:, loc])
    E, F, N = map(np.concatenate, (E, F, N))
    _, inv, cnt = np.unique(np.sort(N, 1), axis=0, return_inverse=True, return_counts=True)
    o = cnt[inv.ravel()] == 1                              # 2 回出る面は、となりの要素と共有している
    return E[o], F[o], N[o]


def pick(nodes, faces, cond):
    """面の中心が cond を満たす面だけを取り出す"""
    m = cond(nodes[faces[2]].mean(1))
    return tuple(a[m] for a in faces)
