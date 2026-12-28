"""Run from the book root on Windows with Meiryo, Pillow and NumPy. Generate the part 1 chapter 1 and 10 VTU files first."""

from PIL import Image, ImageDraw, ImageFont
import math, re, numpy as np, xml.etree.ElementTree as ET
from pathlib import Path
from functools import lru_cache

B = "#215682"
R = "#C54421"
G = "#00766E"
N = "#152F46"
P = "#D9EAF5"
F = "#FFE2C5"


@lru_cache(None)
def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/meiryob.ttc", 3 * n)


def xy(z):
    return tuple(round(3 * t) for t in z)


def start(h=240):
    global im, d
    im = Image.new("RGB", (2340, 3 * h), "#F5F9FC")
    d = ImageDraw.Draw(im)


def txt(x, y, s, c=N, n=18):
    assert d.textlength(s, font=font(n)) / 6 <= min(x, 780 - x) + 1, (k, s)
    d.text(xy((x, y)), s, c, font(n), "mm")


def line(*p, c=N, w=3):
    d.line(xy(p), c, 3 * w)


def box(x, y, a, b, f=P, c=B):
    d.rectangle(xy((x, y, a, b)), f, c, 6)


def dot(x, y, r=6, f=G, c=None):
    d.ellipse(xy((x - r, y - r, x + r, y + r)), f, c, 5)


def arrow(x, y, a, b, c=R):
    line(x, y, a, b, c=c)
    t = math.atan2(b - y, a - x)
    d.polygon(
        [xy((a, b))]
        + [
            xy((a - 13 * math.cos(t + i), b - 13 * math.sin(t + i)))
            for i in (-0.43, 0.43)
        ],
        c,
    )


def dim(x, a, y, s):
    line(x, y, a, y, c=B, w=1)
    for z in x, a:
        line(z, y - 6, z, y + 6, c=B, w=2)
    txt((x + a) / 2, y + 17, s, B, 16)


def wall(x, y=119):
    box(x - 16, y - 48, x, y + 48, B)
    for i in range(-40, 50, 12):
        line(x - 25, y + i + 7, x - 16, y + i, c=B, w=2)


def sup(x, y):
    d.polygon([xy((x, y)), xy((x - 15, y + 23)), xy((x + 15, y + 23))], B)
    line(x - 20, y + 27, x + 20, y + 27, c=B)


def grid(x, y, a, b, m, n):
    box(x, y, a, b)
    for i in range(1, m):
        line(x + i * (a - x) / m, y, x + i * (a - x) / m, b, c=B, w=1)
    for i in range(1, n):
        line(x, y + i * (b - y) / n, a, y + i * (b - y) / n, c=B, w=1)


def save(file):
    file.parent.mkdir(parents=True, exist_ok=True)
    im.resize((1560, im.height * 2 // 3), Image.Resampling.LANCZOS).save(file)


def shelf():
    if k == "1011":
        for i in range(13):
            x = 41 + 16 * i
            box(x, 72 + 7 * (i % 4), x + 14, 149, [G, B, "#DB8B36"][i % 3])
            line(x + 3, 135, x + 11, 135, c="white", w=2)
        box(31, 149, 261, 161, F, R)
        sup(45, 161)
        sup(247, 161)
        txt(146, 38, "15 kg")
        arrow(277, 125, 321, 125, G)
        box(347, 132, 737, 145, F, R)
        sup(347, 145)
        sup(737, 145)
        dim(347, 737, 194, "900 mm")
        txt(542, 26, "147.15 N ÷ 900 mm ≈ 0.1635 N/mm", R, 17)
        for x in range(352, 738, 38):
            arrow(x, 57, x, 125)
        arrow(542, 146, 542, 182, G)
        txt(593, 164, "δ ?", G)
        txt(145, 211, "200 × 15 mm", B, 16)
    elif k == "1012":
        grid(73, 99, 705, 156, 60, 3)
        sup(73, 156)
        sup(705, 156)
        for x in range(76, 706, 39):
            arrow(x, 52, x, 93)
        txt(390, 24, "p = 147.15 N / (900 × 200 mm²)", R)
        txt(390, 201, "60 × 12 × 3   =   2 160", B)
    else:
        for i in range(4 if k == "1021" else 3):
            x = 49 + 187 * i
            y = 124
            box(x, y, x + 138, y + 12)
            if i in (0, 3):
                sup(x, y + 12)
                sup(x + 138, y + 12)
            else:
                wall(x)
            if i == 1:
                wall(x + 151)
            if i == 3:
                sup(x + 69, y + 12)
            if k == "1021":
                for a in range(12, 139, 28):
                    arrow(x + a, 67, x + a, 119)
            else:
                arrow(x + (138 if i == 2 else 69), 55, x + (138 if i == 2 else 69), 118)
            txt(x + 69, 202, "900 mm" if k == "1021" else "500 mm", B, 16)
        txt(390, 26, "15 kg" if k == "1021" else "1 000 N", R)
        if k == "1022":
            txt(663, 119, "50 × 10 mm")


def mech():
    if k in ["1031", "1051", "6012", "6011", "601s1", "6013"]:
        wall(90)
        if k in ["6011", "601s1"]:
            for x, label in [(90, "100 N/mm"), (370, "50 N/mm")]:
                pts = [x, 120]
                for i in range(11):
                    pts.extend([x + 40 + i * 20, 120 + (-1) ** i * 22])
                line(*pts, x + 280, 120, c=B)
                txt(x + 140, 61, label)
        elif k == "6013":
            for y in (75, 145):
                box(90, y, 650, y + 19)
            box(650, 55, 663, 185, B)
            txt(362, 35, "ρ1 + ρ2 = const.")
        else:
            box(90, 80, 370, 160)
            box(370, 100 if k != "6012" else 80, 650, 140 if k != "6012" else 160)
            for x, t in zip(
                [230, 510],
                {"1031": ["10 × 10 mm", "5 × 5 mm"], "1051": ["20 mm²", "10 mm²"]}.get(
                    k, ["", ""]
                ),
            ):
                txt(x, 51, t)
                dim(x - 140, x + 140, 183, "200 mm" if k == "6012" else "50 mm")
            if k == "6012":
                arrow(370, 120, 449, 120)
        dot(370, 120)
        arrow(664, 120, 755, 120)
        txt(
            712,
            86,
            {"1031": "2500 N", "1051": "1000 N", "6012": "1000 N", "6013": "F"}.get(
                k, "100 N"
            ),
            R,
            16,
        )
    elif k == "1041":
        for i in range(3):
            x = 30 + i * 253
            box(x, 86, x + 210, 86 + [19, 16, 16][i])
            txt(x + 105, 55, ["18 mm", "15 + 20 mm", "15 + 40 mm"][i])
            if i:
                for a in [x, x + 194]:
                    box(a, 102, a + 16, 102 + 21 * i, F, R)
            dim(x, x + 210, 178, "200 mm")
    elif k == "1042":
        for x in (199, 581):
            dot(x, 120, 73, P, B)
            dot(x, 120, 63, "white", B)
            if x > 300:
                box(x + 60, 115, x + 80, 125, "white", "white")
                txt(x + 127, 121, "0.3 mm", R, 15)
            arrow(x - 54, 44, x + 46, 44)
            txt(x, 119, "R 20")
            txt(x, 211, "t = 1 mm")
    elif k in ["1061", "4014", "4041", "1052"]:
        box(181, 51, 599, 189)
        if k == "1052":
            for y in [51, 189]:
                arrow(599, y, 709, y)
                txt(663, y + 22, "1025 N", R, 16)
                arrow(181, y, 123, y, B)
            for x in [181, 599]:
                arrow(x, 189, x, 226, B)
            txt(390, 119, "10 × 10 × 1 mm")
        else:
            dot(390, 120, 34, "white", B)
            txt(390, 120, "Ø10" if k == "1061" else "Ø20")
            for y in [62, 120, 178]:
                arrow(181, y, 72, y)
                arrow(599, y, 708, y)
            txt(
                390,
                25,
                {
                    "1061": "200 × 100 × 1 mm",
                    "4014": "100 × 50 × 8 mm",
                    "4041": "t = 2 mm",
                }[k],
            )
            dot(390, 84)
            dot(390, 156)
    elif k == "1063":
        box(250, 16, 530, 222, B)
        box(265, 31, 515, 207)
        for x in range(294, 510, 48):
            for y in range(57, 203, 41):
                dot(x, y, 8, "white", R)
                dot(x, y, 3, R)
        txt(122, 115, "0.01 MPa", R)
        txt(655, 115, "100 × 100 mm")
    else:
        box(260, 35, 283, 191)
        box(260, 169, 536, 191)
        box(392, 192, 532, 204, B) if k == "1081" else box(400, 192, 450, 204, B)
        y = 35 if k == "1081" else 98
        if k in ["1071", "1091"]:
            dot(271, y, 8, "white", B)
        if k == "1071":
            arrow(284, y, 435, y)
            txt(357, 63, "50 N", R)
        else:
            arrow(253, y, 106, y)
            txt(172, y - 19, "50 N", R)
        if k == "1101":
            line(283, 51, 491, 169, 283, 169, 283, 51, c=G, w=5)
        if k == "1081":
            grid(262, 145, 309, 191, 6, 6)
        dot(283, 169, 6, G)
        dim(260, 536, 211, "50 mm" if k in ["1081", "1101"] else "L")


def ring():
    heat = k.startswith("206")
    dot(284, 120, 107, P, B)
    if k == "4031":
        dot(284, 120, 79, F, R)
    dot(284, 120, 62, "white", B)
    if k != "4031":
        for t in np.arange(8) * math.pi / 4:
            arrow(
                284 + 26 * math.cos(t),
                120 + 26 * math.sin(t),
                284 + 59 * math.cos(t),
                120 + 59 * math.sin(t),
            )
    dot(284, 58)
    dot(284, 13)
    txt(
        551,
        71,
        {"1062": "r = 50 → 100 mm", "4031": "100 → 150 mm"}.get(
            k, "r = 50 → 80 mm" if heat else "r = 100 → 200 mm"
        ),
    )
    txt(
        551,
        123,
        {
            "1062": "100 MPa",
            "4031": "150.05 → 200.05 mm",
            "4026": "50 MPa × 4000 h",
            "4013": "p",
            "2061": "300 °C",
            "2062": "20 → 300 °C",
        }[k],
        R,
    )
    if k == "2062":
        txt(551, 172, "Δt = 0.5 s   /   120 s", B)


def thermal():
    if k in ["2011", "2031", "2032", "2041"]:
        box(274, 35, 506, 177, F, R)
        if k == "2011":
            box(448, 35, 506, 177)
            txt(357, 108, "150")
            txt(477, 108, "50")
        elif k == "2032":
            grid(274, 35, 506, 177, 20, 1)
        else:
            txt(390, 107, "800 °C" if k == "2041" else "100 °C", R)
        for y in (61, 108, 155):
            if k != "2032":
                arrow(*((164, y, 264, y) if k == "2011" else (264, y, 164, y)))
            arrow(516, y, 616, y)
        for x in (274, 390, 506):
            dot(x, 177)
        txt(91, 107, {"2032": "x = 0", "2041": "q"}.get(k, "20 °C"))
        txt(690, 107, {"2011": "0 °C", "2041": "q"}.get(k, "20 °C"))
        dim(
            274,
            506,
            199,
            {"2011": "200 mm", "2032": "20 mm", "2041": "10 mm"}.get(k, "40 mm"),
        )
    elif k == "2012":
        box(142, 108, 655, 136)
        box(117, 68, 142, 176, F, R)
        txt(78, 35, "100 °C", R)
        txt(391, 35, "20 °C", B)
        for x in range(174, 641, 64):
            arrow(x, 105, x, 63)
            arrow(x, 139, x, 169)
        dim(142, 655, 192, "300 mm")
        dot(655, 122)
    elif k.startswith("202"):
        for x in range(62, 368, 48):
            box(x, 49, x + 13, 147)
        box(52, 146, 375, 164)
        box(160, 164, 267, 176, F, R)
        arrow(214, 226, 214, 178)
        box(494, 28, 722, 185)
        a = 28 if k == "2021" else 80
        box(571, a, 645, 213 - a, F, R)
        txt(609, 209, "20 × " + ("60" if k == "2021" else "20") + " mm", R)
        txt(317, 200, "30 W", R)
    elif k.startswith("205"):
        for i, y in enumerate([67, 165]):
            if k == "2053" and i:
                break
            if k != "2052":
                wall(140, y)
            box(140, y - 12, 605, y + 12, F, R)
            if k == "2053":
                box(140, y + 12, 605, y + 36)
                txt(358, y, "Steel", R, 15)
                txt(358, y + 24, "Al", B, 15)
                dim(140, 605, 165, "100 mm   /   ΔT = 80 K")
            if k == "2051":
                if i:
                    wall(621, y)
                else:
                    arrow(605, y, 695, y, G)
                txt(365, y, "100 mm   /   ΔT = 80 K", N, 16)
            if k == "2052":
                sup(140, y + 12)
                sup(605, y + 12)
                line(650, y - 33, 650, y + 35, 744, y + 35, c=B, w=2)
                for j in range(60):
                    dot(650 + 70 * (j / 60) ** (1 + i), y + 30 - j, 2, R)
                txt(375, y, "200 × 20 mm", N, 16)


def machine():
    box(139, 174, 542, 200)
    box(155, 31, 217, 174)
    box(217, 45, 435, 83)
    box(381, 82, 413, 119, F, R)
    line(397, 119, 397, 142)
    if k.startswith(("303", "306")):
        box(323, 151, 481, 173)
    dot(397, 142)
    for x in (170, 236, 444, 511):
        box(x, 200, x + 14, 217, B)
    if k.startswith("207"):
        arrow(487, 99, 416, 99)
        txt(609, 69, "Q" if k == "2071" else "100 W × 8 h", R)
        txt(608, 153, "Δu ?", G)
        if k == "2072":
            txt(614, 26, "20 → 28 → 20 °C", B, 16)
    elif k.startswith("303"):
        arrow(482, 164, 617, 164)
        txt(603, 123, "F = −ma", R)
        txt(588, 43, "1929 kg" if k == "3034" else "10 modes")
        dot(403, 151)
    elif k.startswith("306"):
        for i in range(240):
            dot(280 + i, 150 + 5 * math.sin(i * 0.15), 2, B)
        arrow(584, 111, 445, 111)
        txt(592, 72, "x(t − T)")
        txt(587, 165, "x(t)", G)
    else:
        if k == "3052":
            arrow(398, 141, 512, 141)
            arrow(397, 141, 397, 213)
            arrow(397, 141, 334, 87)
        txt(608, 119, "1 N" if k == "3052" else "fn ?", G)


def vib():
    if k.startswith("302") and k != "3023":
        for x in [226, 442]:
            box(x, 43, x + 12, 212)
        for y in (43, 103, 163):
            box(199, y, 481, y + 13)
            dot(481, y + 6)
        box(178, 209, 507, 220, B)
        txt(101, 113, "9.42 kg")
        if k == "3022":
            arrow(490, 48, 619, 48)
            txt(644, 92, "1 N / 5–60 Hz", R)
            box(314, 10, 366, 27, F, R)
            line(340, 27, 340, 43)
        else:
            txt(610, 110, "300 × 200")
            txt(610, 143, "× 20 mm")
    elif k == "3013":
        box(215, 73, 565, 151)
        txt(390, 112, "20 kg")
        arrow(390, 14, 390, 69)
        txt(476, 33, "25 Hz", R)
        for x in range(230, 545, 94):
            box(x, 151, x + 35, 185, G)
        box(198, 185, 582, 198, B)
    elif k.startswith("304"):
        grid(241, 17, 539, 218, *((24, 16) if k == "3041" else (4, 3)))
        if k == "3042":
            for x in np.linspace(241, 539, 5):
                for y in np.linspace(17, 218, 4):
                    dot(x, y, 5, R)
            dot(241, 17, 8, G)
            txt(649, 95, "5 × 4", R)
        txt(117, 101, "300 × 200")
        txt(117, 135, "× 10 mm")
    elif k.startswith("307"):
        for x, t in [(60, "Kp"), (283, "Kv" if k == "3071" else "P / PI"), (510, "J")]:
            box(x, 63, x + 134, 125)
            txt(x + 67, 94, t)
            arrow(x + 135, 94, x + 204, 94)
        line(694, 94, 694, 186, 37, 186, 37, 94, c=G)
        arrow(37, 94, 58, 94, G)
        txt(390, 212, "J = 2.66 × 10⁻³ kg m²")
    elif k.startswith("308"):
        box(53, 85, 162, 158)
        box(162, 111, 701, 131)
        box(344, 86, 480, 157, G)
        txt(413, 121, "200 kg" if k == "3083" else "M", "white")
        for x in range(190, 692, 18):
            line(x, 131, x + 9, 111, c=B, w=1)
        dim(162, 701, 184, "Ø32 × 800 mm")
        if k != "3081":
            arrow(543, 61, 376, 61)
            txt(457, 28, "σ = 20 N" if k == "3082" else "−1000 N", R)
    else:
        wall(113)
        grid(113, 106, 650, 139, *((10, 2) if k == "1082" else (20, 1)))
        if k.startswith("301"):
            box(603, 78, 697, 166, F, R)
            txt(650, 121, "2 kg")
            dim(113, 603, 183, "200 mm")
            txt(
                390,
                45,
                {
                    "3011": "40 × 5 mm",
                    "3012": "5 mm   /   16.4 Hz",
                    "3014": "60 × 60 × 71 mm",
                }[k],
            )
        elif k == "3023":
            box(114, 99, 655, 149, "#F5F9FC", "#F5F9FC")
            line(113, 122, 650, 122, c=B)
            for x in np.linspace(113, 650, 11)[1:]:
                dot(x, 122, 8 if x < 650 else 5)
            dim(113, 650, 184, "1 m")
        else:
            x = 274 if k in ("3036", "3037") else (381 if k == "3038" else 650)
            if k == "3038":
                wall(666)
            if k == "4051":
                arrow(x, 201, x, 141)
            elif k in ("4052", "4053"):
                arrow(754, 122, 652, 122)
            elif k != "3031":
                arrow(x, 46, x, 102)
            if k in ("4052", "4053"):
                arrow(650, 47, 650, 103)
            if k == "4052":
                arrow(650, 90, 754, 90)
            if x == 274:
                dim(113, x, 155, "30 mm")
            dim(113, 650, 195, "30 mm" if k == "1082" else "100 mm")
            txt(
                411,
                25,
                {
                    "1053": "10 N",
                    "1082": "50 N",
                    "3031": "20 × 10 mm",
                    "3032": "±100 N",
                    "3033": "0.5 ms",
                    "3036": "100 N / 1 ms",
                    "3037": "1 N",
                    "3038": "0.5 ms",
                    "4051": "F",
                    "4052": "±F",
                    "4053": "F",
                }.get(k, ""),
                R,
            )


def nonlinear():
    if k in ("4011", "4054", "4023"):
        if k == "4023":
            box(90, 131, 690, 159)
            sup(115, 159)
            sup(665, 159)
            for x in [240, 540]:
                arrow(x, 55, x, 127)
            dim(240, 540, 183, "60 mm")
            txt(390, 30, "L = 120 mm")
        else:
            if k == "4054":
                wall(126, 154)
                wall(670, 154)
            else:
                sup(126, 154)
                sup(654, 154)
            arrow(390, 11, 390, 83)
            dim(126, 654, 196, "200 mm")
            if k == "4011":
                line(126, 154, 390, 87, 654, 154, c=B, w=9)
            else:
                for x in range(126, 655):
                    dot(x, 87 + 67 * ((x - 390) / 264) ** 2, 4, B)
            txt(535, 58, "h = 10 mm")
            dot(390, 87)
    elif k in ("4032", "4033", "4042"):
        box(126, 154, 654, 189, B)
        box(265, 72, 515, 154, F, R)
        if k == "4032":
            box(257, 41, 525, 153, "#F5F9FC", "#F5F9FC")
            dot(390, 96, 58, P, B)
            txt(390, 100, "R 50")
            dot(390, 154)
        if k == "4033":
            arrow(518, 100, 677, 100)
            txt(390, 114, "50 MPa", R)
        if k == "4042":
            box(265, 56, 515, 72, B)
            txt(390, 113, "50 × 50 × 20 mm")
        arrow(390, 4, 390, 37 if k == "4032" else 55)
        txt(
            390,
            211,
            {"4032": "p(x) ?", "4033": "20 × 10 / 40 × 10 mm", "4042": "Δh = 2 mm"}[k],
            G,
        )
    else:
        box(125, 65, 238, 178)
        arrow(240, 120, 318, 120)
        arrow(125, 120, 47, 120)
        if k == "4024":
            box(41, 46, 321, 193, "#F5F9FC", "#F5F9FC")
            box(125, 65, 238, 178)
            arrow(123, 49, 268, 49)
            line(125, 182, 238, 182, c=B, w=7)
        txt(182, 211, "1 mm" if k != "4012" else "250 MPa")
        line(415, 41, 415, 186, 709, 186)
        txt(731, 186, "t")
        txt(
            547,
            26,
            {
                "4012": "ε = ±0.6 %",
                "4021": "ε = 15 %",
                "4022": "ε = ±0.6 %",
                "4024": "γ = 1 %   /   60 s",
                "4025": "σ = 100 MPa   /   1000 h",
            }[k],
            R,
        )
        if k in ("4012", "4022"):
            line(415, 116, 478, 55, 588, 173, 700, 55, c=R)
        else:
            line(415, 185, 455 if k in ["4024", "4025"] else 696, 61, 699, 61, c=R)


def data():
    if k == "5043":
        box(88, 68, 295, 175)
        box(62, 68, 88, 175, F, R)
        dot(100, 90)
        dot(100, 152)
        txt(179, 38, "15 W")
        line(389, 36, 389, 183, 714, 183)
        line(389, 63, 552, 63, 552, 181, 708, 181, c=R)
        txt(552, 210, "300 s")
        return
    if k in ["5001", "5021", "5022", "5023", "5041"]:
        box(90, 99, 690, 141)
        for j in range(6):
            x = 90 + j * 120
            dot(x, 120, 10, G if j == 3 else B)
            txt(x, 170, str(j))
            if j == 3:
                arrow(x, 59, x, 104, G)
        txt(
            450,
            30,
            {
                "5001": "45 °C",
                "5022": "45 °C",
                "5023": "N = 2000",
                "5041": "N = 400",
            }.get(k, "σ = 2 °C"),
            G,
        )
        if k == "5001":
            txt(330, 68, "35 °C", B)
            txt(512, 68, "40 °C", B)
        return
    L = 1000 if k in ("5051", "5061") else 300
    grid(90, 100, 690, 145, 30 if L == 300 else 100, 1)
    if k in ("5002", "5042"):
        arrow(15, 123, 87, 123)
    if k in ("5031", "5032", "5071"):
        arrow(490, 44, 490, 95)
        txt(490, 23, "200 mm", R)
    for v in (
        [100, 260, 420, 580, 740, 900]
        if L == 1000
        else {
            "5032": [100, 250],
            "5002": [34, 124],
            "5071": [50, 150, 250],
            "5011": [50, 150, 250],
            "5042": [34, 124],
            "5081": [100],
        }.get(k, [])
    ):
        x = 90 + 600 * v / L
        dot(x, 122, 8)
        line(x, 113, x, 79, c=G)
        txt(x, 58, str(v), G)
    dim(90, 690, 180, str(L) + " mm")


def topo():
    wall(127)
    if k.startswith("602"):
        z = 55 if k == "6021" else 18
        d.polygon(
            [xy(a) for a in [(127, 65), (655, 120 - z), (655, 120 + z), (127, 175)]],
            P,
            B,
            6,
        )
        arrow(655, 9, 655, 116 - z)
        txt(562, 30, "1000 N", R)
        txt(176, 120, "h1")
        txt(607, 120, "h2")
        dim(127, 655, 191, "400 mm")
    else:
        grid(127, 32, 655, 208, 120, 40) if k == "6035" else grid(
            127, 32, 655, 208, 60, 20
        )
        arrow(656, 120, 656, 189)
        txt(707, 154, "1", R)
        if k in ["6033", "6034", "6035"]:
            dot(385, 119, 30, None, R)
        txt(
            390,
            15,
            {"6034": "60 × 20 → 120 × 40 → 180 × 60", "6035": "120 × 40"}.get(
                k, "60 × 20"
            ),
            B,
            15,
        )


def render():
    start()
    if k.startswith(("101", "102")):
        shelf()
    elif k in ["1062", "4013", "4026", "4031", "2061", "2062"]:
        ring()
    elif k.startswith(("207", "3034", "3035", "305", "306")):
        machine()
    elif k.startswith("3") or k in ["1053", "1082", "4051", "4052", "4053"]:
        vib()
    elif k.startswith(("6011", "6012", "6013", "601s", "1")) or k in ["4014", "4041"]:
        mech()
    elif k.startswith("2"):
        thermal()
    elif k.startswith("4"):
        nonlinear()
    elif k.startswith("5"):
        data()
    else:
        topo()


def result():
    r = ET.parse("part1_structure/results/ch01/shelf.vtu")
    X = np.fromstring(r.find(".//Points/DataArray").text, sep=" ").reshape(-1, 3)
    u = np.fromstring(r.find('.//DataArray[@Name="down"]').text, sep=" ")
    a = X[:, 2] == 15
    data = u[a][np.lexsort((X[a, 0], X[a, 1]))].reshape(13, 61)
    print(data[:, 30])
    start(370)
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            x = 90 + j * 10
            y = 40 + i * 9
            clr = tuple(
                round(b + (e - b) * v / 2.78)
                for b, e in zip((218, 238, 248), (12, 65, 124))
            )
            d.rectangle(xy((x - 5, y - 5, x + 5, y + 5)), clr)
    txt(390, 17, "x = 450 mm", B, 16)
    line(390, 34, 390, 155, c=R)
    for x, t in [(90, "0"), (690, "900 mm")]:
        txt(x, 173, t, B, 15)
    txt(38, 94, "200 mm", B, 14)
    for i in range(100):
        line(
            720,
            45 + i,
            738,
            45 + i,
            c=tuple(
                round(b + (e - b) * i / 99)
                for b, e in zip((218, 238, 248), (12, 65, 124))
            ),
            w=1,
        )
    txt(729, 27, "0", B, 14)
    txt(729, 158, "2.78 mm", B, 14)
    txt(390, 190, "FrontISTR   /   x = 450 mm", N)
    for tick in [2.73, 2.75, 2.77, 2.79]:
        y = 214 + (tick - 2.72) * 1400
        line(104, y, 678, y, c="#C9D8E3", w=1)
        txt(57, y, f"{tick:.2f}", B, 15)
    txt(49, 203, "δ (mm)", B, 15)
    for i, v in enumerate(data[:, 30]):
        x = 104 + i * 47.8
        y = 214 + (v - 2.72) * 1400
        if i:
            line(px, py, x, y, c=G)
        dot(x, y, 5)
        px, py = x, y
        if i % 6 == 0:
            txt(x, 343, ["0", "100", "200 mm"][i // 6], B, 16)
            txt(
                x if i == 6 else x + 42, y - 15 if i == 6 else y + 13, f"{v:.3f}", G, 15
            )


def chapters():
    for f in sorted(Path(".").glob("part*/docs/[0-9]*md")):
        key = f.parent.parent.name[4] + f.name[:2] + ("s" if "補足" in f.name else "")
        yield f, key


def bracket():
    import sys

    sys.path.insert(0, str(Path("part1_structure/python").resolve()))
    from lbox import lbox

    start(372)

    def color(t):
        t = np.clip(t / 0.14, 0, 1)
        return tuple(
            int(np.interp(t, [0, 0.45, 1], v))
            for v in [(30, 55, 255), (55, 181, 205), (121, 170, 65)]
        )

    for center, t in [(194, 5), (505, 6)]:
        r = ET.parse(
            next(Path("part1_structure/results/ch10").glob(f"10{t + 1}_*.vtu"))
        )
        X = np.fromstring(r.find(".//Points/DataArray").text, sep=" ").reshape(-1, 3)
        u = np.fromstring(r.find('.//DataArray[@Name="ux"]').text, sep=" ")
        x, _, g = lbox(t, t - 1, h=1.25, nt=4)
        assert np.allclose(X, x)
        val = u[g["rim"]] @ g["w"]
        print(t, val, u.max(), X[u.argmax()])
        a = X[:, 0] == 0
        ys, zs = [np.unique(X[a, i]) for i in (1, 2)]
        U = u[a][np.lexsort((X[a, 1], X[a, 2]))].reshape(len(zs), len(ys))
        for i, z in enumerate(zs[:-1]):
            for j, y in enumerate(ys[:-1]):
                d.rectangle(
                    xy(
                        (
                            center + 5 * y,
                            302 - 5 * zs[i + 1],
                            center + 5 * ys[j + 1],
                            302 - 5 * z,
                        )
                    ),
                    color(U[i : i + 2, j : j + 2].mean()),
                )
        dot(center, 152, 32.5, None, "white")
        dot(center, 152, 4, "white")
        txt(center, 26, f"PLA   {t} mm  +  {t - 1} mm")
        txt(center, 335, f"{val:.3f} mm", G, 21)
    txt(690, 24, "−ux (mm)", N, 16)
    for i in range(251):
        line(660, 302 - i, 683, 302 - i, c=color(i * 0.14 / 250), w=1)
    for v in [0, 0.05, 0.1, 0.14]:
        txt(719, 302 - 250 * v / 0.14, f"{v:.2f}", N, 16)
    save(Path("part1_structure/fig/ch10/face_frontistr.png"))


if __name__ == "__main__":
    for f, id in chapters():
        for k in re.findall(r"setup_(\d+s?\d)\.png", f.read_text("utf8")):
            render()
            save(f.parents[1] / "fig" / ("ch" + id[1:3]) / ("setup_" + k + ".png"))
    result()
    save(Path("part1_structure/fig/ch01/width_frontistr.png"))
    bracket()
