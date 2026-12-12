"""Strength-of-materials (RDM) study of the concept B frame, geometry from elyssa_frame.fs.

Beam theory and energy method, not a finite element study. Units: N, mm, MPa (masses in g).
"""
from math import cos, pi, sin, sqrt, tanh

import numpy as np

MATERIALS = {  # printed values, assumed (not tested): E, strength along layers, across layers, heat limit
    "PLA": (3000.0, 45.0, 25.0, 55),
    "ABS": (1900.0, 30.0, 18.0, 90),
}
G9 = 9.81
MASS = 92.0                     # g, whole drone
TIP = ((6.0, 12.7), (1.2, 9.0), (0.5, 26.0))   # motor, holder, propeller: (g, height above arm bottom)
ARM_LEN = 39.46                 # frame root to motor axis
CLAMP = 2.0                     # arm treated as clamped here (frame edge), gussets and ramps ignored
HEIGHT, SKIN, RIB = 7.0, 0.8, 1.2
FOOT_U = 4.5                    # foot centre, outward from the motor axis
LEG_H = 12.0


def trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) * np.diff(x)) / 2)


def half_width(u):
    t = u / ARM_LEN
    if t < 0.35:
        return 5 - 1.2 * sin(t / 0.35 * pi / 2)
    if t < 0.7:
        return 3.8 - 0.4 * (t - 0.35) / 0.35
    return 3.4 + 0.1 * min(t - 0.7, 0.3) / 0.3


def section(w, closed=False):
    """Area, I and c for vertical bending, I and c for sideways bending."""
    parts = [(w, SKIN, 0.0, SKIN / 2)]  # width, height, x, y
    top = HEIGHT - SKIN if closed else HEIGHT
    for side in (-1, 1):
        parts.append((RIB, top - SKIN, side * (w - RIB) / 2, (SKIN + top) / 2))
    if closed:
        parts.append((w, SKIN, 0.0, HEIGHT - SKIN / 2))
    area = sum(b * h for b, h, _, _ in parts)
    yc = sum(b * h * y for b, h, _, y in parts) / area
    iv = sum(b * h**3 / 12 + b * h * (y - yc) ** 2 for b, h, _, y in parts)
    il = sum(h * b**3 / 12 + b * h * x**2 for b, h, x, _ in parts)
    return area, iv, max(yc, HEIGHT - yc), il, w / 2


def arm_curve(end, closed, n=800):
    u = np.linspace(CLAMP, end, n)
    # inside the motor holder (last 5.7 mm and beyond) the section is far stiffer than the arm
    rows = np.array([section(2 * half_width(ui), closed) for ui in u])
    stiff = np.where(u > ARM_LEN - 5.7, 20.0, 1.0)
    return u, rows[:, 1] * stiff, rows[:, 2], rows[:, 3] * stiff, rows[:, 4]


def arm_vertical(load_at, e, closed=False):
    """Compliance (mm/N) and stress per newton for a vertical force at u = load_at."""
    u, iv, c, _, _ = arm_curve(load_at, closed)
    m = load_at - u
    return trapz(m**2 / (e * iv), u), float(np.max(m * c / iv * (u <= ARM_LEN - 5.7)))


def arm_sideways(e, closed=False):
    u, _, _, il, c = arm_curve(ARM_LEN, closed)
    m = ARM_LEN - u
    return trapz(m**2 / (e * il), u), float(np.max(m * c / il * (u <= ARM_LEN - 5.7)))


def torsion(e, closed):
    """Torsional stiffness (N.mm/rad), shear stress per N.mm, height of the twist axis."""
    g = e / 2.7
    w = 7.3                                  # average arm width
    length = ARM_LEN - CLAMP
    b, h = w - RIB, HEIGHT - SKIN            # mid-line width and height
    if closed:
        enclosed = b * h
        j = 4 * enclosed**2 / (2 * b / SKIN + 2 * h / RIB)
        return g * j / length, 1 / (2 * enclosed * SKIN), HEIGHT / 2
    h = HEIGHT - SKIN / 2
    j = (w * SKIN**3 + 2 * (HEIGHT - SKIN) * RIB**3) / 3
    cw = h**3 * b**2 * RIB / 12 * (2 * h * RIB + 3 * b * SKIN) / (6 * h * RIB + b * SKIN)
    lam = length * sqrt(g * j / (e * cw))
    restraint = 1 / (1 - 2 * tanh(lam / 2) / lam)   # warping held at both ends
    shear_centre = 3 * h**2 * RIB / (b * SKIN + 6 * h * RIB)
    return g * j / length * restraint, RIB / j, SKIN / 2 - shear_centre


def leg_profile():
    z = np.linspace(-LEG_H, -0.05, 400)
    inner = np.interp(z, [-12, -6.3, -3.4, -1.6, 0], [3.3, 1.6, -0.8, -3.8, -8.5])
    hw = np.minimum(np.interp(z, [-12, -7, -3.5, -1.3, 0], [1, 1.4, 2.1, 3.3, 5.7]), 3.5)
    outer = np.sqrt(5.7**2 - hw**2)
    return z, outer - inner, 2 * hw, (outer + inner) / 2


def leg(e, friction=0.5):
    """Compliance (mm/N) and peak stress per newton of vertical force on one foot."""
    z, a, b, centre = leg_profile()
    area = a * b
    ecc = np.abs(FOOT_U - centre)
    compliance = trapz(ecc**2 / (e * b * a**3 / 12) + 1 / (e * area), z)
    drag = friction * (z + LEG_H)                       # bending from sliding on landing
    radial = 1 / area + (ecc + drag) * 6 / (b * a**2)
    sideways = 1 / area + ecc * 6 / (b * a**2) + drag * 6 / (a * b**2)
    stress = np.maximum(radial, sideways)
    return compliance, float(np.max(stress)), float(-z[np.argmax(stress)])


def impact_force(height, k_total):
    """Peak force from a drop (mm), no damping, rigid floor."""
    w = MASS / 1000 * G9
    return w * (1 + sqrt(1 + 2 * height * k_total / w))


def drop(material, legs, height, closed=False, pad=None):
    """pad: stiffness of a soft pad under each foot, N/mm."""
    e, along, across, _ = MATERIALS[material]
    c_leg, s_leg, _ = leg(e)
    c_arm, s_arm = arm_vertical(ARM_LEN + FOOT_U, e, closed)
    force = impact_force(height, legs / (c_leg + c_arm + (1 / pad if pad else 0)))
    per = force / legs
    return per, along / (s_arm * per), across / (s_leg * per)


def safe_height(material, legs, **change):
    lo, hi = 0.0, 20000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if min(drop(material, legs, mid, **change)[1:]) > 1:
            lo = mid
        else:
            hi = mid
    return lo


def frequencies(material, closed):
    e = MATERIALS[material][0]
    flex, _ = arm_vertical(ARM_LEN, e, closed)
    tip_mass = sum(m for m, _ in TIP) / 1000
    bend = sqrt(1000 / flex / tip_mass) / (2 * pi)
    k_t, _, axis = torsion(e, closed)
    inertia = sum(m / 1000 * (((z - axis) / 1000) ** 2) for m, z in TIP)
    twist = sqrt(k_t / 1000 / inertia) / (2 * pi)
    return bend, twist, k_t


def wall_hit(material, speed, height, closed=False):
    """Motor holder hits a wall sideways at a given height. Returns force and safety factor."""
    e, along, _, _ = MATERIALS[material]
    flex, s_bend = arm_sideways(e, closed)
    k_t, tau, axis = torsion(e, closed)
    lever = height - axis
    k = 1 / (flex + lever**2 / k_t)                       # N/mm at the hit point
    force = speed * sqrt(k * 1000 * MASS / 1000)
    von_mises = sqrt((s_bend * force) ** 2 + 3 * (tau * lever * force) ** 2)
    return force, along / von_mises


if __name__ == "__main__":
    print("1. Arm in flight (one motor)")
    for name, (e, along, _, _) in MATERIALS.items():
        flex, s = arm_vertical(ARM_LEN, e)
        for label, grams in (("hover", MASS / 4), ("full throttle", 50)):
            f = grams / 1000 * G9
            print(f"  {name} {label:14s} {f:4.2f} N  deflection {flex * f:5.3f} mm  stress {s * f:4.2f} MPa  safety {along / (s * f):4.0f}")
    print("\n2. Drop onto the legs (per foot force, safety arm / leg)")
    for name in MATERIALS:
        for legs in (4, 2, 1):
            row = []
            for h in (100, 300, 500, 1000, 2000):
                per, sa, sl = drop(name, legs, h)
                row.append(f"{h / 1000:3.1f} m: {per:5.1f} N {sa:3.1f}/{sl:3.1f}")
            print(f"  {name} {legs} leg(s)  " + "  ".join(row) + f"  | limit {safe_height(name, legs) / 1000:4.2f} m")
        _, _, at = leg(MATERIALS[name][0])
        print(f"  {name} most stressed point of the leg: {at:.1f} mm below the arm")
    print("\n3. Sideways hit on a motor holder (force, safety)")
    for name in MATERIALS:
        for z, label in ((3.5, "level with arm"), (18.0, "top of holder")):
            row = [f"{v} m/s: {wall_hit(name, v, z)[0]:5.1f} N {wall_hit(name, v, z)[1]:3.1f}" for v in (1, 2, 3)]
            print(f"  {name} {label:15s} " + "  ".join(row))
    print("\n4. Open U arm (now) against closed box arm (0.8 mm top skin)")
    for name in MATERIALS:
        for closed in (False, True):
            bend, twist, k_t = frequencies(name, closed)
            hit = wall_hit(name, 2, 18.0, closed)[1]
            print(f"  {name} {'closed' if closed else 'open  '}  twist stiffness {k_t:6.0f} N.mm/rad  "
                  f"first bending {bend:3.0f} Hz  first twisting {twist:3.0f} Hz  holder-top hit 2 m/s safety {hit:3.1f}")
    extra = 4 * (7.3 - 2 * RIB) * SKIN * (ARM_LEN - 9.5) * 1.24e-3
    print(f"  extra mass of the top skin: {extra:.1f} g in PLA")
    print("  drop height limit on 4 legs, metres")
    for name in MATERIALS:
        cases = (("as now", {}), ("closed arm", {"closed": True}), ("soft pads 5 N/mm", {"pad": 5}),
                 ("both", {"closed": True, "pad": 5}))
        print(f"  {name} " + "  ".join(f"{k}: {safe_height(name, 4, **v) / 1000:4.2f}" for k, v in cases))
    print("\n5. Motor clip, 8.5 mm motor in 8.4 bore")
    strain = 1.5 / 2 * (1 / 4.95 - 1 / 5.0)
    for name, (e, along, _, _) in MATERIALS.items():
        print(f"  {name} ring stress {e * strain:3.1f} MPa  safety {along / (e * strain):3.0f}")
    print("\n6. Carrier screws: 4 x M2 nylon carrying the 13 g carrier at 100 g")
    print(f"  {0.013 * G9 * 100 / 4:.1f} N per screw; M2 nylon breaks at roughly 100 N or more")
    print("\n7. Battery choice (hover time, 80 % of capacity, 4 to 6 g/W at 92 g, power ~ mass^1.5)")
    for label, mah, grams in (("600 mAh 802540", 600, 20), ("600 mAh Ovonic", 600, 14), ("660 mAh Overlander", 660, 17.1),
                              ("350 mAh", 350, 10), ("1000 mAh (does not fit)", 1000, 27)):
        total = MASS - 20 + grams
        times = [60 * mah / 1000 * 0.8 / (total / (eff * (MASS / total) ** 0.5) / 3.7 + 0.2) for eff in (4, 6)]
        print(f"  {label:24s} drone {total:5.1f} g  hover {times[0]:3.1f} to {times[1]:3.1f} min  "
              f"thrust/weight {140 / total:3.1f} to {180 / total:3.1f}  full throttle {7.0 / (mah / 1000):2.0f} C")
