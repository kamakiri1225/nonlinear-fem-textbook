"""7・8 章で使う部品：送り軸（モーター・ねじ・テーブル）と、サーボの制御。単位は m, kg, s, N, rad"""
import numpy as np
from scipy.linalg import expm, eigh

LEAD = .01; R = LEAD / 2 / np.pi                         # ねじのリード 10 mm。1 rad でテーブルが R [m] 進む
JM, JS, MT = 1.5e-3, 6.5e-4, 200.                        # 回転子、ねじの慣性モーメント [kg m²]、テーブル [kg]
KC, KA = 5000., 1.06e8                                   # モーターとねじの間のねじりばね [N m/rad]、ねじの軸方向のばね [N/m]
J = JM + JS + MT * R**2                                  # モーター軸で見た、全体の慣性モーメント
TS, TAU = 2.5e-4, 1 / (2 * np.pi * 600)                  # 制御の周期 [s]、トルクが出るまでの遅れ [s]


def matrices(ka=KA, mt=MT, kc=KC):
    """変数は モーターの角度、ねじの角度、テーブルの位置"""
    M = np.diag([JM, JS, mt]); K = np.array([[kc, -kc, 0], [-kc, kc + ka * R * R, -ka * R], [0, -ka * R, ka]])
    return M, K


def modes(**k):
    w2, V = eigh(*matrices(**k)[::-1]); return np.sqrt(np.maximum(w2, 0)), V     # V^T M V = 1


class Axis:
    """x' = A x + B [トルクの指令, テーブルを押す力]。出力は モーターの角度、速さ、テーブルの位置"""
    def __init__(s, rigid=False, zeta=.02, ts=TS, **k):
        w, V = modes(**k); n = 1 if rigid else 3; w, V = w[:n].copy(), V[:, :n]; w[0] = 0
        if rigid: V = np.array([[1], [1], [R]]) / np.sqrt(JM + JS + k.get("mt", MT) * R * R)
        A = np.zeros((2 * n + 1,) * 2); A[:n, n:2 * n] = np.eye(n); A[n:2 * n, :n] = -np.diag(w**2); A[n:2 * n, n:2 * n] = -np.diag(2 * zeta * w)
        A[n:2 * n, -1] = V[0]; A[-1, -1] = -1 / TAU; B = np.zeros((2 * n + 1, 2)); B[-1, 0] = 1 / TAU; B[n:2 * n, 1] = V[2]
        C = np.zeros((3, 2 * n + 1)); C[0, :n] = V[0]; C[1, n:2 * n] = V[0]; C[2, :n] = V[2]
        E = expm(np.block([[A, B], [np.zeros((2, 2 * n + 3))]]) * ts); s.A, s.B, s.C, s.Ad, s.Bd, s.ts = A, B, C, E[:-2, :-2], E[:-2, -2:], ts

    def plant(s, f):
        """指令したトルク → モーターの速さ。周期ごとの制御から見た周波数応答（計算の 1 周期の遅れも入れる）"""
        z = np.exp(2j * np.pi * np.asarray(f) * s.ts); I = np.eye(len(s.Ad))
        return np.array([(s.C[1] @ np.linalg.solve(v * I - s.Ad, s.Bd[:, 0])) / v for v in z])


def notch(fn, zeta, depth, ts=TS):
    """ノッチフィルター。真ん中 fn で depth 倍。返すのは b, a（a[0] = 1）"""
    c = 1 / np.tan(np.pi * fn * ts); a0 = c * c + 2 * zeta * c + 1; p = 2 * (1 - c * c) / a0
    return np.array([(c * c + 2 * zeta * depth * c + 1) / a0, p, (c * c - 2 * zeta * depth * c + 1) / a0]), np.array([1, p, (c * c - 2 * zeta * c + 1) / a0])


def resp(ba, f, ts=TS):
    z = np.exp(-2j * np.pi * np.asarray(f) * ts); (b, a) = ba; return (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)


class Servo:
    """位置 P、速度 PI、ノッチ。kv は [N m s/rad]、kp は [1/s]、ti は [s]（None なら積分なし）、ff と tff は速さとトルクの先回り（0〜1）"""
    def __init__(s, axis, kv, kp=0., ti=None, filt=(), ff=0., tff=0.):
        s.ax, s.kv, s.kp, s.ti, s.filt, s.ff, s.tff = axis, kv, kp, ti, filt, ff, tff; s.n = len(axis.Ad); s.size = s.n + 2 + 2 * len(filt)

    def step(s, q, ref=0., vref=0., force=0., aref=0.):
        """q = [軸の状態, 1 周期前に決めたトルク, 積分, フィルターの記憶]。1 周期進める"""
        n = s.n; x = q[:n]; th, om, _ = s.ax.C @ x; new = np.empty_like(q)
        e = s.kp * (ref - th) + s.ff * vref - om                                    # 位置の P → 速さの指令 → 速さのずれ
        new[n + 1] = q[n + 1] + (s.ax.ts / s.ti * e if s.ti else 0.); u = s.kv * (e + new[n + 1]) + s.tff * J * aref
        for i, (b, a) in enumerate(s.filt):                                         # フィルター（差分の式）
            j = n + 2 + 2 * i; y = b[0] * u + q[j]; new[j] = b[1] * u - a[1] * y + q[j + 1]; new[j + 1] = b[2] * u - a[2] * y; u = y
        new[:n] = s.ax.Ad @ x + s.ax.Bd @ (q[n], force); new[n] = u
        return new

    def radius(s):
        """1 周期で、揺れが何倍になるか（いちばん大きいもの）。1 より大きいと発散する"""
        G = np.array([s.step(e) for e in np.eye(s.size)]).T; w = np.linalg.eigvals(G)
        if not s.kp: w = w[abs(w - 1) > 1e-7]                                       # 速度だけの制御では、位置は決まらない
        k = abs(w).argmax(); return abs(w[k]), abs(np.angle(w[k])) / 2 / np.pi / s.ax.ts

    def run(s, T, ref=None, force=None, noise=0., seed=0):
        """返すのは 時刻、モーターの角度、速さ、テーブルの位置、トルクの指令"""
        N = int(round(T / s.ax.ts)); q = np.zeros(s.size); out = np.zeros((N, 5)); g = np.random.default_rng(seed)
        for i in range(N):
            t = i * s.ax.ts; r, v, *a = ref(t) if ref else (0., 0.); out[i] = t, *(s.ax.C @ q[:s.n]), q[s.n]
            q = s.step(q, r, v, (force(t) if force else 0.) + noise * g.standard_normal(), a[0] if a else 0.)
        return out.T


def limit(make, lo, hi, it=40):
    """安定でいられる最大のゲイン"""
    for _ in range(it): m = (lo + hi) / 2; lo, hi = (m, hi) if make(m).radius()[0] < 1 else (lo, m)
    return lo


def margins(L, f):
    """開ループ L から、ゲイン余裕 [倍]、その振動数、位相余裕 [度]、その振動数。いちばん小さいもの"""
    ph = np.unwrap(np.angle(L)); g = abs(L); gm = (np.inf, 0.); pm = (np.inf, 0.)
    im = L.imag; k = np.where((np.diff(np.sign(im)) != 0) & (L.real[:-1] < 0))[0]
    for i in k: gm = min(gm, (1 / g[i], f[i]))
    for i in np.where(np.diff(np.sign(g - 1)) != 0)[0]: pm = min(pm, (abs((np.degrees(ph[i]) + 180 + 180) % 360 - 180), f[i]))
    return *gm, *pm
