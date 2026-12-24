"""第6章の計算モデル（格子・拘束・荷重）。Python と FrontISTR で同じものを使う"""
import numpy as np

E, nu = 205000.0, 0.3


def grid(X, Y, Z=None):
    """2次元に並んだ座標から、節点と四角形要素を作る。1つ目の番号が ξ の向き"""
    n1, n2 = X.shape
    nodes = np.column_stack([a.ravel(order="F") for a in ((X, Y) if Z is None else (X, Y, Z))])
    k = lambda i, j: j * n1 + i
    elems = [[k(i, j), k(i+1, j), k(i+1, j+1), k(i, j+1)] for j in range(n2-1) for i in range(n1-1)]
    return nodes, np.array(elems)


def merge(parts):
    """格子をつなぐ。同じ場所の節点は 1 つにまとめる"""
    P = np.vstack([p for p, _ in parts])
    off = np.cumsum([0] + [len(p) for p, _ in parts])
    el = np.vstack([e + o for (_, e), o in zip(parts, off)])
    _, idx, inv = np.unique(np.round(P, 7), axis=0, return_index=True, return_inverse=True)
    return P[idx], inv.ravel()[el]


def hole_plate(n, a=5.0, W=50.0, L=100.0, bias=6.0):
    """丸穴のある板の 1/4。n は 45°あたりの分割数"""
    s = np.linspace(0, 1, 2*n + 1)
    r = (np.exp(np.log(bias * n) * s) - 1) / (bias * n - 1)          # 穴の近くを細かく
    th = np.linspace(0, np.pi / 2, 2*n + 1)
    m = np.maximum(np.cos(th), np.sin(th))
    R, T = np.meshgrid(r, th, indexing="ij")
    o = W / np.tile(m, (len(r), 1))
    X = (a + (o - a) * R) * np.cos(T); Y = (a + (o - a) * R) * np.sin(T)
    p1 = grid(X, Y)
    y = Y[-1, th <= np.pi / 4 + 1e-9]
    Xr, Yr = np.meshgrid(np.linspace(W, L, n + 1), y, indexing="ij")
    nodes, el = merge([p1, grid(Xr, Yr)])
    return nodes, el


def cylinder(nr, nt, ri=50.0, ro=100.0):
    """円筒の断面の 1/4"""
    R, T = np.meshgrid(np.linspace(ri, ro, nr + 1), np.linspace(0, np.pi/2, nt + 1), indexing="ij")
    return grid(R * np.cos(T), R * np.sin(T))


def edge_traction(nodes, elems, on, traction):
    """境界の辺に力を働かせる。on(中点) が真の辺が対象。traction(中点) は力/長さ"""
    f = np.zeros(2 * len(nodes))
    for c in elems:
        for a, b in zip(c, np.roll(c, -1)):
            if on(nodes[a]) and on(nodes[b]):
                l = np.linalg.norm(nodes[b] - nodes[a])
                q = np.asarray(traction(nodes[a], nodes[b])) * l / 2
                f[2*a:2*a+2] += q; f[2*b:2*b+2] += q
    return f


def square_plate(n, L=100.0):
    s = np.linspace(0, L, n + 1)
    X, Y = np.meshgrid(s, s, indexing="ij")
    return grid(X, Y, 0 * X)


def clamped_bc(nodes, L=100.0):
    on = np.isclose(nodes[:, :2], 0).any(1) | np.isclose(nodes[:, :2], L).any(1)
    return {6*i + k: 0.0 for i in np.where(on)[0] for k in range(6)}


ROOF = dict(L=50.0, R=25.0, t=0.25, E=4.32e8, nu=0.0, q=90.0, phi=np.radians(40))


def roof(n):
    """スコーデリス・ロー屋根の 1/4。x=0 が両端を支える壁、x=L/2 が中央、頂上が y=0"""
    c = ROOF
    x, p = np.linspace(0, c["L"]/2, n + 1), np.linspace(0, c["phi"], n + 1)
    X, P = np.meshgrid(x, p, indexing="ij")
    nodes, el = grid(X, c["R"] * np.sin(P), c["R"] * np.cos(P))
    bc = {}
    for i, (px, py, pz) in enumerate(nodes):
        if np.isclose(px, 0):                    # 壁：y と z を止める（x と回転は自由）
            bc.update({6*i+1: 0, 6*i+2: 0})
        if np.isclose(px, c["L"]/2):             # 中央の対称面
            bc.update({6*i: 0, 6*i+4: 0, 6*i+5: 0})
        if np.isclose(py, 0):                    # 頂上の対称面
            bc.update({6*i+1: 0, 6*i+3: 0, 6*i+5: 0})
    edge = int(np.argmin(abs(nodes[:, 0] - c["L"]/2) + abs(nodes[:, 1] - c["R"]*np.sin(c["phi"]))))
    return nodes, el, bc, edge
