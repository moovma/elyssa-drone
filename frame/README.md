# Frame (concept B: sandwich)

Stack, from bottom to top: **carrier PCB** (41 x 70 mm, wider than Elyssa) - **battery and PLA frame** - **Elyssa**.
The header on the right joins the two boards; two M2 screws on the left clamp the whole stack.

Onshape document "Elyssa drone frame":
https://cad.onshape.com/documents/a66953be84fbc9ceb7568162/w/facfee4596c5d66e566c80a1/e/799bdfde029085fb88bcdcf9

- `Feature Studio 1`: the script (copy in `elyssa_frame.fs`).
- `Part Studio 1`: "Elyssa drone frame" (one part) and "Elyssa fit check" (boards, battery, motors,
  propellers as simplified blocks). Suppress the fit check before exporting STL.

## Main dimensions (mm, Z = 0 at the top of the carrier)

| Item | Value |
|---|---|
| Board-to-board gap | 11.0: carrier top face to Elyssa bottom face (8.5 female header + 2.5 pin header plastic) |
| Overall board stack | 14.2: carrier bottom face to Elyssa top face (1.6 mm boards, without parts) |
| Arm roots | curved into the frame edges; walls and beams 7 high, arms 8 high |
| Battery space | 49.6 x 25 x 8.5 at most (1S LiPo, 25C or more) |
| Motor centres | (±52, ±52), 147 diagonal |
| Propellers | up to 75 |
| Arms | closed tube from the topology optimization, 8 high, 9 to 10.8 wide, 1.2 walls (slicer) |
| Motor holder | 8.4 inside (adjustable), 11.4 outside, 18 high (covers 73 % of the motor), side slit |
| Legs | part of the frame: 12 below it, 3.2 x 4 tip, tapering up into the arm |
| Ramps | solid, curve from the top of each motor holder (18) down to the arm (8) |
| Left screws | 2 x M2 x 18 nylon with nylon lock nuts, through everything |
| Carrier PCB | bone shape, see `../carrier/carrier_outline.png` |
| Carrier screws | 4 x M2 x 6 steel self-tapping, from below into 1.7 pilot holes at (+-18.2, +-32) from board centre |

## Fit check result

27 parts checked for overlap: only the 4 motors in their holders (intended press fit, 8.5 in 8.4).
It uses simplified blocks, not the real Elyssa STEP model.

The fit check also draws a simplified Elyssa on top of the board (chips, buttons, LEDs, Qwiic connector,
header pins, antenna; positions from `elyssa_v5.kicad_pcb`, heights approximate). These are for looks and
are not included in the overlap check.

## Strength of materials (`rdm_arm.py`, one arm, beam theory)

| | Concept A (solid 7 x 4) | Concept B (ribbed) |
|---|---|---|
| Arm mass | 1.55 g | 1.16 g |
| Deflection at full thrust | 0.13 mm | 0.04 mm |
| Crash stress, safety factor | 39.8 MPa, 1.1 | 27.7 MPa, 1.6 |
| First bending frequency | 107 Hz | 194 Hz |

Assumptions: printed PLA E = 3 GPa, strength 45 MPa; 50 g thrust per motor; crash = 85 g drone stopped
at 20 g on one arm. The calculation uses a straight taper from 10 to 7 wide. It does not cover the arm
root joint, the motor holder, side impacts, or a finite element study.

Frame volume 14.1 cm3 (about 17.5 g in solid PLA, 14.7 g in ABS; concept A was about 16 g).
Frame centre of mass: 0.2 mm left, 1.1 mm forward of centre.
The curved roots, ramps and legs are not in the strength calculation.

## Optimized arms

The arms are now closed tubes from a topology optimization (see `docs/rdm_report.md`).
Frame volume 22.9 cm3 in the CAD; printed with 3 walls and 15 % infill about 22 g in PLA, 19 g in ABS.
The strength table above is for the earlier open arm.

## Printing

Frame upright, 3 walls, 15 % infill, **with tree supports** (the legs hang 12 mm below it). Not printed yet. Print one motor holder first
to check the fit.

`elyssa_in_drone.step`: Elyssa with its header, already at its place in the frame coordinates (import it
into the Onshape document). It has a 0.4 mm speck at header pin 1 that the exporter needs.

Drawing: `frame_2d_B.png` / `.pdf` (made by `frame_2d_B.py`).
`frame_2d.*` and `elyssa_frame_A.fs` are the earlier concept A.
