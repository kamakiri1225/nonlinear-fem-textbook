"""Chapter 8: run python ch08_crane.py. SI units unless labelled."""

from pathlib import Path
import numpy as np
from scipy.signal import lsim
from PIL import Image, ImageDraw, ImageFont
from servo import Axis, Servo, notch, modes, R, TS, resp
from servo_cmd import trap
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parents[1] / "fig/ch08"
orange = "#c24a14"
blue = "#006b86"
ink = "#193451"
# Symmetric accelerate/coast/brake, 1 m rope, linearized pendulum.
t = np.arange(7001) * 0.001
w = np.sqrt(9.81)
v = 0.5 * np.clip(np.minimum(t, 1.5 - t), 0, 0.5)
x = np.r_[0, np.cumsum(v[1:] + v[:-1]) * 0.0005]
num = [1, 0.1 * w, w * w]
den = [1, w, w * w]
xf = lsim((num, den), x, t)[1]


def swing(cmd):
    # Load absolute position transfer function; subtract the actual trolley position.
    return lsim(([0.04 * w, w * w], [1, 0.04 * w, w * w]), cmd, t)[1] - cmd


q, qf = swing(x), swing(xf)
for a, b in [(x, q), (xf, qf)]:
    print(
        "crane after 1.5s, after 4s [mm]",
        abs(b[1500:]).max() * 1000,
        abs(b[4000:]).max() * 1000,
        "cart 1.5s / 4s",
        a[[1500, 4000]] * 1000,
    )
assert abs(xf[-1] - 0.25) < 0.0001
high = modes()[0][2] / (2 * np.pi)
H = notch(high, 0.5, 0.1)
L = notch(113, 0.5, 0.1)


def run(filters):
    s = Servo(Axis(), 2, 100, None, filters, 1.0, 1.0)
    a = s.run(0.22, trap)
    G = np.array([s.step(e) for e in np.eye(s.size)]).T
    lam = np.linalg.eigvals(G)
    assert (
        abs(lam[abs(lam - 1) > 1e-9]).max() < 1
    )  # unused integrator state stays constant
    poles = np.log(lam[abs(lam) > 1e-10] + 0j) / TS
    print(
        "modes",
        [
            (round(abs(p) / 2 / np.pi, 2), round(-p.real / abs(p), 4))
            for p in poles
            if 80 < p.imag / 2 / np.pi < 135
        ],
    )
    y = (a[3] - R * a[1]) * 1e6
    print("peak 90,110,130ms", *[abs(y[a[0] >= i]).max() for i in [0.09, 0.11, 0.13]])
    return a[0] * 1000, y


ms, y1 = run([H])
_, y2 = run([H, L])
for filt in [H, L]:
    z = resp(filt, np.array([100]))[0]
    print("100Hz", abs(z), np.angle(z, deg=True))
print(high)


def crane():
    frames = []
    import os
    from matplotlib.font_manager import findfont

    fontpath = (
        "C:/Windows/Fonts/arialbd.ttf" if os.name == "nt" else findfont("DejaVu Sans")
    )
    fonts = {n: ImageFont.truetype(fontpath, n * 2) for n in [16, 19, 22]}
    for k in range(0, len(t), 50):
        im = Image.new("RGB", (1680, 970), "#f6f9fd")
        d = ImageDraw.Draw(im)

        def xy(*v):
            return tuple(round(a * 2) for a in v)

        def text(a, b, s, c=ink, n=19):
            d.text(xy(a, b), s, c, fonts[n], anchor="mm")

        def box(a, b, u, v, c):
            d.rounded_rectangle(xy(a, b, u, v), radius=6, fill=c)

        def line(a, b, u, v, c=ink, w=2):
            d.line(xy(a, b, u, v), fill=c, width=w * 2)

        text(420, 18, f"{t[k]:.2f} s", ink, 22)
        for j, (cmd, disp, c, title) in enumerate(
            [(x, q, orange, "A   /   OFF"), (xf, qf, blue, "B   /   0.50 Hz")]
        ):
            mid = 210 + 420 * j
            text(mid, 46, title, c, 22)
            box(mid - 153, 70, mid + 153, 80, ink)
            drop = 178
            start = mid - 75
            fx = start + 150
            cx = start + 600 * cmd[k]
            lx = cx + 600 * disp[k]
            for yy in range(87, 289, 10):
                line(fx, yy, fx, yy + 5, "#abbacc", 1)
                line(cx, yy, cx, yy + 5, "#637b8e", 1)
            text(fx + 43, 52, "250 mm", ink, 16)
            for a in [cx - 14, cx + 14]:
                d.ellipse(xy(a - 6, 66, a + 6, 78), fill="#748da2")
            box(cx - 25, 76, cx + 25, 95, c)
            line(cx, 95, lx, 95 + drop, ink, 3)
            box(lx - 23, 95 + drop - 13, lx + 23, 95 + drop + 13, c)
            line(lx - 13, 95 + drop - 12, lx - 13, 95 + drop + 12, "white", 2)
            line(lx + 13, 95 + drop - 12, lx + 13, 95 + drop + 12, "white", 2)
            text(
                mid,
                312,
                f"x = {cmd[k] * 1000:.0f} mm     q = {disp[k] * 1000:+.0f} mm",
                c,
                19,
            )
        for val in [-150, 0, 150]:
            yy = 402 - val * 0.31
            line(78, yy, 800, yy, "#b8c7d6", 1)
            text(42, yy, str(val), ink, 16)
        text(137, 337, "q (mm)", ink, 16)
        for j in range(8):
            a = 78 + 722 * j / 7
            text(a, 466, str(j), ink, 16)
        text(825, 466, "s", ink, 16)
        for a, c in [(q, orange), (qf, blue)]:
            if k > 0:
                d.line(
                    [
                        xy(78 + 722 * i / 7000, 402 - a[i] * 310)
                        for i in range(0, k + 1, 10)
                    ],
                    fill=c,
                    width=6,
                )
            d.ellipse(
                xy(
                    73 + 722 * k / 7000,
                    397 - a[k] * 310,
                    83 + 722 * k / 7000,
                    407 - a[k] * 310,
                ),
                fill=c,
            )
        frame = im.resize((840, 485), Image.Resampling.LANCZOS)
        if k == 4500:
            frame.save(out / "crane_frame.png")
        frames.append(frame)
    frames[0].save(
        out / "crane.gif",
        save_all=True,
        append_images=frames[1:],
        duration=[50] * (len(frames) - 1) + [1200],
        loop=0,
        disposal=2,
    )


def plot():
    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 5.8), layout="constrained")
    for ax in (a, b):
        ax.grid(alpha=0.24)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=12)
    f = np.linspace(1, 750, 1300)
    for filt, c, l in [(H, blue, "536 Hz"), (L, orange, "113 Hz")]:
        a.plot(f, np.angle(resp(filt, f), deg=True), color=c, label=l, lw=2.6)
        z = np.angle(resp(filt, np.array([100])), deg=True)[0]
        a.scatter([100], [z], color=c)
        a.text(135, z + (8 if z > -20 else -7), f"{z:.1f}°", color=c, fontsize=13)
    a.axvline(100, color=ink, ls=":")
    a.set(xlim=(0, 700), ylim=(-78, 80), xlabel="Hz", ylabel="Phase (°)")
    a.legend(loc="upper center", ncol=2, fontsize=12)
    for u, c, l in [(y1, blue, "536 Hz"), (y2, orange, "536 + 113 Hz")]:
        b.plot(ms - 90, u, c=c, label=l, lw=2.5)
    b.axvline(0, color=ink, ls="--")
    b.axvspan(20, 90, color="#ffecce", alpha=0.55)
    b.set(
        xlim=(-10, 90), xlabel="Time after command (ms)", ylabel="Screw extension (µm)"
    )
    b.legend(loc="upper right", fontsize=12, ncol=2)
    fig.savefig(out / "notch_feedback.png", dpi=175)
    np.savetxt(
        out.parents[1] / "python" / "notch_compare.csv",
        np.c_[ms - 90, y1, y2],
        delimiter=",",
        header="ms_after_command,um_536,um_536_113",
        fmt="%.7g",
        comments="",
    )


plot()
crane()


def paths():
    from matplotlib.patches import FancyBboxPatch
    from matplotlib.font_manager import FontProperties
    import os

    for en in (True, False):
        font = FontProperties(
            family="DejaVu Sans" if en else "Noto Sans CJK JP", size=13
        )
        if not en and os.name == "nt":
            font = FontProperties(fname="C:/Windows/Fonts/meiryo.ttc", size=13)
        fig, ax = plt.subplots(figsize=(10, 3.9))
        fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
        ax.set(xlim=(0, 100), ylim=(0, 39))
        ax.axis("off")

        def txt(x, y, s, c=ink):
            ax.text(x, y, s, ha="center", va="center", color=c, fontproperties=font)

        def block(x, y, a, b, c=None):
            ax.add_patch(
                FancyBboxPatch(
                    (x - 9, y - 2.7),
                    18,
                    5.4,
                    boxstyle="round,pad=.2,rounding_size=.6",
                    fc=c or "#eaf2fa",
                    ec="none",
                )
            )
            txt(x, y, b if en else a, "white" if c else ink)

        def arr(x, y, z, w, c=ink):
            ax.annotate(
                "", (z, w), (x, y), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.7)
            )

        for x, a, b, c in [
            (12, "移動指令", "Move", None),
            (37, "ノッチ", "Notch", blue),
            (62, "台車", "Trolley", None),
            (87, "荷物の揺れ", "Load sway", None),
        ]:
            block(x, 32, a, b, c)
            if x < 87:
                arr(x + 9, 32, x + 15.8, 32)
        for x, a, b, c in [
            (12, "目標位置", "Target", None),
            (37, "制御器", "Controller", None),
            (62, "ノッチ", "Notch", orange),
            (87, "モーター・軸", "Motor + axis", None),
        ]:
            block(x, 16, a, b, c)
            if x < 87:
                arr(x + 9, 16, x + 15.8, 16)
        ax.plot([87, 87, 37], [13, 5, 5], color=orange, lw=1.7)
        arr(37, 5, 37, 13, orange)
        txt(
            62, 8, "Measured position and speed" if en else "検出した位置と速度", orange
        )
        txt(
            50,
            24,
            "Torque corrections also pass through the notch ↓"
            if en
            else "↓ 送り軸では、揺れを抑えるトルクもノッチを通る",
            orange,
        )
        fig.savefig(out / ("paths_en.png" if en else "paths.png"), dpi=150)
        plt.close(fig)


paths()
