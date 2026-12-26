"""5日目：片持ち梁のトポロジー最適化（SIMP 法）。長さ・力・ヤング率を 1 とした無次元の計算
使い方： python day5_cantilever.py        （体積率 0.2, 0.4, 0.6 を順に解く）
必要なもの： numpy, scipy, matplotlib"""
import os
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

NX, NY = 60, 20        # 要素の数（横, 縦）。1 要素は 1 辺 1 の正方形
P = 3.0                # SIMP のべき乗
RMIN = 1.5             # フィルターの半径（要素いくつ分か）。意味は第 3 章で説明する
EMIN = 1e-9            # 穴の所の、ごく小さいヤング率（行列が解けなくなるのを防ぐ）


def element_stiffness(nu=0.3):
    """1 要素の剛性行列（平面応力の 4 節点四角形、ヤング率 1）"""
    D = np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]) / (1 - nu ** 2)
    xi, eta = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1])
    k = np.zeros((8, 8)); g = 1 / np.sqrt(3)
    for a in (-g, g):
        for b in (-g, g):
            dx, dy = xi * (1 + eta * b) / 2, eta * (1 + xi * a) / 2
            B = np.zeros((3, 8))
            B[0, 0::2] = dx; B[1, 1::2] = dy; B[2, 0::2] = dy; B[2, 1::2] = dx
            k += B.T @ D @ B / 4
    return k


# --- 節点・要素・支え・力（問題の設定） ---
KE = element_stiffness()
ix, iy = [v.ravel() for v in np.meshgrid(np.arange(NX), np.arange(NY), indexing="ij")]
node = lambda i, j: i * (NY + 1) + j
conn = np.stack([node(ix, iy), node(ix + 1, iy), node(ix + 1, iy + 1), node(ix, iy + 1)], 1)
dof = (conn[:, :, None] * 2 + np.arange(2)).reshape(-1, 8)
ndof = 2 * (NX + 1) * (NY + 1)
f = np.zeros(ndof); f[2 * node(NX, NY // 2) + 1] = -1.0      # 右端の真ん中を下へ 1 で押す
free = np.arange(2 * (NY + 1), ndof)                         # 左端の節点はすべて固定
rows, cols = np.repeat(dof, 8, 1).ravel(), np.tile(dof, 8).ravel()

# --- フィルター（近くの要素との重みつき平均） ---
xy = np.stack([ix, iy], 1)
W = np.maximum(0, RMIN - np.linalg.norm(xy[:, None] - xy[None], axis=2))
W = sp.csr_matrix(W / W.sum(1, keepdims=True))


def analyze(rho):
    """密度 rho を受け取り、コンプライアンス C と、要素ごとの u^T k0 u（k0 はヤング率 1 の要素剛性行列）を返す"""
    E = EMIN + rho ** P * (1 - EMIN)                                           # 式(12)
    K = sp.csr_matrix(((E[:, None] * KE.ravel()).ravel(), (rows, cols)), shape=(ndof, ndof))
    u = np.zeros(ndof); u[free] = spsolve(K[free][:, free].tocsc(), f[free])   # 式(4)
    ue = u[dof]
    return f @ u, np.einsum("ij,jk,ik->i", ue, KE, ue)                         # 式(5)


def optimize(vol, iters=100):
    x = np.full(NX * NY, vol); hist = []
    for _ in range(iters):
        rho = W @ x
        C, ce = analyze(rho); hist.append(C)
        gain = W.T @ (P * rho ** (P - 1) * (1 - EMIN) * ce)  # 材料を足したときの効き（式は第 3 章の補足で導く）
        cost = W.T @ np.ones(NX * NY)
        lo, hi = 1e-9, 1e9                                   # 体積の制約に合う lam を二分法で探す
        while hi / lo > 1.0001:
            lam = np.sqrt(lo * hi)
            new = np.clip(x * np.sqrt(gain / (lam * cost)), np.maximum(1e-3, x - 0.2), np.minimum(1, x + 0.2))
            if (W @ new).mean() > vol: lo = lam
            else: hi = lam
        change = abs(new - x).max(); x = new
        if change < 0.01: break
    rho = W @ x
    hist.append(analyze(rho)[0])
    return rho, np.array(hist)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(here, "results"), exist_ok=True)
    full = analyze(np.ones(NX * NY))[0]
    print(f"全部を材料で埋めた板    C = {full:7.1f}")
    print("体積率  反復  最初のC   最後のC   全部埋めた板の何倍  同じ重さのまっすぐな板のC")
    shapes = []
    for vol in (0.2, 0.4, 0.6):
        rho, hist = optimize(vol)
        half = vol * NY / 2                                  # 高さを vol 倍にした板（真ん中に置く）
        straight = (abs(iy + 0.5 - NY / 2) < half).astype(float)
        assert abs(straight.mean() - vol) < 1e-9 and abs(rho.mean() - vol) < 1e-3
        Cs = analyze(straight)[0]
        print(f" {vol:.1f}   {len(hist)-1:4d}  {hist[0]:8.1f}  {hist[-1]:8.1f}   {hist[-1]/full:8.2f}        {Cs:10.1f}")
        shapes.append(rho); np.savez(os.path.join(here, "results", f"v{int(vol*100)}.npz"), rho=rho, hist=hist, straight=straight)
    try:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(3, 1, figsize=(8, 9))
        for a, r, v in zip(ax, shapes, (0.2, 0.4, 0.6)):
            a.imshow(r.reshape(NX, NY).T, origin="lower", cmap="gray_r", vmin=0, vmax=1)
            a.set_title(f"volume fraction {v}", fontsize=18); a.axis("off")
        fig.tight_layout(); fig.savefig(os.path.join(here, "results", "shapes.png"), dpi=100)
        print("形の絵： results/shapes.png")
    except ImportError:
        print("matplotlib が無いので、絵は省きました")
