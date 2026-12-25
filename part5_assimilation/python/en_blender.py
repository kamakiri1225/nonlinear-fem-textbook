"""アンサンブルカルマンフィルタの章の説明アニメ（6 点の棒の計算値を使った模式図）。  python en_blender.py members [確認したいコマ]"""
import blender_anim as B
from blender_anim import *
from kf_calc import M, IN
from en_calc import enkf
C = 7


def history(steps=3, q=.3, seed=3):
    rng = np.random.default_rng(seed); D = np.diag(IN); x0 = np.array([20, 30, 40, 50, 35, 20.]); X = x0 + rng.normal(0, 5, (C, 6)) * D; t = x0 + np.array([0, -4, -5, -6, -3, 0]); out = [("start", 0, X, t)]
    for n in range(1, steps + 1):
        t = M @ t + rng.normal(0, q**.5, 6) * D; X = X @ M.T + rng.normal(0, q**.5, (C, 6)) * D; out.append(("f", 2 * n, X, t)); X, _ = enkf(X, X[:, 3:4], t[3] + rng.normal(0, 1), np.array([[1.]]), rng); out.append(("a", 2 * n, X, t))
    return out


def members(only):
    s = scene((800, 720), (4.5, 0, 2.55), (-.1, -1, .14), 11.6); ps = [9 * (i + .42) / 5.84 for i in range(6)]; n = 40; xs = (np.arange(n) + .5) / n * 9; h = history(); bars = [rod(5.9 - .72 * k, n, r=.27) for k in range(C)]; tr = rod(.0, n, r=.36)
    th = Part("primitive_cylinder_add", (.1, .55, .35), radius=.09, depth=.75, location=(ps[3], -.1, -.72), bevel=.01)
    def step(t, i):
        u = min(t * (len(h) - 1), len(h) - 1 - 1e-6); k = int(u); w = ease((u - k) / .6); a, b = h[k], h[k + 1]; X = a[2] + (b[2] - a[2]) * w; T = a[3] + (b[3] - a[3]) * w
        for bar, x in zip(bars + [tr], list(X) + [T]):
            for p, v in zip(bar, np.interp(xs, ps, x)): p.color(turbo((v - 15) / 40), .12)
    def draw(im, t, px):
        u = min(t * (len(h) - 1), len(h) - 1 - 1e-6); k = int(u); b = h[k + 1]; f = b[0] == "f"; w = ease((u - k) / .6); X = h[k][2] + (b[2] - h[k][2]) * w; sd = X.std(0, ddof=1)
        text(im, (400, 32), "はじめ：少しずつ違う 7 本の計算" if t == 0 else f"{b[1]} 秒後　" + ("① 7 本とも 2 秒先へ計算する" if f else "② 温度計の読みで 7 本を直す"), 32, (30, 80, 160) if f else (30, 120, 70))
        q = px((0, 0, .0)); text(im, (q[0] + 2, q[1] - 44), "本当の棒", 25, (60, 60, 60), "lm"); q = px((ps[3], -.1, -.8)); text(im, (q[0] + 16, q[1] + 6), "温度計", 26, (30, 120, 70), "lm")
        text(im, (400, 696), f"7 本の温度の散らばり（位置 3）　±{sd[3]:.1f} ℃", 28, (200, 85, 25))
    movie(s, "ensemble/members.gif", 31, step, draw, ms=190, last=7, colors=52, only=only)


if __name__ == "__main__":
    (ROOT / "fig/ensemble").mkdir(exist_ok=True); members(int(sys.argv[2]) if len(sys.argv) > 2 else None)
