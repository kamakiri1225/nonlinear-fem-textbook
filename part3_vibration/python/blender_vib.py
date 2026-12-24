"""説明のためのアニメ（模式図）を Blender で作る。計算結果の図ではない。
pip install bpy pillow のあと  python blender_vib.py [isolate|damper|hammer|chatter] [確認したいコマ]"""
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


def spring(x, y, z0, z1, r=.12, n=5, w=.035, color=(.35, .37, .42)):
    """らせんのばね。z0〜z1 の長さは move で変えられる"""
    p = Part("primitive_uv_sphere_add", color, radius=.01); o = p.o; T, m, V, F = 90, 8, [], []
    for i in range(T + 1):
        a = 2 * math.pi * n * i / T; c = np.array([math.cos(a), math.sin(a), 0])
        for j in range(m): b = 2 * math.pi * j / m; q = c * (r + w * math.cos(b)); V.append((x + q[0], y + q[1], i / T + 0 * z0 + (w * math.sin(b)) / (z1 - z0)))
    for i in range(T):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
    me = bpy.data.meshes.new("s"); me.from_pydata(V, [], F); me.materials.append(p.m); o.data = me; p.X = np.array(V)
    for f in me.polygons: f.use_smooth = True
    p.set = lambda a, b: p.move(lambda X: np.column_stack([X[:, :2], a + X[:, 2] * (b - a)])); p.set(z0, z1); return p


def isolate(only):
    """第1章：床の揺れと、ばねの柔らかさ。揺れの大きさは伝わる割合の式（減衰比 10 %）"""
    s = scene((800, 520), (0, 0, 1.0), (.3, -1, .38), 8.6); floor = box((-4.1, 4.1, -.9, .9, -.35, 0), (.55, .57, .62), bevel=.03); M = []
    for x, r in ((-2.55, .35), (0, 1.0), (2.55, 3.0)):
        H = (1 + .2j * r) / (1 - r * r + .2j * r); M.append((x, H, box((x - .75, x + .75, -.55, .55, .95, 1.75), (.31, .55, .83) if abs(H) < 1 else ((.92, .40, .20) if abs(H) > 3 else (.93, .72, .30)), bevel=.06), [spring(x + a, b, 0, .95, w=.05 if r < .5 else .035 if r < 2 else .022) for a in (-.5, .5) for b in (-.35, .35)]))
    A = .085
    def step(t, i):
        e = np.exp(2j * math.pi * i / 12); y = (A * e).imag; floor.move(lambda X: X + [0, 0, y])
        for x, H, m, sp in M:
            q = (A * H * e).imag; m.move(lambda X: X + [0, 0, q]); [k.set(y, .95 + q) for k in sp]
    def draw(im, t, px):
        text(im, (400, 28), "床の揺れは、ばねで大きくも小さくもなる（模式図）", 30)
        for (x, H, *_), a, b in zip(M, ("硬いばね", "共振", "柔らかいばね"), ("床とほぼ同じ", "約 5 倍", "約 1/7")): u = px((x, 0, 0))[0]; text(im, (u, 445), a, 32); text(im, (u, 490), b, 30, (178, 34, 34))
    movie(s, "ch01/B1_床の揺れとばね.gif", 12, step, draw, last=.5, ms=90, only=only)


def damper(only):
    """第2章：動吸振器。1 次の共振で揺らしたときの、上の床の揺れの比（計算値 1045 と 65 µm/N）に合わせる"""
    s = scene((800, 660), (0, 0, 1.45), (.3, -1, .32), 7.4); shape = (.445, .802, 1.); B = []
    for x, A in ((-1.75, .62), (1.75, .62 * 62 / 1045)):
        fl = [box((x - .95, x + .95, -.6, .6, z, z + .13), (.62, .68, .76), bevel=.02) for z in (1.0, 2.13, 3.26)]; co = [box((x + a - .04, x + a + .04, b - .13, b + .13, 0, 3.3), (.38, .42, .50), cuts=30) for a in (-.88, .88) for b in (-.43, .43)]; B.append((x, A, fl, co))
    box((-3.3, 3.3, -1, 1, -.2, 0), (.45, .45, .48), bevel=.02); mass = box((1.35, 2.15, -.35, .35, 3.52, 3.87), (.90, .35, .20), bevel=.05); rail = box((.95, 2.55, -.12, .12, 3.41, 3.49), (.3, .3, .33))
    hz = np.array([0, 1.06, 2.19, 3.32]); prof = lambda z: np.interp(z, hz, [0, *shape])
    def step(t, i):
        th = 2 * math.pi * i / 12
        for x, A, fl, co in B:
            q = A * math.sin(th); [f.move(lambda X, u=u: X + [q * u, 0, 0]) for f, u in zip(fl, shape)]
            for c in co:
                def g(X):
                    z = np.clip(X[:, 2], 0, 3.3); k = np.clip(np.searchsorted(hz, z) - 1, 0, 2); a, b = hz[k], hz[k + 1]; r = (z - a) / (b - a); u = np.r_[0, shape]; return X + np.column_stack([q * (u[k] + (u[k + 1] - u[k]) * (3 * r**2 - 2 * r**3)), 0 * z, 0 * z])
                c.move(g)
        mass.move(lambda X: X + [.36 * math.sin(th - math.pi / 2), 0, 0]); rail.move(lambda X: X + [B[1][1] * math.sin(th), 0, 0])
    def draw(im, t, px):
        text(im, (400, 28), "小さいおもりが、揺れを引き受ける（模式図）", 32); u = [px((x, 0, 0))[0] for x in (-1.75, 1.75)]
        text(im, (u[0], 588), "そのまま", 32); text(im, (u[1], 588), "動吸振器つき", 32, (178, 60, 30)); text(im, (400, 632), "同じ力で、共振する速さで揺らした場合", 24)
    movie(s, "ch02/B1_動吸振器.gif", 12, step, draw, last=.5, ms=100, colors=48, only=only)


def hammer(only):
    """第4章：打撃試験。たたいたあと、板がいくつもの形の足し算で揺れる"""
    s = scene((800, 560), (0, 0, .55), (-.45, -1, .75), 6.4); pl = box((-1.8, 1.8, -1.2, 1.2, -.05, .05), (.60, .67, .76), cuts=24); acc = Part("primitive_cylinder_add", (.90, .45, .12), radius=.13, depth=.2, location=(-1.6, -1.0, .15), vertices=32)
    for x in (-1.5, 1.5):
        for y in (-1, 1): Part("primitive_cylinder_add", (.72, .72, .74), radius=.012, depth=1.7, location=(x, y, .85))
    head = Part("primitive_cylinder_add", (.25, .27, .30), radius=.16, depth=.55, location=(0, 0, .28), vertices=32); grip = Part("primitive_cylinder_add", (.62, .42, .25), radius=.06, depth=1.7, location=(.95, 0, .42), rotation=(0, math.pi / 2, 0), vertices=24); hx, hy = .75, .45
    c = lambda x, y: ((x / 1.8) * (y / 1.2), (x / 1.8)**2 * 1.5 - .5, (y / 1.2)**2 * 1.5 - .5)
    def field(x, y, k): d = math.exp(-.09 * k); a = c(hx, hy); b = c(x, y); return -.32 * d * (1.6 * a[0] * b[0] * math.sin(1.05 * k) - .8 * a[1] * b[1] * math.sin(1.7 * k) * 1.2 - .7 * a[2] * b[2] * math.sin(2.45 * k))
    def step(t, i):
        k = max(i - 4, 0); pl.move(lambda X: X + np.column_stack([0 * X[:, 0], 0 * X[:, 0], field(X[:, 0], X[:, 1], k)])); acc.move(lambda X: X + [0, 0, field(-1.6, -1.0, k)])
        h = .9 * (abs(i - 4) / 4)**.8 if i < 9 else .9; [p.move(lambda X: X + [hx, hy, h + .05]) for p in (head, grip)]
    def draw(im, t, px):
        text(im, (400, 28), "打撃試験：たたいて、揺れを測る（模式図）", 32); a = px((-1.6, -1.0, .25)); text(im, (112, 330), "加速度計", 28, (190, 80, 10)); arrow(im, (128, 350), (a[0] - 8, a[1] - 12), (190, 80, 10)); text(im, (700, 196), "ハンマー", 28); text(im, (700, 232), "力も測る", 26)
        text(im, (400, 530), "つるして、まわりから支えない。揺れは大きく描いた", 26)
    movie(s, "ch04/B1_打撃試験.gif", 20, step, draw, last=.5, ms=100, only=only)


def chatter(only):
    """第6章：前の刃が残した波と、今の刃の波のずれ"""
    s = scene((800, 700), (0, 0, -.1), (.12, -1, .30), 8.4); W = []; A, lam, sp_ = .20, 1.75, 2 * math.pi / 1.75
    for zc, ph in ((1.95, 0.), (-1.55, math.pi / 2)):
        w = box((-4, 4, -.6, .6, zc - 1.1, zc), (.62, .72, .84), cuts=0); bpy.context.view_layer.objects.active = w.o; N = 160; V, F = [], []
        for i in range(N + 1):
            x = -4 + 8 * i / N; V += [(x, -.6, 0), (x, -.6, 1), (x, .6, 0), (x, .6, 1)]
        for i in range(N): a = 4 * i; F += [(a, a + 4, a + 5, a + 1), (a + 1, a + 5, a + 7, a + 3), (a + 2, a + 3, a + 7, a + 6)]
        me = bpy.data.meshes.new("w"); me.from_pydata(V, [], F); me.materials.append(w.m); w.o.data = me; w.X = np.array(V)
        tool = Part("primitive_cone_add", (.92, .62, .12), radius1=.02, radius2=.42, depth=1.0, location=(0, 0, .5), vertices=4, rotation=(0, 0, math.pi / 4)); W.append((zc, ph, w, tool))
    h0 = .42
    def step(t, i):
        xt = -3.3 + 6.6 * t
        for zc, ph, w, tool in W:
            old = lambda x: zc + A * np.sin(sp_ * x); new = lambda x: zc - h0 + A * np.sin(sp_ * x + ph)
            def g(X): x = X[:, 0]; top = np.where(x < xt, new(x), old(x)); return np.column_stack([x, X[:, 1], (zc - 1.15) * (1 - X[:, 2]) + top * X[:, 2]])
            w.move(g); z = float(new(xt)); tool.move(lambda X: X + [xt + .03, -.1, z])
    def draw(im, t, px):
        text(im, (400, 28), "びびりの元は、前の波とのずれ（模式図）", 32); xt = -3.3 + 6.6 * t; d = ImageDraw.Draw(im)
        for zc, ph, *_ in W:
            x = np.linspace(-4, 4, 200); q = [px((a, -.6, zc + A * math.sin(sp_ * a))) for a in x if a < xt]
            for k in range(0, len(q) - 2, 4): d.line([*q[k], *q[k + 2]], fill=(120, 120, 125), width=3)
            o, n = zc + A * math.sin(sp_ * xt), zc - h0 + A * math.sin(sp_ * xt + ph); a, b = px((xt, -.6, o)), px((xt, -.6, n)); d.line([*a, *b], fill=(200, 30, 20), width=7)
        text(im, (400, 312), "ずれなし：赤い厚さは一定 → 力も一定", 28, (30, 80, 170)); text(im, (400, 640), "ずれあり：厚さが変わる → 力が揺れる", 28, (190, 30, 20)); text(im, (400, 678), "点線は、前の刃が残した波", 24, (90, 90, 95))
    movie(s, "ch06/B1_前の波とのずれ.gif", 18, step, draw, last=1, ms=130, only=only)


if __name__ == "__main__":
    a = sys.argv[1:]; n = int(a[1]) if len(a) > 1 else None
    for f in ([globals()[a[0]]] if a else [isolate, damper, hammer, chatter]): f(n)
