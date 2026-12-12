"""Old arm (concept B) against the optimized arm, same mesh size, same clamp distance, same loads.

Local axes: u along the arm (0 at the frame, motor axis at U_MOTOR), v sideways, z up.
"""
from math import pi, sqrt

import numpy as np

from fem import Mesh

H = 0.4
PRINTER = 0.7     # strength left with a basic printer (weaker layer bonding)
MATERIALS = {"PLA": (3000.0, 45.0, 25.0, 1.24e-3), "ABS": (1900.0, 30.0, 18.0, 1.04e-3)}
E, ALONG, ACROSS, RHO = MATERIALS["PLA"]
U_MOTOR, CLAMP, ZMIN = 39.6, 2.0, -12.0


def holder_and_ramp(u, v, z, ramp_base, back_points, top_points, solid_ramp):
    r = np.hypot(u - U_MOTOR, v)
    holder = (r < 5.7) & (z > 0) & (z < 18) & ~((r < 4.2) & (z > 1.2)) & ~((np.abs(u - U_MOTOR) < 1.2) & (v > 0))
    holder &= ~((r < 1.5) & (z < 2))
    back = u - U_MOTOR
    top = np.interp(back, back_points, top_points)
    ramp = (back > back_points[0]) & (back < -4.6) & (np.abs(v) < 3.4) & (z > ramp_base) & (z < top)
    if not solid_ramp:                                       # two thin webs
        ramp &= np.abs(v) > 2.6
    return holder, ramp


def old_arm(u, v, z):
    hw = np.interp(u / U_MOTOR, [0, 0.12, 0.25, 0.35, 0.7, 1], [5, 4.36, 3.92, 3.8, 3.4, 3.5])
    gusset = np.interp(u, [2, 6, 14, 40], [9, 6, 3.8, 3.4])
    outline = np.abs(v) < np.maximum(hw, gusset)
    pocket = (u > 4) & (u < U_MOTOR - 5.5) & (np.abs(v) < hw - 1.2) & (z > 0.8)
    body = outline & (z > 0) & (z < 7) & ~pocket & (u < U_MOTOR - 4.2)
    ribs = ((np.abs(u - 0.36 * U_MOTOR) < 0.4) | (np.abs(u - 0.62 * U_MOTOR) < 0.4)) & (np.abs(v) < hw - 0.6) & (z > 0) & (z < 4)
    holder, ramp = holder_and_ramp(u, v, z, 6, [-13, -9.5, -6.8, -4.6], [7, 8.3, 11.5, 17], True)
    # leg: same outlines as leg() in the old script
    inner = U_MOTOR + np.interp(z, [-12, -6.3, -3.4, -1.6, 0], [3.3, 1.6, -0.8, -3.8, -8.5])
    half = np.minimum(np.interp(z, [-12, -7, -3.5, -1.3, 0], [1, 1.4, 2.1, 3.3, 5.7]), 3.5)
    leg = (z < 0) & (u > inner) & (np.hypot(np.maximum(u - U_MOTOR, 0), v) < 5.7) & (np.abs(v) < half)
    return body | ribs | holder | ramp | leg


# optimized arm, also the numbers used in elyssa_frame.fs
TUBE_U = [0, 8, 16, 26, 36]
TUBE_HW = [4.5, 5.2, 5.4, 5.0, 4.2]
TUBE_H, WALL = 8.0, 1.2              # 3 lines of a 0.4 mm nozzle
LEG_Z = [-12, -8, -4, 0]
LEG_IN = [0.5, -1.0, -4.0, -9.0]      # inner edge, from the motor axis
LEG_HALF = [1.6, 2.0, 3.0, 4.4]
LEG_OUT = 4.5


def new_arm(u, v, z):
    hw = np.interp(u, TUBE_U, TUBE_HW)
    outer = (np.abs(v) < hw) & (z > 0) & (z < TUBE_H) & (u < U_MOTOR - 4.2)
    inner = (np.abs(v) < hw - WALL) & (z > WALL) & (z < TUBE_H - WALL) & (u < U_MOTOR - 5.7)
    holder, ramp = holder_and_ramp(u, v, z, TUBE_H - 0.4, [-12, -9, -6.3, -4.6], [8, 9, 12, 17], True)
    inside = U_MOTOR + np.interp(z, LEG_Z, LEG_IN)
    half = np.interp(z, LEG_Z, LEG_HALF)
    leg = (z < 0) & (u > inside) & (u < U_MOTOR + LEG_OUT) & (np.abs(v) < half)
    return (outer & ~inner) | holder | ramp | leg


def build(shape):
    nu, nv, nz = int((U_MOTOR + 6 - CLAMP) / H) + 1, int(20 / H), int((18 - ZMIN) / H)
    i, j, k = np.meshgrid(np.arange(nu), np.arange(nv), np.arange(nz), indexing="ij")
    u, v, z = CLAMP + (i + 0.5) * H, -10 + (j + 0.5) * H, ZMIN + (k + 0.5) * H
    return Mesh(shape(u, v, z), H, (CLAMP, -10, ZMIN))


def analyse(shape):
    mesh = build(shape)
    u, v, z = mesh.xyz.T
    r = np.hypot(u - U_MOTOR, v)
    ring = (r < 5.9) & (r > 4.0)
    fixed = np.repeat(u < CLAMP + 0.1, 3)
    foot = z < ZMIN + 0.1
    top = ring & (z > 15)
    mid = ring & (z > 2) & (z < 8) & (u > U_MOTOR)
    thrust = ring & (z > 1) & (z < 6)
    cases = {                      # name: (nodes, force, strength)
        "full throttle": (thrust, (0, 0, 0.5), ALONG),
        "landing on the foot": (foot, (0, 5, 10), ACROSS),
        "side hit, holder top": (top, (0, 10, 0), ALONG),
        "head-on hit": (mid, (-20, 0, 0), ALONG),
    }
    loads = np.array([mesh.load(nodes, force) for nodes, force, _ in cases.values()]).T
    solution = mesh.solve(np.full(len(mesh.cells), E), fixed, loads)
    cu, cv, cz = mesh.centres.T
    away = cu > CLAMP + 2                                    # ignore the clamp edge itself
    out = {"mass": len(mesh.cells) * H**3 * RHO}
    for n, (name, (nodes, force, strength)) in enumerate(cases.items()):
        touched = np.isin(mesh.nodes, np.flatnonzero(nodes)).any(axis=1)
        stress = mesh.von_mises(solution[:, n], E)
        if name == "landing on the foot":                    # legs break across the layers
            ratio = np.where(cz < 0, stress / ACROSS, stress / ALONG)
        else:
            ratio = stress / strength
        peak = np.quantile(ratio[away & ~touched], 0.999)
        size = np.linalg.norm(force)
        move = float(loads[:, n] @ solution[:, n]) / size     # mm along the force
        out[name] = {"failure": size / peak, "stiffness": size / move}
    return out


def drop_limit(case, mass=0.092):
    """Highest flat four-foot drop (m) before the foot force reaches the failure load."""
    weight = mass * 9.81
    vertical = case["failure"] * 10 / sqrt(125)
    k = case["stiffness"] * 1000                              # N/m per foot
    return max(0.0, ((4 * vertical / weight - 1) ** 2 - 1) * weight / (8 * k))


if __name__ == "__main__":
    for material, (e, along, across, rho) in MATERIALS.items():
        E, ALONG, ACROSS, RHO = e, along * PRINTER, across * PRINTER, rho
        old, new = analyse(old_arm), analyse(new_arm)
        print(f"{material}: one arm with holder and leg: old {old['mass']:.2f} g, new {new['mass']:.2f} g (tube walls, infill not counted)")
        for name in old:
            if name == "mass":
                continue
            o, n = old[name], new[name]
            print(f"  {name:22s} breaks at {o['failure']:6.1f} -> {n['failure']:6.1f} N ({n['failure'] / o['failure']:.1f}x)   "
                  f"stiffness {o['stiffness']:6.1f} -> {n['stiffness']:6.1f} N/mm ({n['stiffness'] / o['stiffness']:.1f}x)")
        for label, res in (("old", old), ("new", new)):
            f = sqrt(res["full throttle"]["stiffness"] * 1000 / 0.0077) / (2 * pi)
            s = sqrt(res["side hit, holder top"]["stiffness"] * 1000 / 0.0077) / (2 * pi)
            print(f"  {label}: up-down about {f:.0f} Hz, sideways/twist about {s:.0f} Hz, "
                  f"flat drop on hard floor about {drop_limit(res['landing on the foot']):.2f} m")
