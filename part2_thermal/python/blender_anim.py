"""説明のためのアニメ（模式図）を Blender で作る。計算結果の図ではない。
pip install bpy pillow のあと  python blender_anim.py [heat3|bimetal|machine] [確認したいコマ]"""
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
        t = i / (frames - 1); step(t, i); s.render.filepath = str(tmp); bpy.ops.render.render(write_still=True)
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


def heat3(only):
    """第1章：熱が伝わる 3 つの形"""
    s = scene((800, 440), (0, 0, -.35), (.25, -1, .42), 9.4); rng = np.random.default_rng(1)
    # 伝導：並んだ粒。左が熱く、揺れがとなりへ伝わる
    ball = [(i, k, Part("primitive_uv_sphere_add", (0, 0, 1), smooth=True, radius=.17, location=(-4.15 + .46 * i, 0, -.7 + .46 * k))) for i in range(6) for k in range(4)]; ph = rng.uniform(0, 6.28, (6, 4, 2))
    # 対流：熱い板の上を空気の粒が通る
    box((-1.25, 1.35, -.6, .6, -1.0, -.7), turbo(.9), bevel=.04); air = [Part("primitive_uv_sphere_add", (0, 0, 1), smooth=True, radius=.11) for _ in range(15)]
    # 放射：離れた 2 枚の板と、進む波
    box((2.0, 2.2, -.7, .7, -.8, .8), turbo(.9), bevel=.03); cold = box((4.1, 4.3, -.7, .7, -.8, .8), turbo(.15), bevel=.03)
    wave = [Part("primitive_uv_sphere_add", (.95, .45, .1), smooth=True, radius=.05) for _ in range(3 * 16)]
    def step(t, i):
        for a, k, p in ball:
            T = .92 * math.exp(-(a / (.6 + 6 * t))**2) if a else .92; T = max(T, .12); p.color(turbo(T), .15)
            A = .10 * T; d = np.array([math.sin(2 * math.pi * 6 * t + ph[a, k, 0]) * A, 0, math.sin(2 * math.pi * 8 * t + ph[a, k, 1]) * A]); p.move(lambda X: X + d)
        for n, p in enumerate(air):
            x = (n / 15 + t) % 1; row = n % 3; T = .12 + .6 * x * (1 - row / 3.2); p.color(turbo(T), .15); c = np.array([-1.35 + 2.8 * x, -.1, -.5 + .33 * row + .75 * x * x * (1 - row / 5)]); p.move(lambda X: X + c)
        for n, p in enumerate(wave):
            j, m = divmod(n, 16); x = m / 15; c = np.array([2.3 + 1.7 * x, 0, -.45 + .45 * j + .10 * math.sin(2 * math.pi * (3 * x - 3 * t))]); p.move(lambda X: X + c)
        cold.color(turbo(.15 + .2 * t), .1)
    def draw(im, t, px):
        text(im, (400, 28), "熱が伝わる 3 つの形（模式図）", 32)
        for x, a, b in ((-2.99, "伝導", "揺れがとなりへ"), (.05, "対流", "空気が運び去る"), (3.15, "放射", "光として届く")):
            u = px((x, 0, -1.0))[0]; text(im, (u, 348), a, 36, (178, 34, 34)); text(im, (u, 398), b, 28)
    movie(s, "ch01/B1_熱が伝わる3つの形.gif", 16, step, draw, last=.5, ms=100, only=only)


def bimetal(only):
    """第5章：伸びのちがう 2 枚を貼ると反る。伸びと反りは大きく描いている"""
    s = scene((800, 660), (5.0, 0, 1.0), (-.25, -1, .5), 12.6); L, h, ex = 9., .32, 1.
    al, st = (box((0, L, -.9, .9, z, z + h), (0, 0, 1), cuts=0) for z in (2.6, 3.35)); bonded = []
    B = -1.5                                                     # 貼り合わせた方を下へずらす
    for z in (-h, 0):
        p = box((0, L, -.9, .9, z, z + h), (0, 0, 1)); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.subdivide(number_cuts=31); bpy.ops.object.mode_set(mode="OBJECT"); p.X = np.array([v.co[:] for v in p.o.data.vertices]); bonded.append(p)
    box((-.45, 0, -1.2, 1.2, 2.3, 4.0), (.45, .45, .48)); box((-.45, 0, -1.2, 1.2, B - .75, B + .75), (.45, .45, .48)); eA, eS = .12, .06
    c_al, c_st = np.array([.98, .62, .28]), np.array([.45, .62, .86]); red = np.array([.86, .16, .08])
    def step(t, i):
        q = ease(t * 1.15); k = .036 * q
        for p, e, c in ((al, eA, c_al), (st, eS, c_st)):
            p.color(c, .25 * q); p.move(lambda X: X * [1 + e * q, 1, 1])
        for p, c in zip(bonded, (c_al, c_st)):
            p.color(c, .25 * q); em = (eA + eS) / 2 * q
            def f(X):
                x = X[:, 0] * (1 + em); a = k * x; r = 1 / k if k > 1e-6 else 0
                return X + [0, 0, B] if k < 1e-6 else np.column_stack([r * np.sin(a) - X[:, 2] * np.sin(a), X[:, 1], r * (1 - np.cos(a)) + X[:, 2] * np.cos(a) + B])
            p.move(f)
    def draw(im, t, px):
        q = ease(t * 1.15); text(im, (400, 28), "バイメタルが反るわけ（模式図）", 32)
        text(im, (24, 84), f"温度 {20 + 80 * q:.0f} ℃", 32, (178, 34, 34), "lm"); text(im, (776, 548), "貼り合わせると、反る", 28, anchor="rm"); text(im, (270, 84), "別々なら、アルミの方が長く伸びる", 28, anchor="lm")
        text(im, (400, 598), "青＝鋼（上）　オレンジ＝アルミ（下）", 28); text(im, (400, 638), "伸びと反りは大きく描いた", 26)
    movie(s, "ch05/B1_バイメタルが反るわけ.gif", 16, step, draw, only=only)


def machine(only):
    """第7章：主軸の発熱で刃先がずれる。動く量は 7.3 節の部品ごとの寄与（定常）を 5000 倍したもの"""
    s = scene((800, 760), (.5, .3, .79), (-1, -1.15, .62), 2.25); G = (.80, .82, .85); K = 5000e-6
    box((0, 1, 0, .8, 0, .3), (.55, .58, .62), bevel=.02); box((.12, .88, .06, .46, .3, .34), (.70, .72, .75), bevel=.01); box((.36, .64, .17, .43, .34, .42), (.95, .78, .35), bevel=.008)
    col = box((.3, .7, .5, .8, .3, 1.5), G, bevel=.02, cuts=6); head = box((.35, .65, .15, .5, .95, 1.25), G, bevel=.02, cuts=6); mot = Part("primitive_cylinder_add", (.35, .38, .42), radius=.08, depth=.2, location=(.5, .3, 1.35), vertices=48, bevel=.01)
    cyl = lambda r, z0, z1, c, a=1.: Part("primitive_cylinder_add", c, radius=r, depth=z1 - z0, location=(.5, .3, (z0 + z1) / 2), vertices=48, cuts=0, alpha=a)
    sp = [cyl(.095, .80, .95, G), cyl(.097, .84, .87, G), cyl(.097, .895, .925, G), cyl(.06, .70, .80, (.62, .65, .7))]; tool = [cyl(.028, .52, .70, (.35, .36, .4))]
    flute = [box((.5 + .022 * math.cos(a) - .008, .5 + .022 * math.cos(a) + .008, .3 + .022 * math.sin(a) - .008, .3 + .022 * math.sin(a) + .008, .52, .62), (.9, .9, .92)) for a in (0, 2.094, 4.189)]
    def disp(X, q):
        U = np.zeros_like(X); x, y, z = X.T; f = np.clip((.5 - y) / .2, 0, 1); d = np.clip((.95 - z) / .25, 0, 1); c = np.clip((z - .3) / .65, 0, 1.3); c = np.where(y < .5, 1., c)
        U[:, 1] = -4.2 * c - 13.7 * f - 2.8 * d; U[:, 2] = 16.6 * c - 4.9 * f - 31.6 * d; return X + U * K * q
    def step(t, i):
        q = ease(t * 1.1); hot = np.array(G) * (1 - q) + np.array([1., .30, .08]) * q; warm = np.array(G) * (1 - .55 * q) + np.array([1., .72, .30]) * .55 * q
        for p in (col, head, mot, *sp, *tool): p.move(lambda X: disp(X, q))
        a = i * .9; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); c = np.array([.5, .3, 0])
        dz = disp(np.array([[.5, .3, .70]]), q)[0] - [.5, .3, .70]
        for p in flute: p.move(lambda X: (X - c) @ R.T + c + dz)
        head.color(warm, .15 * q); sp[0].color(hot, .2 * q); sp[3].color(warm, .1 * q)
        for p in sp[1:3]: p.color(np.array([.45, .47, .5]) * (1 - q) + np.array([1., .12, .02]) * q, 1.2 * q)
    def draw(im, t, px):
        q = ease(t * 1.1); red = (200, 30, 20); text(im, (400, 28), "主軸が温まると、刃先がずれる（模式図）", 32)
        tip = np.array([[.5, .3, .52]]); o = np.array(px(tip[0])); n = np.array(px(disp(tip, q)[0])); d = ImageDraw.Draw(im); blue = (30, 80, 200)
        d.ellipse([*(o - 7), *(o + 7)], outline=blue, width=4); d.line([o[0] + 10, o[1] - 3, 596, o[1] - 34], fill=blue, width=3); text(im, (602, o[1] - 38), "はじめの刃先", 28, blue, "lm")
        if q > .2: arrow(im, o, n, red, 6)
        if q > .9: d.line([n[0] + 10, n[1] + 4, 596, n[1] + 44], fill=red, width=3); text(im, (602, n[1] + 48), "温まった後", 28, red, "lm")
        b = px((.6, .3, .9))
        if q > .05: text(im, (680, b[1] - 20), "軸受の摩擦", 28, red); text(im, (680, b[1] + 16), "で発熱", 28, red); arrow(im, (598, b[1]), (b[0] + 24, b[1] + 6), red)
        text(im, (400, 728), "コラムは上へ、主軸頭は前へ、主軸は下へ伸びる（5000 倍）", 26)
    movie(s, "ch07/B1_刃先がずれるしくみ.gif", 16, step, draw, only=only)


if __name__ == "__main__":
    a = sys.argv[1:]; n = int(a[1]) if len(a) > 1 else None
    for f in ([globals()[a[0]]] if a else [heat3, bimetal, machine]): f(n)
