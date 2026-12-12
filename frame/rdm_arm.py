"""Strength-of-materials (RDM) check of one drone arm, beam theory.

Compares the ribbed arm of concept B with the solid 7 x 4 arm of concept A.
Units: N, mm, MPa. These are estimates for a straight cantilever, not a finite element study.
"""
from math import pi, sqrt

import numpy as np

E = 3000.0        # printed PLA, Young's modulus (conservative)
STRENGTH = 45.0   # printed PLA, in-plane strength
RHO = 1.24e-3     # g/mm3

HEIGHT, WEB, RIB = 7.0, 0.8, 1.2     # arm height, bottom skin, side ribs
W_ROOT, W_TIP = 10.0, 7.0
TIP_MASS = 6.0 + 2.0                 # g, motor + holder + propeller

THRUST = 0.050 * 9.81                # N, generous full thrust of one 8523 motor
CRASH = 0.085 * 9.81 * 20            # N, 85 g drone stopped at 20 g on a single arm


def u_section(w):
    """Area, second moment of area and farthest fibre of the U section."""
    parts = [(w, WEB, WEB / 2), (2 * RIB, HEIGHT - WEB, WEB + (HEIGHT - WEB) / 2)]
    area = sum(b * h for b, h, _ in parts)
    yc = sum(b * h * y for b, h, y in parts) / area
    inertia = sum(b * h**3 / 12 + b * h * (y - yc) ** 2 for b, h, y in parts)
    return area, inertia, max(yc, HEIGHT - yc)


def solid_section(w, h):
    return w * h, w * h**3 / 12, h / 2


def analyse(name, length, section):
    x = np.linspace(0, length, 2001)                       # from root to motor
    area, inertia, c = np.array([section(xi / length) for xi in x]).T
    mass = np.trapezoid(area, x) * RHO
    flex = np.trapezoid((length - x) ** 2 / (E * inertia), x)   # mm per N
    stress = {k: np.max(f * (length - x) * c / inertia) for k, f in (("thrust", THRUST), ("crash", CRASH))}
    freq = sqrt((1 / flex) * 1000 / ((TIP_MASS + 0.24 * mass) / 1000)) / (2 * pi)
    print(f"{name:34s} L={length:4.1f}  mass {mass:4.2f} g  "
          f"deflection at thrust {flex * THRUST:5.3f} mm  stress thrust {stress['thrust']:4.1f} MPa  "
          f"crash {stress['crash']:5.1f} MPa (safety {STRENGTH / stress['crash']:3.1f})  "
          f"first bending frequency {freq:3.0f} Hz")
    return mass, flex, stress, freq


if __name__ == "__main__":
    analyse("Concept A: solid 7 x 4", 44.5, lambda t: solid_section(7, 4))
    analyse("Concept B: ribbed U 10->7 x 7", 43.0, lambda t: u_section(W_ROOT + (W_TIP - W_ROOT) * t))
    analyse("Solid 7 x 4 at concept B length", 43.0, lambda t: solid_section(7, 4))
    analyse("Solid, same envelope 10->7 x 7", 43.0, lambda t: solid_section(W_ROOT + (W_TIP - W_ROOT) * t, 7))
