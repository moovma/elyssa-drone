"""Centre of mass of the whole drone, and the carrier outline that cancels the rest.

Coordinates as elyssa_frame.fs (mm, origin = frame centre, +X header side, +Y front).
Masses are estimates: weigh the real parts and change them here.
"""
import numpy as np

import carrier_outline as co

BOARD_G_PER_MM2 = 1.6 * 1.85e-3 + 0.4 / 2026     # FR4 1.6 mm plus copper and mask
HEADER_Y = (11 * (0.75 + 28.69) / 2 + 11 * (-32.3 - 4.33) / 2) / 22

# name: (g, x, y)  -- everything except the carrier board itself
PARTS = {
    "frame (Onshape centroid)": (22.3, -0.10, 0.65),
    "battery (middle of the bay)": (20.0, -1.40, 0.50),
    "4 motors + 4 propellers": (26.0, 0.0, 0.0),
    "Elyssa board and small parts": (8.0, 0.0, 0.0),
    "Elyssa USB-C": (0.5, -13.6, 0.0),
    "Elyssa microSD socket": (0.6, 0.1, -26.4),
    "Elyssa pin headers 2 x 11": (1.5, 14.47, HEADER_Y),
    "carrier female headers 2 x 11, 8.5 mm": (2.6, 14.47, HEADER_Y),
    "2 through screws + nuts (nylon)": (0.4, -13.1, 0.0),
    "4 corner screws (steel)": (0.6, 0.0, 0.0),
    # heavy carrier parts (battery connector, bulk capacitor, power button) placed left of centre
    "carrier parts (connector, capacitor, switch...)": (3.5, -7.0, 0.0),
    "wires, battery leads": (4.0, 0.0, 0.0),
}


def board_moments(xy):
    x, y = xy[:-1], xy[1:]
    cross = x[:, 0] * y[:, 1] - y[:, 0] * x[:, 1]
    area = cross.sum() / 2
    mx = ((x[:, 0] + y[:, 0]) * cross).sum() / 6
    my = ((x[:, 1] + y[:, 1]) * cross).sum() / 6
    holes = len(co.HOLES) * np.pi * co.HOLE_R**2
    hx = sum(h[0] for h in co.HOLES) * np.pi * co.HOLE_R**2
    hy = sum(h[1] for h in co.HOLES) * np.pi * co.HOLE_R**2
    g = BOARD_G_PER_MM2
    return g * (area - holes), g * (mx - hx), g * (my - hy)


def total(xy):
    m, mx, my = board_moments(xy)
    for g, x, y in PARTS.values():
        m, mx, my = m + g, mx + g * x, my + g * y
    return m, mx / m, my / m


if __name__ == "__main__":
    xy = co.outline()
    bm, bx, by = board_moments(xy)
    print(f"{'carrier board':46s}{bm:5.1f} g  x {bx / bm:+6.2f}  y {by / bm:+6.2f}")
    for k, (g, x, y) in PARTS.items():
        print(f"{k:46s}{g:5.1f} g  x {x:+6.2f}  y {y:+6.2f}   moment x {g * x:+6.1f}")
    m, x, y = total(xy)
    print(f"\nwhole drone {m:.1f} g, centre of mass x {x:+.2f} mm, y {y:+.2f} mm")
