"""カルマンフィルタの章の説明アニメ（模式図。数字は kf_calc.py の 6 点の棒）。  python kf_blender.py [cycle|cov] [確認したいコマ]"""
import blender_anim as B
from blender_anim import *
from kf_calc import M, IN, forecast
W4 = (400, 34)


def history(steps, q, seed=4):
    """本当の棒を 1 本作り、予測と修正の値を順に並べる"""
    rng = np.random.default_rng(seed); x = np.array([20, 30, 40, 50, 35, 20.]); X = x + np.array([0, -4, -5, -6, -3, 0]); P = 16 * IN; out = [("start", 0, x, P, None)]
    for n in range(1, steps + 1):
        X = M @ X + rng.normal(0, q**.5, 6) * np.diag(IN); x, P = forecast(x, P, q * IN); out.append(("f", 2 * n, x, P, None)); y = X[3] + rng.normal(0, 2)
        K = P[:, 3] / (P[3, 3] + 4); x = x + K * (y - x[3]); P = P - np.outer(K, P[3]); out.append(("a", 2 * n, x, P, y))
    return out


def tween(h, t):
    """t = 0〜1 を、段階 k と、段階の中の進み具合に分ける"""
    n = len(h) - 1; u = min(t * n, n - 1e-6); k = int(u); w = ease((u - k) / .6); return k + 1, w, h[k], h[k + 1]


def cycle(only):
    s = scene((800, 640), (4.5, 0, 1.95), (-.12, -1, .2), 10.6); ps = [9 * (i + .42) / 5.84 for i in range(6)]; n = 48; xs = (np.arange(n) + .5) / n * 9; bar = rod(-.75, n, r=.45); h = history(4, .3); Z = lambda T: .35 + (T - 20) * .15
    ball = [Part("primitive_uv_sphere_add", (.12, .37, .66), smooth=True, radius=.17, location=(0, 0, 0)) for _ in range(4)]; tube = [Part("primitive_cylinder_add", (.95, .55, .25), smooth=True, radius=.16, depth=1, location=(0, 0, 0), alpha=.75) for _ in range(4)]
    cap = [Part("primitive_cylinder_add", (.85, .38, .12), radius=.27, depth=.06, location=(0, 0, 0)) for _ in range(8)]; mes = Part("primitive_uv_sphere_add", (.12, .55, .34), smooth=True, radius=.2, location=(0, 0, 0))
    def step(t, i):
        k, w, a, b = tween(h, t); T = a[2] + (b[2] - a[2]) * w; sd = np.sqrt(np.diag(a[3] + (b[3] - a[3]) * w))
        for p, v in zip(bar, np.interp(xs, ps, T)): p.color(turbo((v - 15) / 40), .12)
        for j in range(4):
            c, d = Z(T[j + 1]), sd[j + 1] * .15; ball[j].move(lambda X: X + [ps[j + 1], -.3, c]); tube[j].move(lambda X: X * [1, 1, 2 * d] + [ps[j + 1], 0, c])
            for m, g in ((0, -1), (1, 1)): cap[2 * j + m].move(lambda X: X + [ps[j + 1], 0, c + g * d])
        mes.move(lambda X: X + ([ps[3] + .5, -.4, Z(b[4])] if b[0] == "a" else [0, 60, 0]))
    def draw(im, t, px):
        k, w, a, b = tween(h, t); f = b[0] == "f"; text(im, W4, f"{b[1]} 秒後　" + ("① 計算で 2 秒先を予測する" if f else "② 温度計を読んで直す"), 33, (30, 80, 160) if f else (30, 120, 70)); sd = np.sqrt(np.diag(a[3] + (b[3] - a[3]) * w))
        for j in range(1, 5): q = px((ps[j], 0, -1.25)); text(im, (q[0], q[1] + 16), f"±{sd[j]:.1f}", 32, (200, 85, 25)); text(im, (q[0], q[1] + 54), f"位置 {j}", 24, (90, 90, 90))
        if not f: q = px((ps[3] + .5, -.4, Z(b[4]))); text(im, (q[0] + 12, q[1] + 32), "温度計", 27, (30, 120, 70))
        text(im, (24, 84), "青い玉：推定した温度", 25, (30, 80, 160), "lm"); text(im, (24, 120), "橙色：誤差の標準偏差 [℃]", 25, (200, 85, 25), "lm")
    movie(s, "kalman/cycle.gif", 41, step, draw, ms=170, last=7, colors=90, only=only)


def cov(only):
    s = scene((800, 680), (1.75, 1.75, .75), (-.75, -1, .8), 8.8); h = history(2, 0.); g = 1.15; S = .2
    top = [[Part("primitive_cube_add", (.15, .4, .72) if i == j else (.95, .52, .2), size=.86, location=(j * g, (3 - i) * g, .43), bevel=.03) for j in range(4)] for i in range(4)]; box((-.6, 3 * g + .6, -.6, 3 * g + .6, -.14, -.02), (.88, .9, .93))
    def step(t, i):
        k, w, a, b = tween(h, t); P = a[3] + (b[3] - a[3]) * w
        for r in range(4):
            for c in range(4): v = max(abs(P[r + 1, c + 1]) * S, .015); top[r][c].color((.15, .4, .72) if r == c else (.8, .12, .12) if P[r + 1, c + 1] < -.02 else (.95, .52, .2) if P[r + 1, c + 1] > .02 else (.8, .83, .87)); top[r][c].move(lambda X: X * [1, 1, v / .86])
    def draw(im, t, px):
        k, w, a, b = tween(h, t); P = a[3] + (b[3] - a[3]) * w; m = "はじめ：誤差どうしの関係はない" if t < .02 else f"{b[1]} 秒後　① 予測：熱が伝わり、関係が生まれる" if b[0] == "f" else f"{b[1]} 秒後　② 修正：位置 3 を測ると、柱が低くなる"
        text(im, W4, m, 31, (30, 80, 160) if b[0] == "f" else (30, 120, 70))
        for r in range(4):
            q = px((-.85, (3 - r) * g, 0)); text(im, (q[0] - 6, q[1] + 4), f"{r + 1}", 28, (90, 90, 90)); q = px((r * g, -.9, 0)); text(im, (q[0], q[1] + 10), f"{r + 1}", 28, (90, 90, 90))
        for r in range(4):
            for c in range(4):
                if P[r + 1, c + 1] > .3 and (r == c or (r, c) in ((1, 0), (2, 1), (3, 2))): q = px((c * g, (3 - r) * g, P[r + 1, c + 1] * S)); text(im, (q[0], q[1] - (44 if r == c else 4)), f"{P[r + 1, c + 1]:.1f}", 26, (20, 60, 130) if r == c else (70, 25, 0))
        text(im, (400, 602), "青：分散　橙色：プラスの共分散　赤：マイナスの共分散", 26); text(im, (400, 646), "床の数字は位置の番号。単位は ℃²", 25, (90, 90, 90))
    movie(s, "kalman/cov.gif", 25, step, draw, ms=220, last=6, colors=80, only=only)


if __name__ == "__main__":
    (ROOT / "fig/kalman").mkdir(exist_ok=True); {"cycle": cycle, "cov": cov}[sys.argv[1]](int(sys.argv[2]) if len(sys.argv) > 2 else None)
