"""動解析の部品：質量行列、モード、減衰、周波数応答、時刻歴応答、Ritz ベクトル"""
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import fem2d as fe


# ---- 質量行列 ----
def element_mass(xy, rho, t, lumped=False):
    """M = Σ ρ N^T N detJ w t。lumped=True なら対角だけにして、合計の質量を保つ"""
    m = np.zeros((4, 4))
    for xi, eta, w in fe.gauss_points(2):
        N, dN = fe.shape(xi, eta)
        m += rho * t * np.outer(N, N) * np.linalg.det(dN @ xy) * w
    if lumped:
        d = np.diag(m)
        m = np.diag(d * m.sum() / d.sum())
    return np.kron(m, np.eye(2))


# ---- モード解析 ----
def modes(K, M, n, shift=0.0):
    """K φ = ω² M φ を小さい方から n 個。φ^T M φ = 1 にそろえる"""
    lam, phi = spl.eigsh(sp.csc_matrix(K), n, sp.csc_matrix(M), sigma=shift)
    o = np.argsort(lam)
    phi = phi[:, o] / np.sqrt(np.einsum("ij,ij->j", phi[:, o], M @ phi[:, o]))
    return np.sqrt(np.maximum(lam[o], 0)), phi


def ritz(K, M, f, n):
    """荷重から作る Ritz ベクトル。1本目は静的なたわみ、次からは慣性力による変形"""
    lu = spl.splu(sp.csc_matrix(K))
    X, x = [], lu.solve(f)
    for _ in range(n):
        for _ in range(2):                                   # 前のベクトルの成分を除く（2回くり返して誤差を減らす）
            for y in X:
                x = x - y * (y @ (M @ x))
        x = x / np.sqrt(x @ (M @ x))
        X.append(x)
        x = lu.solve(M @ x)
    X = np.array(X).T
    lam, z = la.eigh(X.T @ (K @ X))                          # 縮めた固有値問題
    return np.sqrt(lam), X @ z


# ---- 減衰 ----
def rayleigh(w1, w2, z1, z2):
    """2つの角振動数で減衰比 z1, z2 になる α, β（C = αM + βK）"""
    return np.linalg.solve([[1 / (2 * w1), w1 / 2], [1 / (2 * w2), w2 / 2]], [z1, z2])


# ---- 周波数応答 ----
def frf_direct(K, M, f, w, C=None, eta=0.0):
    """(K(1+iη) + iωC - ω²M) u = f を周波数ごとに解く"""
    Kc = sp.csc_matrix(K) * (1 + 1j * eta)
    return np.array([spl.spsolve(sp.csc_matrix(Kc - x * x * M + (1j * x * C if C is not None else 0)),
                                 f.astype(complex)) for x in w])


def frf_modal(wn, phi, f, w, zeta=0.0, eta=0.0):
    """モードごとの 1 自由度の応答を足し合わせる"""
    p = phi.T @ f
    den = wn**2 * (1 + 1j * eta) - np.asarray(w)[:, None]**2 + 2j * np.asarray(zeta) * wn * np.asarray(w)[:, None]
    return (p / den) @ phi.T


# ---- 時刻歴応答 ----
def newmark(M, C, K, load, dt, n, beta=0.25, gamma=0.5):
    """M a + C v + K u = f(t)。はじめは静止。返すのは (n+1, 自由度) の変位"""
    M, C, K = (sp.csc_matrix(A) for A in (M, C, K))
    nd = M.shape[0]
    u, v = np.zeros(nd), np.zeros(nd)
    a = spl.spsolve(M, load(0.0))
    a1, a2, a3 = 1 / (beta * dt**2), 1 / (beta * dt), 1 / (2 * beta) - 1
    lu = spl.splu(sp.csc_matrix(K + gamma / (beta * dt) * C + a1 * M))
    U = [u]
    for i in range(1, n + 1):
        up = u + dt * v + dt**2 * (0.5 - beta) * a           # 予測（新しい加速度を除いた部分）
        vp = v + dt * (1 - gamma) * a
        rhs = load(i * dt) + M @ (a1 * up) + C @ (gamma * dt * a1 * up - vp)
        u = lu.solve(rhs)
        a = a1 * (u - up)
        v = vp + gamma * dt * a
        U.append(u)
    return np.array(U)


def modal_newmark(wn, phi, zeta, f, amp, dt, n):
    """モード座標（1自由度の集まり）で時間積分して、変位に戻す"""
    m = len(wn)
    q = newmark(sp.eye(m), sp.diags(2 * np.asarray(zeta) * wn * np.ones(m)), sp.diags(wn**2),
                lambda t: phi.T @ f * amp(t), dt, n)
    return q @ phi.T
