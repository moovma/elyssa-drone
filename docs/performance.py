"""Flight and electrical estimates. Change the numbers at the top once parts are weighed and tested."""
MASS = {"4 motors (8523, 6 g listed)": 24, "4 propellers": 2, "battery 1S 600 mAh": 20,
        "Elyssa (estimate)": 10, "carrier PCB + parts (estimate, bone shape)": 10.6, "frame, PLA, optimized arms": 22.3,
        "screws": 1.4, "wires, connector, pins": 4}
THRUST = (35, 45)        # g per motor at full throttle: seller figures, not measured
EFF = (4, 6)             # g of thrust per watt near hover (4-5 measured for 8520 + 55 mm prop)
I_MOTOR = 1.7            # A per motor, full throttle, ~76 mm prop (one listing)
I_STALL = 3.3            # A per motor, blocked (one listing; another claims much more)
I_BOARD = 0.2            # A, Elyssa with Wi-Fi
CAP, USABLE, V = 0.6, 0.8, 3.7
R_PATH = (0.07, 0.12)    # ohm, battery + connector + MOSFET + wires (estimate)

m = sum(MASS.values())
for k, v in MASS.items(): print(f"  {k:34s}{v:6.1f} g")
print(f"total {m:.0f} g (about {m - 2.8:.0f} g with an ABS frame)")
for t in THRUST:
    print(f"thrust {4 * t} g -> thrust/weight {4 * t / m:.2f}, hover at {100 * m / (4 * t):.0f} % of maximum thrust")
for e in EFF:
    i = m / e / V + I_BOARD
    print(f"hover at {e} g/W: {m / e:.1f} W, {i:.1f} A, {60 * CAP * USABLE / i:.1f} min")
full = 4 * I_MOTOR + I_BOARD
print(f"full throttle {full:.1f} A = {full / CAP:.1f} C, {60 * CAP * USABLE / full:.1f} min")
print(f"all motors blocked {4 * I_STALL:.1f} A = {4 * I_STALL / CAP:.0f} C")
for r in R_PATH:
    print(f"voltage drop at full throttle with {r} ohm: {full * r:.2f} V")
print(f"AO3400A at 40 mohm: {I_MOTOR ** 2 * 0.04:.2f} W running, {I_STALL ** 2 * 0.04:.2f} W blocked")
print(f"power switch AON7407 at 13 mohm: {full ** 2 * 0.013:.2f} W")
def width_mm(i, rise=10, oz=1):  # IPC-2221, outer layer
    area = (i / (0.048 * rise ** 0.44)) ** (1 / 0.725)
    return area / (1.37 * oz) * 0.0254
print(f"track width 10 C rise, 1 oz: total {width_mm(full):.1f} mm, per motor {width_mm(I_MOTOR):.1f} mm; 2 oz total {width_mm(full, oz=2):.1f} mm")
i_chg = 540 / 1000
print(f"charge current (R60 = 1k) {i_chg:.2f} A = {i_chg / CAP:.1f} C, about {CAP / i_chg * 1.3:.1f} h from empty")
print(f"motor duty limit on a full battery: {100 * 3.7 / 4.2:.0f} %")
