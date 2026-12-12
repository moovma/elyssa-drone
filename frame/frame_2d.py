"""2D drawing of the drone frame (concept A), dimensions in mm.

Origin = centre of the frame = centre of Elyssa. +y = front (antenna end), +x = header side.
Writes frame_2d.png and frame_2d.pdf next to this file.
"""
from math import atan2, cos, hypot, pi, sin
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

HERE = Path(__file__).resolve().parent

MOTOR = 57.0                 # motor centres at (+-57, +-57)
MOTOR_D, MOTOR_L = 8.5, 23.0
RING_ID, RING_OD = 8.4, 11.8
ARM_W, PLATE_T, ARM_H = 7.0, 2.5, 4.0
PCB_W, PCB_L = 42.0, 80.0
SCREW = (17.5, 36.5)         # carrier screws
BOSS_TOP = 5.5
BATT_W, BATT_L, BATT_T = 30.0, 55.0, 10.0
PROP, PROP_SMALL = 75.0, 65.0
LEG_BOTTOM, HOLDER_BOTTOM, HOLDER_TOP = -15.0, -1.5, 13.0

INK, FRAME, PCB, ELY, PROPC, DIM = "#1b1b1b", "#c9ced6", "#2f6b4f", "#7fae90", "#2b6cb0", "#b03a2e"
CORNERS = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]


def rbox(ax, cx, cy, w, h, r, **kw):
    ax.add_patch(FancyBboxPatch((cx - w / 2 + r, cy - h / 2 + r), w - 2 * r, h - 2 * r,
                                boxstyle=f"round,pad={r}", **kw))


def box(ax, x0, y0, x1, y1, **kw):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **kw))


def dim(ax, p, q, label, off=(0, 0), text_off=(0, 0), rot=0):
    a = (p[0] + off[0], p[1] + off[1])
    b = (q[0] + off[0], q[1] + off[1])
    for s, e in ((p, a), (q, b)):
        ax.plot([s[0], e[0]], [s[1], e[1]], color=DIM, lw=0.5)
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text((a[0] + b[0]) / 2 + text_off[0], (a[1] + b[1]) / 2 + text_off[1], label, color=DIM,
            ha="center", va="center", fontsize=9, rotation=rot,
            bbox=dict(fc="white", ec="none", pad=1))


def note(ax, label, at, text_at, ha="center"):
    ax.annotate(label, at, text_at, fontsize=8.5, ha=ha, va="center", color=INK,
                arrowprops=dict(arrowstyle="-", lw=0.7, color=INK), bbox=dict(fc="white", ec="none", pad=1))


def frame_top(ax, faded=False):
    alpha = 0.55 if faded else 1.0
    for sx, sy in CORNERS:
        x0, y0, x1, y1 = sx * SCREW[0], sy * SCREW[1], sx * MOTOR, sy * MOTOR
        a = atan2(y1 - y0, x1 - x0) + pi / 2
        dx, dy = cos(a) * ARM_W / 2, sin(a) * ARM_W / 2
        ax.add_patch(Polygon([(x0 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1 - dx, y1 - dy), (x0 - dx, y0 - dy)],
                             fc=FRAME, ec=INK, lw=0.8, alpha=alpha))
    rbox(ax, 0, 0, PCB_W, PCB_L, 4, fc=FRAME, ec=INK, lw=1.0, alpha=alpha)
    # lightening windows and battery strap slots
    for cy in (19, -19):
        rbox(ax, 0, cy, 28, 28, 4, fc="white", ec=INK, lw=0.8, alpha=alpha)
    for sx in (-1, 1):
        box(ax, sx * 17.2 - 1.4, -7, sx * 17.2 + 1.4, 7, fc="white", ec=INK, lw=0.8)
    for sx, sy in CORNERS:
        ax.add_patch(Circle((sx * SCREW[0], sy * SCREW[1]), 2.6, fc=FRAME, ec=INK, lw=0.8))
        ax.add_patch(Circle((sx * SCREW[0], sy * SCREW[1]), 1.0, fc="white", ec=INK, lw=0.8))
        ax.add_patch(Circle((sx * MOTOR, sy * MOTOR), RING_OD / 2, fc=FRAME, ec=INK, lw=1.0))
        ax.add_patch(Circle((sx * MOTOR, sy * MOTOR), RING_ID / 2, fc="white", ec=INK, lw=0.8))


def electronics_top(ax):
    rbox(ax, 0, 0, PCB_W, PCB_L, 3, fc="none", ec=PCB, lw=1.8)
    rbox(ax, 0, 0, 32.05, 70.05, 3, fc=ELY, ec=INK, lw=0.9)
    for i in list(range(11)) + list(range(13, 24)):
        ax.add_patch(Circle((14.48, 27.42 - i * 2.54), 0.75, fc="#d4a72c", ec=INK, lw=0.4))
    for y in (32.0, -32.0):
        ax.add_patch(Circle((-13.1, y), 1.1, fc="white", ec=INK, lw=0.6))
    box(ax, -4.4, 28.3, 11.25, 34.4, fc="#f2c14e", ec=INK, lw=0.7)
    ax.text(3.4, 31.35, "ANTENNA", ha="center", va="center", fontsize=7)
    box(ax, -17.5, -4.76, -9.85, 4.76, fc="white", ec=INK, lw=0.8)
    ax.text(-13.7, 0, "USB-C", ha="center", va="center", fontsize=7, rotation=90)
    box(ax, -9.4, -34.9, 9.4, -17.85, fc="none", ec=INK, lw=0.8, ls="--")
    ax.text(0, -26.5, "microSD\n(under)", ha="center", va="center", fontsize=7)
    ax.text(1, 10, "ELYSSA", ha="center", va="center", fontsize=11, weight="bold")
    ax.plot(2.6, 0.25, "+", color=INK, ms=9)
    ax.text(5, 0.25, "IMU", va="center", fontsize=7)


def setup(ax, title, xlim, ylim):
    ax.set_title(title, fontsize=12, weight="bold", loc="left")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")


def view_frame(ax):
    setup(ax, "1. Frame alone (top view)", (-100, 100), (-92, 92))
    frame_top(ax)
    dim(ax, (-MOTOR, MOTOR), (MOTOR, MOTOR), "114 between motor centres", off=(0, 20))
    dim(ax, (MOTOR, -MOTOR), (MOTOR, MOTOR), "114", off=(22, 0), rot=90)
    ax.plot([-MOTOR, MOTOR], [-MOTOR, MOTOR], color=DIM, lw=0.6, ls="-.")
    ax.text(-34, -28, f"{hypot(2 * MOTOR, 2 * MOTOR):.0f} diagonal", color=DIM, fontsize=9, rotation=45)
    dim(ax, (-PCB_W / 2, -PCB_L / 2), (PCB_W / 2, -PCB_L / 2), "42", off=(0, -14))
    dim(ax, (-PCB_W / 2, -PCB_L / 2), (-PCB_W / 2, PCB_L / 2), "80", off=(-15, 0), rot=90)
    note(ax, "motor holder\n8.4 inside / 11.8 outside", (-MOTOR, MOTOR - 5), (-66, 30))
    note(ax, "arm 7 wide\n4 thick", (41, -47), (70, -30))
    note(ax, "4 x M2 screws\n35 x 73", (SCREW[0], SCREW[1]), (55, 20))
    note(ax, "battery strap slot", (-17.2, -5), (-66, -14))


def view_full(ax):
    setup(ax, "2. With Elyssa and propellers (top view)", (-100, 100), (-100, 108))
    frame_top(ax, faded=True)
    electronics_top(ax)
    names = {(-1, 1): ("M4", "CCW"), (1, 1): ("M1", "CW"), (-1, -1): ("M3", "CW"), (1, -1): ("M2", "CCW")}
    for sx, sy in CORNERS:
        c = (sx * MOTOR, sy * MOTOR)
        ax.add_patch(Circle(c, PROP / 2, fc=PROPC, alpha=0.07, ec="none"))
        ax.add_patch(Circle(c, PROP / 2, fc="none", ec=PROPC, lw=1.0, ls="--"))
        ax.add_patch(Circle(c, PROP_SMALL / 2, fc="none", ec=PROPC, lw=0.7, ls=":"))
        name, turn = names[(sx, sy)]
        ax.text(c[0], c[1] + sy * 14, f"{name}  {turn}", ha="center", va="center", fontsize=10, color=PROPC,
                weight="bold")
    ax.annotate("", (0, 66), (0, 48), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2))
    ax.text(0, 71, "FRONT", ha="center", fontsize=10, weight="bold")
    ax.text(0, -97, "dashed = 75 mm propeller, dotted = 65 mm propeller", ha="center", fontsize=8.5, color=PROPC)
    dim(ax, (-MOTOR + PROP / 2, -MOTOR), (MOTOR - PROP / 2, -MOTOR), "39 gap", text_off=(0, 6))


def view_side(ax):
    setup(ax, "3. Side view (seen from the left, front on the right)", (-112, 112), (-27, 40))
    # battery, plate, arm
    box(ax, -BATT_L / 2, -BATT_T, BATT_L / 2, 0, fc="#8d99ae", ec=INK, lw=0.9)
    ax.text(0, -BATT_T / 2, "1S battery  55 x 30 x 10", ha="center", va="center", fontsize=8.5)
    box(ax, -MOTOR, 0, MOTOR, ARM_H, fc=FRAME, ec=INK, lw=0.6, alpha=0.6)
    box(ax, -PCB_L / 2, 0, PCB_L / 2, PLATE_T, fc=FRAME, ec=INK, lw=0.9)
    for s in (-1, 1):
        box(ax, s * SCREW[1] - 2.6, PLATE_T, s * SCREW[1] + 2.6, BOSS_TOP, fc=FRAME, ec=INK, lw=0.8)
    # carrier PCB, header, Elyssa, USB
    box(ax, -40, BOSS_TOP, 40, BOSS_TOP + 1.6, fc=PCB, ec=INK, lw=0.7)
    box(ax, -31.7, 7.1, 28.7, 9.64, fc="#333333", ec=INK, lw=0.5)
    box(ax, -35, 9.64, 35, 11.24, fc=ELY, ec=INK, lw=0.7)
    box(ax, -4.8, 11.24, 4.8, 14.4, fc="white", ec=INK, lw=0.8)
    # motors, holders, legs, propellers
    for s in (-1, 1):
        x = s * MOTOR
        box(ax, x - MOTOR_D / 2, 0, x + MOTOR_D / 2, MOTOR_L, fc="#e5e5e5", ec=INK, lw=0.8)
        box(ax, x - RING_OD / 2, HOLDER_BOTTOM, x + RING_OD / 2, HOLDER_TOP, fc=FRAME, ec=INK, lw=0.9, alpha=0.85)
        ax.add_patch(Polygon([(x - 3.5, HOLDER_BOTTOM), (x + 3.5, HOLDER_BOTTOM), (x + 2, LEG_BOTTOM),
                              (x - 2, LEG_BOTTOM)], fc=FRAME, ec=INK, lw=0.9))
        box(ax, x - 0.5, MOTOR_L, x + 0.5, MOTOR_L + 5, fc=INK, ec=INK)
        box(ax, x - PROP / 2, 25.4, x + PROP / 2, 26.8, fc=PROPC, ec="none", alpha=0.7)
    ax.axhline(LEG_BOTTOM, color=INK, lw=0.6, ls="-.")
    dim(ax, (MOTOR + 6, LEG_BOTTOM), (MOTOR + 6, HOLDER_TOP), "28", off=(40, 0), rot=90)
    dim(ax, (-MOTOR - 6, 0), (-MOTOR - 6, MOTOR_L), "motor 23", off=(-40, 0), rot=90)
    dim(ax, (22, 14.4), (22, 25.4), "11 clear", text_off=(-9, 0))
    dim(ax, (-48, LEG_BOTTOM), (-48, -BATT_T), "5", text_off=(-4, 0))
    note(ax, "Elyssa", (-22, 10.5), (-30, 22))
    note(ax, "carrier PCB", (38, 6.3), (46, -9))
    note(ax, "propeller", (-30, 26), (-20, 34))
    note(ax, "leg", (MOTOR - 1, -11), (42, -21))


def main():
    fig = plt.figure(figsize=(16, 13), dpi=130)
    grid = fig.add_gridspec(2, 2, height_ratios=[2.3, 1], hspace=0.02, wspace=0.02,
                            left=0.02, right=0.98, top=0.93, bottom=0.02)
    view_frame(fig.add_subplot(grid[0, 0]))
    view_full(fig.add_subplot(grid[0, 1]))
    view_side(fig.add_subplot(grid[1, :]))
    fig.suptitle("Elyssa drone frame, concept A, for approval (all dimensions in mm)", fontsize=15, weight="bold")
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"frame_2d.{ext}")


if __name__ == "__main__":
    main()
