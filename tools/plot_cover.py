"""Render the six numerical fields from the repository root."""

import numpy as np
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from pathlib import Path

out = Path("web/assets/results")
mpl.rcParams.update(
    {
        "font.size": 14,
        "text.color": "#203450",
        "axes.labelcolor": "#203450",
        "xtick.color": "#203450",
    }
)


def start(name):
    global fig, ax, key
    key = name
    fig = plt.figure(figsize=(5, 3.75), dpi=180)
    ax = fig.add_axes([0.025, 0.23, 0.95, 0.75])
    ax.set_aspect("equal")
    ax.axis("off")
    return np.load(out / (name + ".npz"))


def end(m, label, ticks):
    c = fig.colorbar(
        m,
        cax=fig.add_axes([0.109, 0.161, 0.782, 0.039]),
        orientation="horizontal",
        ticks=ticks,
        extend="max" if key == "coil" else "neither",
    )
    c.outline.set_visible(False)
    c.ax.tick_params(length=2, pad=2)
    fig.text(0.5, 0.003, label, ha="center", weight="bold")
    fig.savefig(out / (key + ".png"), transparent=True)
    plt.close(fig)


def solid(name):
    d = start(name)
    X, E, f = d["X"], d["cells"], d["value"]
    faces = E[
        :,
        [
            [0, 1, 2, 3],
            [4, 5, 6, 7],
            [0, 1, 5, 4],
            [1, 2, 6, 5],
            [2, 3, 7, 6],
            [3, 0, 4, 7],
        ],
    ].reshape(-1, 4)
    _, idx, n = np.unique(np.sort(faces), axis=0, return_index=True, return_counts=True)
    faces = faces[idx[n == 1]]
    if name == "sink":
        X = X[:, [0, 2, 1]]
        faces = faces[
            ~(
                np.all(
                    X[
                        faces,
                        :,
                    ][:, :, 0]
                    == 0,
                    axis=1,
                )
                | np.all(X[faces][:, :, 1] == 0, axis=1)
            )
        ]
        pp = [X[faces] * [i, j, 1] for i in (-1, 1) for j in (-1, 1)]
        P = np.concatenate(pp)
        values = np.tile(f[faces].mean(1), 4)
        view = [0.55, -1, 0.63]
        lim = (60, 69)
        ticks = [60, 63, 66, 69]
        label = "T  (°C)"
    else:
        P = X[faces]
        values = f[faces].mean(1)
        view = [1, -0.8, 0.63]
        lim = (0, 32)
        ticks = [0, 8, 16, 24, 32]
        label = "von Mises  (MPa)"
    view = np.array(view) / np.linalg.norm(view)
    right = np.cross([0, 0, 1], view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)
    indices = np.argsort(P.mean(1) @ view)
    points = P[indices] @ np.array([right, up]).T
    m = mpl.cm.ScalarMappable(mpl.colors.Normalize(*lim), "turbo")
    colors = m.to_rgba(values[indices])
    mesh = PolyCollection(
        points, facecolors=colors, edgecolors=(0.05, 0.14, 0.26, 0.36), linewidths=0.27
    )
    ax.add_collection(mesh)
    ax.autoscale_view()
    ax.margins(0.03)
    end(m, label, ticks)


solid("bracket")
solid("sink")
d = start("pipe")
X, E, f = d["X"], d["cells"], d["value"]
P = X[E[:, :4], :2]
m = mpl.cm.ScalarMappable(mpl.colors.TwoSlopeNorm(0, -380, 140), "coolwarm")
for a in [-1, 1]:
    for b in [-1, 1]:
        ax.add_collection(
            PolyCollection(
                P * [a, b],
                facecolors=m.to_rgba(f[E[:, :4]].mean(1)),
                edgecolors=(0.1, 0.15, 0.3, 0.32),
                linewidths=0.3,
            )
        )
ax.autoscale_view()
ax.margins(0.03)
ax.text(0, 0, "300 °C", ha="center", va="center", fontsize=17, weight="bold")
end(m, "Hoop stress  (MPa)", [-380, -200, 0, 140])
d = start("impact")
xy = d["xy"]
v = d["mises"]
m = ax.tripcolor(
    *xy.T,
    d["tri"],
    facecolors=v,
    cmap="turbo",
    vmin=0,
    vmax=90,
    edgecolors="#05143324",
    linewidth=0.14,
)
ax.fill_betweenx([-52, 52], -9, 0, color="#475a73")
ax.annotate(
    "",
    xy=(103, 0),
    xytext=(131, 0),
    arrowprops=dict(arrowstyle="-|>", lw=2, color="#354465"),
)
ax.text(117, 6, "10 m/s", ha="center")
ax.set_xlim(-25, 135)
ax.set_ylim(-53, 53)
end(m, "von Mises  (MPa)", [0, 30, 60, 90])
d = start("coil")
z, y, b, h = [d[t] for t in ("z", "y", "bz", "br")]
v = np.hypot(b, h)
m = ax.pcolormesh(z, y, v, cmap="turbo", vmin=0, vmax=1, shading="auto")
ax.streamplot(z, y, b, h, density=0.78, color="white", linewidth=0.61, arrowsize=0.8)
for a in [-20, 20]:
    ax.scatter(d["centers"], [a] * 21, s=11, c="#252e46", edgecolor="w", linewidth=0.4)
end(m, "|B|  (mT)", [0, 0.25, 0.5, 0.75, 1])
d = start("wake")
u, v = d["u"], d["v"]
u[d["solid"]] = np.nan
v[d["solid"]] = np.nan
s = np.hypot(u, v)
print("wake", np.nanmin(s), np.nanmax(s))
m = ax.imshow(s, cmap="turbo", vmin=0, vmax=1.6, origin="lower")
ax.streamplot(
    np.arange(u.shape[1]),
    np.arange(u.shape[0]),
    u,
    v,
    density=[1.1, 0.75],
    color="white",
    linewidth=0.6,
    arrowsize=0.7,
)
ax.set_xlim(21, 210)
ax.set_ylim(0, 109)
end(m, "|u| / U", [0, 0.4, 0.8, 1.2, 1.6])
