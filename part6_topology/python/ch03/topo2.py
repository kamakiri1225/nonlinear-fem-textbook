"""片持ち梁のトポロジー最適化（SIMP 法）。べき乗 p、フィルター半径、網目を変えて試すための道具
領域は 横60 × 縦20、力は 1（右端の中央、長さ 2 の範囲にかける）、ヤング率は 1 の無次元の計算"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

W, H = 60, 20
EMIN = 1e-9


def _ke(nu=0.3):
    D = np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]) / (1 - nu ** 2)
    xi, eta = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1]); k = np.zeros((8, 8)); g = 1 / np.sqrt(3)
    for a in (-g, g):
        for b in (-g, g):
            dx, dy = xi * (1 + eta * b) / 2, eta * (1 + xi * a) / 2; B = np.zeros((3, 8))
            B[0, 0::2] = dx; B[1, 1::2] = dy; B[2, 0::2] = dy; B[2, 1::2] = dx; k += B.T @ D @ B / 4
    return k


KE = _ke()


class Beam:
    """nx × ny 個の正方形の要素に分けた片持ち梁"""
    def __init__(s, nx=60, ny=20):
        s.nx, s.ny, s.h = nx, ny, W / nx
        ix, iy = [v.ravel() for v in np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")]
        node = lambda i, j: i * (ny + 1) + j
        conn = np.stack([node(ix, iy), node(ix + 1, iy), node(ix + 1, iy + 1), node(ix, iy + 1)], 1)
        s.dof = (conn[:, :, None] * 2 + np.arange(2)).reshape(-1, 8); s.n = 2 * (nx + 1) * (ny + 1)
        s.rows, s.cols = np.repeat(s.dof, 8, 1).ravel(), np.tile(s.dof, 8).ravel(); s.free = np.arange(2 * (ny + 1), s.n)
        y = np.arange(ny + 1) * s.h - H / 2; w = np.where(abs(y) < 1 - 1e-9, 1.0, np.where(abs(y) < 1 + 1e-9, 0.5, 0)); w /= w.sum()
        s.f = np.zeros(s.n); s.f[2 * node(nx, np.arange(ny + 1)) + 1] = -w
        s.xy = (np.stack([ix, iy], 1) + 0.5) * s.h

    def analyze(s, E):
        """要素のヤング率 E を受け取り、コンプライアンス C と、要素ごとの u^T k0 u を返す"""
        K = sp.csr_matrix(((E[:, None] * KE.ravel()).ravel(), (s.rows, s.cols)), shape=(s.n, s.n))
        u = np.zeros(s.n); u[s.free] = spsolve(K[s.free][:, s.free].tocsc(), s.f[s.free]); ue = u[s.dof]
        return s.f @ u, np.einsum("ij,jk,ik->i", ue, KE, ue)

    def filter(s, r):
        """半径 r の中の密度を、近いほど重く平均する行列。r が要素の幅以下なら何もしない"""
        if r <= s.h: return sp.identity(len(s.xy), format="csr")
        pr = cKDTree(s.xy).query_pairs(r - 1e-9, output_type="ndarray"); d = r - np.linalg.norm(s.xy[pr[:, 0]] - s.xy[pr[:, 1]], axis=1); m = len(s.xy)
        M = sp.csr_matrix((np.r_[d, d, np.full(m, r)], (np.r_[pr[:, 0], pr[:, 1], np.arange(m)], np.r_[pr[:, 1], pr[:, 0], np.arange(m)])), shape=(m, m))
        return sp.diags(1 / np.asarray(M.sum(1)).ravel()) @ M


def optimize(beam, p=3.0, r=1.5, vol=0.4, iters=150, x0=None, keep=()):
    """p：べき乗。数なら一定、[1, 1.5, 2, 3] のような並びなら 30 回ずつ順に上げ、最後の値で残りを回す"""
    steps = list(p) if hasattr(p, "__len__") else [p]
    F = beam.filter(r); x = np.full(len(beam.xy), vol) if x0 is None else x0.copy(); cost = F.T @ np.ones(len(x)); snap = {}
    for it in range(iters):
        q = steps[min(it // 30, len(steps) - 1)]; rho = F @ x
        if it in keep: snap[it] = rho.copy()
        C, ce = beam.analyze(EMIN + rho ** q * (1 - EMIN)); gain = F.T @ (q * rho ** (q - 1) * ce); lo, hi = 1e-9, 1e9
        while hi / lo > 1.0001:
            lam = np.sqrt(lo * hi); new = np.clip(x * np.sqrt(gain / (lam * cost)), np.maximum(1e-3, x - .2), np.minimum(1, x + .2))
            if (F @ new).mean() > vol: lo = lam
            else: hi = lam
        change = abs(new - x).max(); x = new
        if change < 0.01 and it >= 30 * (len(steps) - 1) + 20: break
    rho = F @ x; C = beam.analyze(EMIN + rho ** steps[-1] * (1 - EMIN))[0]
    return dict(rho=rho, C=C, it=it + 1, snap=snap)


def gray(rho):
    """灰色度 [%]：全部 0 か 1 なら 0、全部 0.5 なら 100"""
    return 400 * np.mean(rho * (1 - rho))


def black_white(rho, vol=0.4):
    """密度の高い順に、体積率 vol ちょうどまで材料あり（1）、残りをなし（0）にする"""
    b = np.zeros(len(rho)); b[np.argsort(-rho, kind="stable")[:round(vol * len(rho))]] = 1; return b


_fine = Beam(360, 120)
def true_C(beam, b):
    """あり・なしにした形を、どれも同じ細かい網目（360 × 120）で計算し直した C"""
    k = _fine.nx // beam.nx; g = np.repeat(np.repeat(b.reshape(beam.nx, beam.ny), k, 0), k, 1).ravel()
    return _fine.analyze(EMIN + g * (1 - EMIN))[0]


def compare(cases, picture=None):
    """(名前, 網目, 設定) の並びを順に解いて、同じ物差しで表にする。picture に名前を入れると形の絵も保存する"""
    print("設定                 計算が出すC  灰色度[%]  あり・なしのC")
    out = []
    for name, beam, opt in cases:
        r = optimize(beam, **opt); b = black_white(r["rho"]); r.update(name=name, nx=beam.nx, bw=b, T=true_C(beam, b), g=gray(r["rho"])); out.append(r)
        pad = 20 - sum(2 if ord(c) > 255 else 1 for c in name)
        print(f"{name}{' ' * pad}{r['C']:9.0f}{r['g']:11.0f}{r['T']:14.0f}", flush=True)
    if picture:
        try: import matplotlib.pyplot as plt
        except ImportError: return out
        fig, ax = plt.subplots(len(out), 2, figsize=(13, 2.5 * len(out)), squeeze=False)
        for a, r in zip(ax, out):
            for q, k, t in zip(a, ("rho", "bw"), (r["C"], r["T"])):
                q.imshow(r[k].reshape(r["nx"], -1).T, origin="lower", cmap="Blues", vmin=0, vmax=1); q.axis("off"); q.set_title(f"C = {t:.0f}", fontsize=18)
        fig.tight_layout(); fig.savefig(picture); print("形の絵：", picture); plt.close(fig)
    return out
