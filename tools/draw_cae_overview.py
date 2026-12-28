"""Generate the six illustrative SVGs for the CAE textbook home page."""

from pathlib import Path
from math import sin, cos, pi, exp, sqrt, atan2
from matplotlib.colors import LinearSegmentedColormap, to_hex, to_rgb

out = Path(__file__).resolve().parents[1] / "web/assets/cae"
out.mkdir(exist_ok=True)
navy = "#243f66"
palette = LinearSegmentedColormap.from_list(
    "fields",
    [
        "#243eaa",
        "#0077dc",
        "#04b5cc",
        "#22c6a3",
        "#a6d956",
        "#ffe052",
        "#ff862c",
        "#dc2d36",
    ],
)
items = []


def color(t, s=1):
    return to_hex([v * s for v in palette(min(1.0, max(0.0, float(t))))[:3]])


def points(p):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in p)


def poly(p, c, edge=None, w=0.55):
    items.append(
        f'<polygon points="{points(p)}" fill="{c}" stroke="{edge or c}" stroke-width="{w}"/>'
    )


def line(p, c=navy, w=1.5, dash=""):
    items.append(
        f'<polyline points="{points(p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>'
    )


def arrow(a, b, c=navy, w=2.5):
    line([a, b], c, w)
    t = atan2(b[1] - a[1], b[0] - a[0])
    poly(
        [b]
        + [
            (b[0] - w * 4 * cos(t + i), b[1] - w * 4 * sin(t + i))
            for i in [-0.46, 0.46]
        ],
        c,
    )


def save(name):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 170" stroke-linejoin="round" stroke-linecap="round">'
        + "".join(items)
        + "</svg>"
    )
    (out / (name + ".svg")).write_text(svg, encoding="utf8")
    items.clear()


# Plate in tension. Map concentric quadrilateral rings to the rectangle.
def plate(a, r):
    u, v = cos(a), sin(a)
    d = 1 / max(abs(u) / 110, abs(v) / 54)
    k = 23 + (d - 23) * r
    return 160 + k * (u + 0.31 * v), 80 + k * (0.86 * v - 0.18 * u)


n = 64
for i in range(n):
    a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n
    for r in [0, 1]:
        l, h = plate(a, r), plate(b, r)
        if (h[0] - l[0]) * (1 - 2 * r) > 0:
            poly(
                [l, h, (h[0], h[1] + 13), (l[0], l[1] + 13)],
                color(0.10 if r else 0.36, 0.65),
                navy,
                0.45,
            )
for j in range(10):
    r = (j / 10) ** 1.45
    s = ((j + 1) / 10) ** 1.45
    for i in range(n):
        a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n
        t = (
            0.14
            + 1.04 * sin((a + b) / 2) ** 4 * exp(-3.2 * r)
            - 0.12 * cos(a) ** 2 * exp(-5 * r)
        )
        p = [plate(a, r), plate(b, r), plate(b, s), plate(a, s)]
        poly(p, color(t), navy, 0.4)
arrow((44, 98), (9, 104))
arrow((276, 60), (311, 54))
save("stress")


# Isometric fin array
def iso(x, y, z):
    return 154 + x * 0.96 - y * 0.68, 115 + x * 0.25 + y * 0.39 - z


def block(x, y, z, w, d, h, level):
    for j in range(h):
        for edge, shade in [
            ([(x, y + d), (x + w, y + d)], 0.92),
            ([(x + w, y + d), (x + w, y)], 0.77),
        ]:
            poly(
                [iso(*a, z + j) for a in edge]
                + [iso(*a, z + j + 1) for a in edge[::-1]],
                color(level(j), shade),
            )
    poly(
        [iso(a, b, z + h) for a, b in [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]],
        color(level(h)),
    )


block(-89, -49, 0, 178, 98, 13, lambda j: 0.98 - 0.008 * j)
for x in range(-84, 85, 21):
    block(x, -45, 13, 8, 90, 62, lambda j: 0.87 - 0.66 * j / 62 - 0.14 * abs(x) / 84)
save("heat")


# Bonded layers and dashed original outline
def beam(x, y, z):
    return 46 + 213 * x + 30 * y, 108 - 64 * x * x - 17 * y - z


for z in [-19, 19]:
    line([(46, 108 - z), (259, 108 - z), (289, 91 - z)], "#8396ad", 1.5, "5 5")
line([(259, 89), (259, 127)], "#8396ad", 1.5, "5 5")
for i in range(32):
    x = i / 32
    u = (i + 1) / 32
    for j in range(4):
        z = -19 + 9.5 * j
        poly(
            [beam(x, 0, z), beam(u, 0, z), beam(u, 0, z + 9.5), beam(x, 0, z + 9.5)],
            color([0.06, 0.19, 0.72, 0.94][j]),
            navy,
            0.45,
        )
    for j in range(4):
        y = j / 4
        poly(
            [
                beam(x, y, 19),
                beam(u, y, 19),
                beam(u, y + 0.25, 19),
                beam(x, y + 0.25, 19),
            ],
            color(0.89),
            navy,
            0.45,
        )
for j in range(4):
    z = -19 + j * 9.5
    poly(
        [beam(1, 0, z), beam(1, 1, z), beam(1, 1, z + 9.5), beam(1, 0, z + 9.5)],
        color([0.06, 0.19, 0.72, 0.94][j], 0.76),
        navy,
    )
poly([(46, 67), (76, 50), (76, 73), (46, 90)], "#637e9f")
poly([(25, 77), (46, 67), (46, 143), (25, 153)], navy)
poly([(25, 77), (46, 67), (76, 50), (55, 60)], "#899fb5")
arrow((280, 88), (280, 59))
save("warp")
# Streamlines around an airfoil
for j in range(-10, 11):
    if not j:
        continue

    def flow(x):
        y = 7 * j
        lift = (
            (39 if j < 0 else 13)
            * exp(-(((x - 118) / (63 if x < 118 else 94)) ** 2))
            * exp(-abs(y) / 43)
        )
        return (x, 89 + y + (-1 if j < 0 else 1) * lift)

    for i in range(30):
        x = i * 10 + 10
        c = color(
            0.13
            + (0.87 if j < 0 else 0.28)
            * exp(-(((x - 111) / 78) ** 2) - ((j + 2) / 4.8) ** 2)
        )
        line([flow(x + a) for a in range(11)], c, 2.15)
        if (i == 4 or i == 25) and abs(j) % 3 == 1:
            arrow(flow(x), flow(x + 8), c, 1.75)


def wing(u, s):
    return 65 + 191 * u, 89 + 7 * u - 10 * sin(pi * u) + s * 40 * sqrt(u) * (1 - u)


poly(
    [wing(i / 100, -1) for i in range(101)]
    + [wing(i / 100, 1) for i in reversed(range(101))],
    navy,
    navy,
)
line([wing(i / 100, -0.7) for i in range(2, 91)], "#8cb9e1", 1)
save("flow")

# Thin-walled crash absorber, folded at the wall end
poly([(35, 22), (49, 16), (49, 141), (35, 150)], "#829ab8")
poly([(23, 22), (35, 22), (35, 150), (23, 150)], navy)
for i in range(10):
    line([(24, 34 + 12 * i), (34, 24 + 12 * i)], "#a6bdd2", 1)


def tube(i, a):
    r = 36 + (8 * cos(i * pi / 2) if i < 12 else 0)
    return 59 + 9 * i + r * 0.30 * cos(a), 86 + r * sin(a)


for i in reversed(range(22)):
    for j in range(16):
        a = pi / 2 + j * pi / 16
        b = a + pi / 16
        poly(
            [tube(i, a), tube(i + 1, a), tube(i + 1, b), tube(i, b)],
            color(
                0.11 + 0.89 * exp(-i / 10) * (0.63 + 0.37 * abs(cos(i * pi / 2))),
                0.85 + 0.15 * sin(j * pi / 16),
            ),
            navy,
            0.4,
        )
poly([tube(22, i * pi / 24) for i in range(48)], "#163362", "#4384bf", 3)
for x in (286, 309):
    arrow((x, 86), (x - 18, 86), navy, 3.6)
save("impact")

# Solenoid and closed magnetic field lines
for j in range(1, 8):
    x = 62 - 6 * j
    y = 36 + 6 * j
    a, b = 104 - 5 * j, 216 + 5 * j
    items.append(
        f'<path d="M {a} 85 C {x - 18} 85 {x - 22} {85 - y} 160 {85 - y} S {342 - x} 85 {b} 85 Z" fill="none" stroke="{color(0.10 + 0.055 * j)}" stroke-width="1.7"/>'
    )
    items.append(
        f'<path d="M {a} 85 C {x - 18} 85 {x - 22} {85 + y} 160 {85 + y} S {342 - x} 85 {b} 85 Z" fill="none" stroke="{color(0.10 + 0.055 * j)}" stroke-width="1.7"/>'
    )
for i in range(9):
    x = 104 + i * 14
    items.append(
        f'<ellipse cx="{x}" cy="85" rx="10" ry="31" fill="none" stroke="#984512" stroke-width="7"/>'
    )
poly([(103, 63), (216, 63), (216, 107), (103, 107)], navy)
for y in range(69, 104, 8):
    arrow((82, y), (243, y), color(0.97 - 0.026 * abs(y - 85)), 2.25)
for i in range(9):
    x = 104 + i * 14
    for c, w in [("#b86528", 8), ("#ffba5c", 4)]:
        items.append(
            f'<path d="M {x} 54 C {x - 15} 54 {x - 15} 116 {x} 116" stroke="{c}" stroke-width="{w}" fill="none"/>'
        )
arrow((178, 25), (158, 25), navy, 2)
arrow((178, 145), (158, 145), navy, 2)
save("magnet")
