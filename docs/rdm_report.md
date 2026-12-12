# Frame strength study and battery choice

Calculation: `python frame/rdm_study.py`. Beam theory and energy method, **not** a finite element study,
and nothing has been printed or tested.

## Verdict

| Situation | Can the frame take it? |
|---|---|
| Hover and full throttle | **Yes**, by a wide margin (safety 40 or more) |
| Holding the motors, carrier screws | **Yes** (safety about 10 or more) |
| Soft landing | **Yes** |
| Drop onto its legs from more than about 10 cm on a hard floor | **Not guaranteed** |
| Flying into a wall at 1 m/s or more | **No**, expect a broken arm or holder |

## Assumptions

| | PLA | ABS |
|---|---|---|
| Stiffness E | 3000 MPa | 1900 MPa |
| Strength along layers (arms) | 45 MPa | 30 MPa |
| Strength across layers (legs) | 25 MPa | 18 MPa |
| Softens near | 55 C | 90 C |

Drone 92 g, full thrust 50 g per motor, frame printed upright (flat layers), 100 % infill.
"Safety" = strength / stress. Below 1 means it is predicted to break.

## 1. Flight

| PLA | Force per arm | Tip deflection | Stress | Safety |
|---|---|---|---|---|
| Hover | 0.23 N | 0.013 mm | 0.33 MPa | 136 |
| Full throttle | 0.49 N | 0.028 mm | 0.72 MPa | 63 |

ABS: 0.044 mm and safety 42 at full throttle. Flying loads will not break or noticeably bend the frame.

## 2. Drop onto the legs (PLA, hard floor)

Safety given as arm / leg.

| Height | 4 legs | 1 leg first |
|---|---|---|
| 0.1 m | 1.1 / 1.4 | 0.6 / 0.7 |
| 0.3 m | 0.7 / 0.8 | 0.3 / 0.4 |
| 0.5 m | 0.5 / 0.6 | 0.3 / 0.3 |
| 1.0 m | 0.4 / 0.4 | 0.2 / 0.2 |

Limit: **0.13 m** flat, 0.03 m on one leg (ABS: 0.09 and 0.02 m). The most stressed point of a leg is
7.5 mm below the arm.

This is pessimistic: no damping, a perfectly rigid floor and no yielding. Real drops are usually
survived from somewhat higher. Use it to compare designs, not as an exact height.

## 3. Sideways hit on a motor holder (PLA)

| Speed | Level with the arm | Top of the holder |
|---|---|---|
| 1 m/s | 0.8 | 0.7 |
| 2 m/s | 0.4 | 0.4 |
| 3 m/s | 0.3 | 0.2 |

Assumes the whole drone is stopped by that one holder. Propellers stick out further and have no guards.

## 4. Weak point found: the open arm twists easily

The arm is a U open at the top. Adding a 0.8 mm top skin (closed box, about 0.6 g in total):

| PLA | Open (now) | Closed |
|---|---|---|
| Twist stiffness | 720 N.mm/rad | 6600 N.mm/rad (9 times) |
| First bending frequency | 241 Hz | 296 Hz |
| First twisting frequency | 96 Hz | 459 Hz |
| Hit at holder top, 2 m/s | 0.4 | 0.8 |

Caution: motor speed is probably 300 to 500 Hz (not measured), so check vibration on the bench with
either arm.

## 5. Improvements, drop limit on 4 legs

| | As now | Closed arm | Soft pads under feet | Both |
|---|---|---|---|---|
| PLA | 0.13 m | 0.13 m | 0.46 m | 0.63 m |
| ABS | 0.09 m | 0.11 m | 0.24 m | 0.36 m |

Soft pads mean about 5 N/mm per foot (a few mm of firm foam or a TPU boot). The foot is tiny, so the
pad must be wider than the foot. Test the real material.

## 6. Other checks

- Motor clip (8.5 mm motor, 8.4 bore): 4.5 MPa, safety 10. Print one holder first: printer tolerance
  matters more than the calculation.
- Carrier screws: 3.2 N each at 100 g of shock. No concern.
- **Heat:** brushed motors can pass 55 C, where PLA softens and the holder may loosen. Print in ABS
  (or PETG, not calculated) if you can. ABS is a bit less strong here but much safer against heat.

## Best battery

**1S LiPo, about 660 mAh, 25C or more, no protection board.**

| Pack | Size (mm) | Mass | Hover time | Thrust / weight |
|---|---|---|---|---|
| **660 mAh 25C** ([Overlander](https://www.overlander.co.uk/660mah-3-7v-1s-25c-lipo-battery.html)) | 44 x 23 x 7 | 17 g | 5.2 to 7.6 min | 1.6 to 2.0 |
| 600 mAh 25C ([Ovonic listing](https://rcdrone.top/products/ovonic-600mah-lipo-battery)) | 41 x 24 x 8 | 14 g | 5.0 to 7.3 min | 1.6 to 2.1 |
| 600 mAh 25C 802540, generic | 40 to 44 x 25 x 8 | up to 20 g | 4.5 to 6.6 min | 1.5 to 2.0 |
| 350 mAh | small | 10 g | 3.1 to 4.6 min | 1.7 to 2.2 |

- The bay is 49.6 x 25 x 8.5 mm: all of these fit by their listed sizes.
- Sizes and masses come from seller listings seen in web search results; weigh and measure yours.
- Full throttle draws about 7 A (11 to 12C). Seller C ratings are optimistic, so keep 25C or more.
- A pack with a protection board may cut power in flight.
- Replace the small plug (rated around 2 A) with soldered leads or a BT2.0-type pigtail.
- Hold the pack with foam tape so it cannot slide out.

## Optimized frame (topology optimization)

Files: `frame/fem.py` (3D finite element solver), `frame/topopt.py` (optimizer), `frame/topopt.png`
(result), `frame/compare_frames.py` and `frame/compare_frames_result.txt` (old against new).

- Optimizer: SIMP, one quarter of the frame, 1 mm cubes, 20 % of the space kept, loads = landing,
  sideways hit at the top of the holder, head-on hit, full throttle. Battery bay, pin headers and
  screw holes kept clear.
- Result: each arm becomes a **closed hollow tube**, material moves to the arm roots and the carrier
  screw corners, and the battery bay sides carry almost nothing. The carrier PCB stays 41 x 70 mm:
  its screws are already where the optimizer puts material.
- Turned into a shape that a basic printer can make: tube 8 mm high, 9 to 10.8 mm wide, walls
  1.2 mm (3 lines of a 0.4 mm nozzle), solid ramps, slimmer legs, no 0.8 mm ribs.

### Old against new, one arm (3D finite elements, strength reduced by 30 % for a basic printer)

| Load | PLA old | PLA new | ABS old | ABS new |
|---|---|---|---|---|
| Full throttle, breaks at | 24 N | 64 N | 16 N | 43 N |
| Landing on a foot | 17 N | 51 N | 12 N | 34 N |
| Side hit, top of holder | 11 N | 55 N | 7 N | 37 N |
| Head-on hit | 128 N | 156 N | 86 N | 104 N |
| Sideways / twist vibration | 153 Hz | 375 Hz | 122 Hz | 299 Hz |

### Mass (Onshape volume 22.9 cm3, arms solid in the CAD)

| | PLA | ABS |
|---|---|---|
| Old frame (100 % infill) | 17.5 g | 14.7 g |
| New frame, 3 walls + 15 % infill in the arms | about 22.3 g | about 18.7 g |

About 5 g more (whole drone about 97 g in PLA) for an arm 3 to 5 times stronger.

### Printing on a basic printer

- Slicer: 3 walls, 4 top and 4 bottom layers, 15 % gyroid infill, layer 0.2 mm.
- Upright, **tree supports** under the legs and arms (the legs hang 12 mm below the arm).
- ABS: enclosure or a box over the printer, brim 5 mm, no fan. PLA: normal settings.
- Print one motor holder first. If the motor is loose or too tight, change "Motor hole diameter"
  (default 8.4 mm) in the Elyssa drone frame feature.
- Hard-floor drops are still limited by the thin legs. Soft pads (foam or TPU) under the feet help most.
