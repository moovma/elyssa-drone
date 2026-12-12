"""Carrier PCB outline (bone shape from the user's sketch), checks and exports.

Coordinates: mm, origin = Elyssa centre, +Y front (antenna), +X header side (as elyssa_frame.fs).
Outputs: carrier_outline.dxf (import into KiCad Edge.Cuts), carrier_outline.json (for
make_kicad_board.py), carrier_outline.png, numbers printed.
The same control points are used by carrierOutline() in ../frame/elyssa_frame.fs (closed fit spline).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.path import Path
from scipy.interpolate import splev, splprep

# front half, from the front-right lobe to the front-left lobe; the rear half is its mirror
FRONT = [(20.8, 32.0), (19.8, 34.4), (15.5, 34.8), (11.5, 33.2), (0.0, 30.0), (-9.0, 32.6),
         (-13.1, 34.7), (-18.2, 34.8), (-20.8, 32.5), (-19.5, 29.0), (-16.0, 24.0), (-15.0, 12.0)]
LEFT_WAIST = (-14.0, 0.0)            # under the battery's left edge (-13.9)
RIGHT = [(17.4, 20.0), (19.8, 28.0)]       # right side, rear to front, above the waist
RIGHT_WAIST = (16.9, 8.0)


def control_points():
    front = FRONT
    rear = [(x, -y) for x, y in reversed(front)]
    right_front = [RIGHT_WAIST, *RIGHT]
    right_rear = [(x, -y) for x, y in reversed(right_front)]
    # counter-clockwise: front edge (right to left), left side, rear edge (left to right), right side
    pts = front + [LEFT_WAIST] + rear + right_rear + right_front
    return np.array(pts)


def outline(n=400):
    pts = control_points()
    closed = np.vstack([pts, pts[:1]])
    tck, _ = splprep(closed.T, s=0, per=True)
    x, y = splev(np.linspace(0, 1, n), tck)
    return np.column_stack([x, y])


HOLES = [(18.2, 32), (-18.2, 32), (18.2, -32), (-18.2, -32), (-13.1, 32), (-13.1, -32)]
HOLE_R = 1.1
# things that must sit on the board, with the edge clearance they need (x0, x1, y0, y1, clearance)
KEEP_IN = {
    "header pads (front)": (13.6, 15.35, 0.75, 28.3, 0.5),
    "header pads (rear)": (13.6, 15.35, -33.1, -4.33, 0.5),
    "battery power pins J10": (-12.6, -8.3, -27.9, -25.7, 0.5),
}


def edge_distance(path_xy, x, y):
    seg = np.diff(path_xy, axis=0)
    rel = np.array([x, y]) - path_xy[:-1]
    t = np.clip((rel * seg).sum(1) / (seg * seg).sum(1), 0, 1)
    return float(np.min(np.hypot(*(rel - seg * t[:, None]).T)))


if __name__ == "__main__":
    xy = outline()
    poly = Path(xy)
    area = 0.5 * abs(np.dot(xy[:-1, 0], xy[1:, 1]) - np.dot(xy[1:, 0], xy[:-1, 1]))
    holes = len(HOLES) * np.pi * HOLE_R**2
    a = area - holes
    cx = np.sum((xy[:-1, 0] + xy[1:, 0]) * (xy[:-1, 0] * xy[1:, 1] - xy[1:, 0] * xy[:-1, 1])) / (6 * area)
    old = 41 * 70.04 - holes
    print(f"board area {a:.0f} mm2 (old rectangle {old:.0f}, {100 * (1 - a / old):.0f} % less)")
    for t in (1.6, 0.8):
        # FR4 1.85 g/cm3 plus about 0.4 g of copper and mask for this size
        print(f"  bare board {t} mm thick: {a * t * 1.85e-3 + 0.4:.1f} g (old {old * t * 1.85e-3 + 0.4:.1f} g)")
    print(f"board centroid x = {cx:+.2f} mm (header side +)")
    print(f"size {xy[:, 0].min():.1f} .. {xy[:, 0].max():.1f} x {xy[:, 1].min():.1f} .. {xy[:, 1].max():.1f}")
    ok = True
    for (hx, hy) in HOLES:
        d = edge_distance(xy, hx, hy) - HOLE_R
        inside = poly.contains_point((hx, hy))
        print(f"hole ({hx:+.1f}, {hy:+.1f}): copper-free ring to edge {d:.2f} mm")
        ok &= inside and d >= 1.0
    for name, (x0, x1, y0, y1, c) in KEEP_IN.items():
        corners = [(x, y) for x in (x0, x1) for y in np.linspace(y0, y1, 40)]
        corners += [(x, y) for x in np.linspace(x0, x1, 10) for y in (y0, y1)]
        dmin = min(edge_distance(xy, x, y) if poly.contains_point((x, y)) else -1 for x, y in corners)
        print(f"{name}: closest edge {dmin:.2f} mm (need {c})")
        ok &= dmin >= c
    print("CHECK", "PASS" if ok else "FAIL")

    import json
    dense = outline(241)[:-1].tolist()
    with open("carrier_outline.json", "w") as f:
        json.dump({"outline": dense + dense[:1], "holes": HOLES, "hole_r": HOLE_R}, f)

    # DXF (R12, lines and circles) for KiCad: File > Import > Graphics, layer Edge.Cuts
    with open("carrier_outline.dxf", "w") as f:
        f.write("0\nSECTION\n2\nENTITIES\n")
        for (x0, y0), (x1, y1) in zip(xy[:-1], xy[1:]):
            f.write(f"0\nLINE\n8\nEdge.Cuts\n10\n{x0:.4f}\n20\n{y0:.4f}\n11\n{x1:.4f}\n21\n{y1:.4f}\n")
        for hx, hy in HOLES:
            f.write(f"0\nCIRCLE\n8\nEdge.Cuts\n10\n{hx}\n20\n{hy}\n40\n{HOLE_R}\n")
        f.write("0\nENDSEC\n0\nEOF\n")

    fig, ax = plt.subplots(figsize=(6, 9))
    ax.plot([-20.5, 20.5, 20.5, -20.5, -20.5], [-35.02, -35.02, 35.02, 35.02, -35.02], ":", color="grey", label="old 41 x 70")
    ax.fill(xy[:, 0], xy[:, 1], color="#2e8b57", alpha=0.35)
    ax.plot(xy[:, 0], xy[:, 1], color="#1f5f3a", lw=2, label="new carrier")
    for hx, hy in HOLES:
        ax.add_patch(plt.Circle((hx, hy), HOLE_R, fill=False, color="k"))
    for name, (x0, x1, y0, y1, _) in KEEP_IN.items():
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, color="tab:red"))
    ax.add_patch(plt.Rectangle((-13.9, -24.3), 25, 49.6, fill=False, ls="--", color="tab:blue", label="battery (above)"))
    ax.plot(*control_points().T, "x", color="grey", ms=4, label="control points")
    ax.set_aspect("equal")
    ax.set_title("Carrier PCB, top view (front = antenna up)\nred: header pads and power pins")
    ax.legend(loc="lower center", fontsize=8, bbox_to_anchor=(0.5, -0.17), ncol=2)
    fig.tight_layout()
    fig.savefig("carrier_outline.png", dpi=110)
