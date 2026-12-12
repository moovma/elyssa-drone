"""2D drawing of concept B (sandwich). Same numbers as elyssa_frame.fs, in mm."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

MOTORS = [(52, 52), (-52, 52), (-52, -52), (52, -52)]
ROOTS = [(17.7, 31.7), (-13.1, 32), (-13.1, -32), (17.7, -33.5)]
ORANGE, GREEN, GREY = "#f28c1a", "#1a804d", "#9aa5bf"

def half_width(t):
    if t < 0.35: return 5 - 1.2 * np.sin(t / 0.35 * np.pi / 2)
    if t < 0.7: return 3.8 - 0.4 * (t - 0.35) / 0.35
    return 3.4 + 0.1 * (t - 0.7) / 0.3

def rect(ax, x0, x1, y0, y1, **kw):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **kw))

def dim(ax, a, b, text, off=(0, 0)):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha="center", va="center",
            fontsize=8, bbox=dict(fc="white", ec="none", pad=1))

fig, (top, side) = plt.subplots(2, 1, figsize=(9, 13), gridspec_kw={"height_ratios": [2.6, 1]})

# top view
for (mx, my), (rx, ry) in zip(MOTORS, ROOTS):
    d = np.array([mx - rx, my - ry]); n = np.linalg.norm(d); d = d / n; p = np.array([-d[1], d[0]])
    t = np.linspace(14 / n, 1, 30)
    c = np.array([rx, ry]) + np.outer(t * n, d)
    # curved root, as gusset() in elyssa_frame.fs
    xe, ye = (19 if mx > 0 else -15.8), (34.4 if my > 0 else -35)
    sx, sy = np.sign(mx), np.sign(my)
    curves = {}
    for side_ in (1, -1):
        end = np.array([rx, ry]) + d * 14 + p * half_width(14 / n) * side_
        key = "side"; mid = np.array([xe, end[1] - d[1] * (end[0] - xe) / d[0]]); start = np.array([xe, mid[1] - sy * 7])
        if d[0] * side_ * sy > 0:
            key = "face"; mid = np.array([end[0] - d[0] * (end[1] - ye) / d[1], ye]); start = np.array([mid[0] - sx * 6, ye])
        k = np.linspace(0, 1, 20)[:, None]
        curves[key] = (1 - k) ** 2 * start + 2 * k * (1 - k) * mid + k ** 2 * end
    inner = [(xe - sx * 1.5, curves["side"][0][1]), (xe - sx * 1.5, ye - sy * 1.5), (curves["face"][0][0], ye - sy * 1.5)]
    top.add_patch(Polygon(np.vstack([curves["face"], curves["side"][::-1], inner]), fc=ORANGE, ec="black", lw=0.6))
    h = np.array([half_width(v) for v in t])[:, None]
    top.add_patch(Polygon(np.vstack([c + p * h, (c - p * h)[::-1]]), fc=ORANGE, ec="black", lw=0.6))
    for s in (0.36, 0.62):
        q = np.array([rx, ry]) + d * s * n; w = half_width(s) - 0.6
        top.plot(*zip(q + p * w, q - p * w), color="black", lw=1)
    top.add_patch(Circle((mx, my), 5.7, fc=ORANGE, ec="black"))
    top.add_patch(Circle((mx, my), 4.2, fc="white", ec="black"))
    top.add_patch(Circle((mx, my), 37.5, fill=False, ec=GREY, ls="--"))
for b in [(-15.8, -14.2, -33.5, 31), (11.4, 12.8, -33.5, 31), (-15.8, 12.8, 25.5, 26.7),
          (-15.8, 12.8, -25.6, -24.5), (-15.8, 19, 29, 34.4), (-15.8, 19, -35, -32.1),
          (16.4, 19, -35, 34.4), (11.4, 19, -3.9, 0.3)]:
    rect(top, *b, fc=ORANGE, ec="black", lw=0.6)
rect(top, -13.9, 11.1, -24.3, 25.3, fc=GREY, alpha=0.5)
top.text(-1.4, 8, "battery\n49.6 x 25", ha="center", fontsize=8)
rect(top, -16.02, 16.02, -35.02, 35.02, fill=False, ec=GREEN, lw=1.8)
top.text(-1.4, -13, "Elyssa on top\ncarrier below\n32.05 x 70.05\ncarrier 41 x 70", ha="center", color=GREEN, fontsize=8)
for y0, y1 in [(0.75, 28.69), (-31.67, -4.33)]:
    rect(top, 13.2, 15.75, y0, y1, fc="#333333")
rect(top, -20.5, 20.5, -35.02, 35.02, fill=False, ec=GREEN, lw=1, ls=":")
for x in (-18.2, 18.2):
    for y in (32, -32):
        top.add_patch(Circle((x, y), 2.2, fc=ORANGE, ec="black"))
        top.add_patch(Circle((x, y), 0.85, fc="white", ec="black"))
for y in (32, -32):
    top.add_patch(Circle((-13.1, y), 2.4, fc=ORANGE, ec="black"))
    top.add_patch(Circle((-13.1, y), 1.1, fc="white", ec="black"))
top.text(0, 40, "FRONT (antenna)", ha="center", fontsize=9)
dim(top, (-52, 96), (52, 96), "104")
dim(top, (97, -52), (97, 52), "104")
top.text(-52, -52, "motor\n8.5", ha="center", va="center", fontsize=7)
top.set_title("Concept B, top view (mm). Dashed: 75 mm propellers")

# side view, seen from the front
rect(side, -20.5, 20.5, -1.6, 0, fc=GREEN)
rect(side, -16.02, 16.02, 11, 12.6, fc=GREEN)
rect(side, -12, 12, -4.1, -1.6, fc="#333333")
rect(side, -13.9, 11.1, 0, 8.5, fc=GREY, alpha=0.7)
rect(side, -15.8, -14.2, 0, 7, fc=ORANGE, ec="black")
rect(side, 11.4, 12.8, 0, 7, fc=ORANGE, ec="black")
rect(side, 16.4, 19, 0, 7, fc=ORANGE, ec="black")
rect(side, 13.2, 15.75, 0, 11, fc="#333333")
side.plot([-13.1, -13.1], [-3.8, 14], color="black", lw=2.5)
for s in (-1, 1):
    x = 52 * s
    leg = [(5.7, 0), (5.7, -12), (3.3, -12), (1.6, -6.3), (-0.8, -3.4), (-3.8, -1.6), (-8.5, 0)]
    ramp = [(-4.6, 7), (-4.6, 17), (-6.8, 11.5), (-9.5, 8.3), (-13, 7)]
    for shape in (leg, ramp):  # u along the arm, seen at about 30 degrees
        side.add_patch(Polygon([(x + s * u * 0.86, z) for u, z in shape], fc=ORANGE, ec="black"))
    rect(side, x - 5.7, x + 5.7, 0, 18, fc=ORANGE, ec="black")
    rect(side, x - 4.25, x + 4.25, 18, 24.2, fc=GREY, ec="black")
    rect(side, x - 37.5, x + 37.5, 25.5, 26.5, fc=GREY)
    side.plot([19 if s > 0 else -15.8, x - 5.7 * s], [3.5, 3.5], color=ORANGE, lw=6, alpha=0.5)
side.text(-1.4, 4, "battery 8.5", ha="center", fontsize=8)
side.text(-1.4, 13.8, "Elyssa", ha="center", fontsize=8)
side.text(-1.4, -7, "carrier + parts underneath", ha="center", fontsize=8)
dim(side, (27, 0), (27, 11), "11", off=(4, 0))
dim(side, (-98, -12), (-98, 26.5), "38.5")
side.set_title("Side view (from the front)")

top.set_xlim(-103, 103); top.set_ylim(-95, 103)
side.set_xlim(-103, 103); side.set_ylim(-17, 32)
for ax in (top, side):
    ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout()
here = __file__.replace("\\", "/").rsplit("/", 1)[0]
fig.savefig(here + "/frame_2d_B.png", dpi=150)
fig.savefig(here + "/frame_2d_B.pdf")
