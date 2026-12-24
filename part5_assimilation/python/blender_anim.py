"""説明のためのアニメ（模式図）を Blender で作る。計算結果の図ではない。
pip install bpy pillow のあと  python blender_anim.py [burner|adjoint|fix|weather] [確認したいコマ]"""
import sys, math, tempfile, warnings
from pathlib import Path
import numpy as np, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont
warnings.filterwarnings("ignore", category=DeprecationWarning); ROOT = Path(__file__).resolve().parent.parent
FONT = next((p for p in ("C:/Windows/Fonts/meiryo.ttc", "/mnt/c/Windows/Fonts/meiryo.ttc") if Path(p).exists()), None)
TURBO = np.array([[48, 18, 59], [70, 107, 227], [40, 187, 235], [50, 242, 152], [164, 252, 60], [237, 208, 58], [251, 128, 34], [210, 49, 5], [122, 4, 3]]) / 255
turbo = lambda t: np.array([np.interp(np.clip(t, 0, 1), np.linspace(0, 1, 9), TURBO[:, i]) for i in range(3)])
lin = lambda c: tuple(np.where(np.array(c) < .04045, np.array(c) / 12.92, ((np.array(c) + .055) / 1.055)**2.4)) + (1.,)     # sRGB → Blender の色
ease = lambda t: (lambda x: x * x * (3 - 2 * x))(min(max(t, 0.), 1.))


def scene(size, center, direction, width):
    """まっさらな場面。平行投影のカメラ、光 2 つ、白い背景"""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = size; s.view_settings.view_transform = "Standard"; s.render.film_transparent = True
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam
    d = Vector(direction).normalized(); cam.location = Vector(center) + d * 20; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.type = "ORTHO"; cam.data.ortho_scale = width
    for rot, e in (((.7, .25, .5), 2.4), ((1.1, -.2, -1.0), .8)):
        l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = e; l.data.angle = .1; l.rotation_euler = rot; s.collection.objects.link(l)
    return s


class Part:
    """形を頂点の式で動かせる部品。color(rgb, glow) で色と光り方を変える"""
    def __init__(self, op, color, bevel=0., smooth=False, metal=0., alpha=1., cuts=0, **kw):
        getattr(bpy.ops.mesh, op)(**kw); self.o = o = bpy.context.object
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if cuts:
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.subdivide(number_cuts=cuts); bpy.ops.object.mode_set(mode="OBJECT")
        if bevel:
            b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
        if smooth: bpy.ops.object.shade_smooth()
        self.m = m = bpy.data.materials.new("m"); m.use_nodes = True; self.b = m.node_tree.nodes["Principled BSDF"]; o.data.materials.append(m)
        self.b.inputs["Roughness"].default_value = .45; self.b.inputs["Metallic"].default_value = metal; self.b.inputs["Alpha"].default_value = alpha
        self.X = np.array([v.co[:] for v in o.data.vertices]); self.color(color)

    def color(self, rgb, glow=0.):
        self.b.inputs["Base Color"].default_value = lin(rgb); self.b.inputs["Emission Color"].default_value = lin(rgb); self.b.inputs["Emission Strength"].default_value = glow

    def move(self, f):
        self.o.data.vertices.foreach_set("co", np.asarray(f(self.X), np.float32).ravel()); self.o.data.update()


def box(b, color, **kw):
    x0, x1, y0, y1, z0, z1 = b; return Part("primitive_cube_add", color, size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), scale=(x1 - x0, y1 - y0, z1 - z0), **kw)


def text(im, xy, s, size=30, fill=(20, 20, 20), anchor="mm"):
    ImageDraw.Draw(im).text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor=anchor)


def arrow(im, a, b, fill, w=6):
    d = ImageDraw.Draw(im); a, b = np.array(a, float), np.array(b, float); n = np.linalg.norm(b - a)
    if n < 4: return
    u = (b - a) / n; h = min(20, n); v = np.array([-u[1], u[0]]); d.line([*a, *(b - u * h * .8)], fill=fill, width=w); d.polygon([tuple(b), tuple(b - u * h + v * h * .55), tuple(b - u * h - v * h * .55)], fill=fill)


def movie(s, name, frames, step, draw, last=6, ms=110, colors=64, only=None):
    """step(t) で場面を動かし、draw(画像, t, 座標→画素) で文字を書く。t は 0〜1"""
    out = []; tmp = Path(tempfile.mkdtemp()) / "f.png"; W, H = s.render.resolution_x, s.render.resolution_y
    def px(p):
        q = world_to_camera_view(s, s.camera, Vector(p)); return q.x * W, (1 - q.y) * H
    for i in range(frames) if only is None else [only]:
        t = i / (frames - 1); step(t, i); keep = ROOT / f"results/frames/{Path(name).stem}_{i}.png"      # 途中で落ちても、もう一度流せば続きから描く（形を変えたら frames を消す）
        if only is not None or not keep.exists(): s.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); keep.parent.mkdir(exist_ok=True); keep.write_bytes(tmp.read_bytes())
        else: tmp.write_bytes(keep.read_bytes())
        f = Image.open(tmp).convert("RGBA"); im = Image.new("RGBA", f.size, "white"); im.alpha_composite(f); im = im.convert("RGB"); draw(im, t, px); out.append(im)
    if only is not None:
        out[0].save(ROOT / f"results/{Path(name).stem}_{only}.png"); return
    pal = Image.new("RGB", (W, H * 4))
    for n in range(4): pal.paste(out[round(n * (len(out) - 1) / 3)], (0, H * n))
    c = np.vstack([np.array(pal.quantize(colors, method=Image.Quantize.FASTOCTREE).getpalette()[:colors * 3]).reshape(-1, 3), [[255, 255, 255]]]).astype(np.uint8); hole = len(c)
    pal = Image.new("P", (1, 1)); pal.putpalette(list(c.ravel()) + [0] * (768 - 3 * len(c))); q, old = [], None
    for f in out:                                              # 前のコマからほとんど変わらない画素は透明にして、容量を減らす
        a = np.array(f).astype(int); k = np.array(f.quantize(palette=pal, dither=Image.Dither.NONE)); k[(a > 250).all(2)] = hole - 1; k[k >= hole] = hole - 1
        if old is None: old, seen = k.copy(), a.copy(); g = k
        else:
            same = (k == old) | (abs(a - seen).max(2) <= 5); g = np.where(same, hole, k); old = np.where(same, old, k); seen = np.where(same[..., None], seen, a)
        m = Image.fromarray(g.astype(np.uint8), "P"); m.putpalette(pal.getpalette()); q.append(m)
    p = ROOT / "fig" / name; q[0].save(p, save_all=True, append_images=q[1:], duration=[ms * 5] + [ms] * (len(q) - 2) + [int(ms * last * 2)], loop=0, optimize=False, transparency=hole, disposal=1); print(p.name, p.stat().st_size // 1024, "KB")


def rod(z, n=40, L=9., r=.42):
    """n 個の輪切りを並べた丸棒"""
    return [Part("primitive_cylinder_add", (.5, .5, .5), radius=r, depth=L / n * 1.01, location=(L * (i + .5) / n, 0, z), rotation=(0, math.pi / 2, 0), vertices=48) for i in range(n)]


def burner(only):
    """第1章：バーナーで熱した棒と、温度計。計算は、熱した場所を知らない"""
    s = scene((800, 640), (4.5, 0, .55), (-.3, -1, .42), 11.6); L, n = 9., 40; xs = (np.arange(n) + .5) / n * .3; top, bot = rod(1.9), rod(-1.3)
    fire = [Part("primitive_cone_add", c, smooth=True, radius1=a, radius2=0, depth=d, location=(6., 0, .55 + d / 2), alpha=.75) for a, d, c in ((.34, 1.0, (1., .45, .05)), (.18, .65, (1., .85, .2)))]
    pipe = Part("primitive_cylinder_add", (.35, .36, .4), radius=.2, depth=.6, location=(6., 0, .25), bevel=.02)
    th = [Part("primitive_cylinder_add", (.1, .55, .35), radius=.07, depth=1., location=(30 * p, -.1, 2.75), bevel=.01) for p in (.05, .15, .25)]
    def step(t, i):
        q = ease(t * 1.6)
        for p, x in zip(top, xs): p.color(turbo((.02 + .95 * q * math.exp(-((x - .2) / .03)**2 / 2))), .12)
        for p in bot: p.color(turbo(.25), .12)
        f = (1 + .12 * math.sin(i * 2.1)) if t < .8 else 0.
        for p in fire: b = p.X[:, 2].min(); p.move(lambda X: np.column_stack([X[:, 0], X[:, 1], b + (X[:, 2] - b) * f + (0 if f else -9)]))
    def draw(im, t, px):
        text(im, (400, 28), "本当の棒と、計算の中の棒（模式図）", 32); a = px((0, 0, 1.9)); b = px((0, 0, -1.3))
        text(im, (30, a[1] - 128), "本当の棒", 30, (178, 34, 34), "lm"); text(im, (110, b[1] + 62), "計算の中の棒：熱した場所を知らない", 30, (30, 80, 160), "lm")
        text(im, (px((7.5, 0, 3.3))[0] + 10, px((7.5, 0, 3.3))[1] - 24), "温度計", 28, (20, 110, 70)); text(im, (400, 606), "3 本の温度計で、計算の棒を直せるか？", 32)
    movie(s, "ch01/B1_本当の棒と計算の棒.gif", 14, step, draw, only=only)


def adjoint(only):
    """第7章：前へ計算し、測定とのずれを後ろへ運ぶ"""
    s = scene((800, 600), (4.6, 0, -.15), (0, -1, .28), 11.2); T = 6; X = [i * 1.8 for i in range(T)]; f = [1.7 * .86**i for i in range(T)]
    node = [Part("primitive_uv_sphere_add", (.12, .37, .66), smooth=True, radius=.2, location=(x, 0, -1.4 + z)) for x, z in zip(X, f)]; ob = {2: 1.75, 3: 1.55, 5: 1.25}
    mes = [Part("primitive_cube_add", (.17, .55, .34), size=.32, location=(X[k], 0, -1.4 + f[k] + v), rotation=(0, math.pi / 4, 0)) for k, v in ob.items()]; runner = Part("primitive_uv_sphere_add", (.12, .37, .66), smooth=True, radius=.33, location=(0, 0, 0))
    def pos(t):
        if t < .5: u = min(t / .42, 1) * (T - 1); back = False
        else: u = (1 - min((t - .5) / .42, 1)) * (T - 1); back = True
        k = min(int(u), T - 2); return u, back, (X[k] + (u - k) * 1.8, -1.4 + f[k] + (u - k) * (f[k + 1] - f[k]))
    def step(t, i):
        u, back, (x, z) = pos(t); w = (.12, .37, .66) if not back else (.85, .38, .12); runner.color(w, .3); g = 1. if not back else .75 + .3 * sum(k >= u - 1e-6 for k in ob); runner.move(lambda V: V * g + [x, 0, z])
        for k, p in enumerate(node): p.color((.12, .37, .66) if (not back and k <= u + 1e-6) or back else (.75, .8, .85), .1)
    def draw(im, t, px):
        u, back, _ = pos(t); text(im, (400, 28), "4DVar の 1 回分（模式図）", 32); d = ImageDraw.Draw(im)
        for k, v in ob.items():
            a, b = px((X[k], 0, -1.4 + f[k] + .25)), px((X[k], 0, -1.4 + f[k] + v - .28))
            if u >= k or back: d.line([*a, *b], fill=(217, 102, 31), width=5)
        a = px((X[0], 0, -1.4 + f[0])); text(im, (a[0] + 4, a[1] - 52), "はじめ", 28)
        a = px((X[2], 0, -1.4 + f[2] + ob[2])); text(im, (a[0], a[1] - 44), "測定", 28, (20, 110, 70))
        if not back: text(im, (400, 520), "① 前へ計算して、測定とのずれを出す", 32, (30, 80, 160))
        else: text(im, (400, 520), "② ずれを集めながら、後ろへ戻る", 32, (200, 80, 20))
        text(im, (400, 568), "はじめまで戻ると、どちらへ直せばよいかが分かる", 28)
    movie(s, "ch07/B1_前へ計算して後ろへ戻る.gif", 24, step, draw, ms=160, only=only)


def fix(only):
    """データ同化入門：温度計の読みで、棒全体の計算を直す"""
    s = scene((800, 500), (4.5, 0, .75), (-.22, -1, .42), 10.6); n = 48; ps = [9 * (i + .42) / 5.84 for i in range(6)]; bar = rod(0, n, r=.62); xs = (np.arange(n) + .5) / n * 9
    F, A, K = np.array([20, 26, 35, 40, 31, 20.]), np.array([20, 26.5, 37, 44, 32.5, 20]), [0, .1, .4, .8, .3, 0]
    pole = Part("primitive_cylinder_add", (.12, .55, .34), smooth=True, radius=.1, depth=1.7, location=(ps[3], 0, 1.45)); bulb = Part("primitive_uv_sphere_add", (.12, .55, .34), smooth=True, radius=.24, location=(ps[3], -.1, .66))
    ball = {i: Part("primitive_uv_sphere_add", (.92, .42, .1), smooth=True, radius=.13 + .2 * K[i], location=(0, 0, 0)) for i in (1, 2, 4)}
    def step(t, i):
        q = ease((t - .62) / .2); T = np.interp(xs, ps, F + (A - F) * q)
        for p, v in zip(bar, T): p.color(turbo((v - 15) / 35), .12)
        up = 2.6 * (1 - ease((t - .12) / .14)) + 30 * (t < .15); pole.move(lambda X: X + [0, 0, up]); bulb.move(lambda X: X + [0, 0, up]); w = ease((t - .36) / .24)
        for i, b in ball.items(): b.move(lambda X: X * (.35 < t < .64) + [ps[3] + (ps[i] - ps[3]) * w, -.2 if .35 < t < .64 else 30, .85 + 1.1 * math.sin(math.pi * w)])
    def draw(im, t, px):
        done = t > .72; msg = "計算した温度" if t < .14 else "温度計は 45 ℃。計算より 5 ℃ 高い" if t < .36 else "5 ℃ の差を、ほかの位置にも反映する" if t < .64 else "棒全体の温度を直した"
        text(im, (400, 32), msg, 33); v = A if done else F
        for i in range(6): a = px((ps[i], 0, -.95)); text(im, (a[0], a[1] + 14), f"{v[i]:g}", 32, (30, 120, 70) if done else (30, 80, 160)); text(im, (a[0], a[1] + 56), f"位置 {i}", 23, (90, 90, 90))
        if t > .24: a = px((ps[3], 0, 2.3)); text(im, (a[0], a[1] - 22), "45 ℃", 32, (30, 120, 70))
    movie(s, "story/fix.gif", 26, step, draw, ms=130, last=9, colors=160, only=only)


def weather(only):
    """データ同化入門：天気予報の繰り返し。温度は説明用に作った値で、直し方は 1 点観測を 9 点に増やした最適内挿法"""
    s = scene((800, 640), (4.5, 3, .15), (-.35, -1, .95), 12.2); nx, ny = 15, 10; X, Y = np.meshgrid((np.arange(nx) + .5) * .6, (np.arange(ny) + .5) * .6); g = np.column_stack([X.ravel(), Y.ravel()])
    field = lambda c, a: 12 + a * np.exp(-((g[:, 0] - c[0])**2 + (g[:, 1] - c[1])**2) / 2 / 1.5**2) - .5 * (g[:, 1] - 3)
    true, fore = field((4.6, 3.3), 12), field((3.1, 2.5), 9); st = np.array([[1.2, 1.2], [1.5, 4.4], [3.2, 3.2], [4.4, 1.3], [4.8, 4.6], [5.3, 3.0], [6.6, 1.8], [7.0, 4.4], [8.2, 3.0]])
    d2 = lambda a, b: ((a[:, None] - b[None])**2).sum(2); C = lambda a, b: 9 * np.exp(-d2(a, b) / 2 / 1.2**2); k = d2(st, g).argmin(1); st = g[k]
    ana = fore + C(g, st) @ np.linalg.solve(C(st, st) + .09 * np.eye(len(st)), true[k] - fore[k]); print("地図全体のずれ", np.sqrt(np.mean((fore - true)**2)).round(2), "→", np.sqrt(np.mean((ana - true)**2)).round(2))
    def shift(T, dx): return np.array([np.interp((np.arange(nx) + .5) * .6 - dx, (np.arange(nx) + .5) * .6, r) for r in T.reshape(ny, nx)]).ravel()
    tile = [Part("primitive_cube_add", (.5, .5, .5), size=.57, location=(x, y, 0), bevel=.02) for x, y in g]
    pole = [Part("primitive_cylinder_add", (.95, .95, .95), radius=.05, depth=1.1, location=(x, y, .9)) for x, y in st]; top = [Part("primitive_uv_sphere_add", tuple(turbo((true[i] - 5) / 20)), smooth=True, radius=.24, location=(x, y, 1.55)) for i, (x, y) in zip(k, st)]
    def step(t, i):
        T = fore + (ana - fore) * ease((t - .42) / .16)
        if t > .66: T = shift(ana, 2.2 * ease((t - .7) / .26))
        for p, v in zip(tile, T): p.color(turbo((v - 5) / 20), .1); p.move(lambda X: X * [1, 1, .35 + (v - 5) / 20])
        h = ease((t - .16) / .12) * (1 - ease((t - .62) / .08))
        for p in pole + top: p.move(lambda X: X + [0, 0, -40 * (h < .02) - 1.6 * (1 - h)])
    def draw(im, t, px):
        text(im, (400, 34), "① 前回の予報で、今の気温を見積もる" if t < .18 else "② 観測所の気温と比べる" if t < .42 else "③ 観測を使って、今の気温を直す" if t < .68 else "④ 直した気温から、次の予報を計算する", 33)
        for x in range(240): ImageDraw.Draw(im).line([280 + x, 588, 280 + x, 608], fill=tuple(int(255 * c) for c in turbo(x / 239)))
        text(im, (268, 598), "低い", 25, anchor="rm"); text(im, (532, 598), "気温が高い", 25, anchor="lm")
        if .28 < t < .6: a = px((st[7][0], st[7][1], 1.8)); text(im, (a[0], a[1] - 28), "観測所", 27, (60, 60, 60))
    movie(s, "story/weather.gif", 20, step, draw, ms=210, last=5, colors=48, only=only)


if __name__ == "__main__":
    a = sys.argv[1:]; n = int(a[1]) if len(a) > 1 else None
    for f in ([globals()[a[0]]] if a else [burner, adjoint, fix, weather]): f(n)
