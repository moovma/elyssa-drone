# Design tour: how the Elyssa drone was designed

A walk through the whole drone, picture by picture, with the reason behind each choice.
Good for learning how a small quadcopter goes from an idea to a flying machine.

---

## 1. The idea: a sandwich around the battery

![How the drone is stacked](images/stack.png)

The drone is four layers, held by screws:

- **Elyssa** on top is the brain: an ESP32-S3 with a motion sensor (IMU) already on the board.
  It plugs into two rows of female headers, so it can be removed and reused in other projects.
- The **battery** (one LiPo cell, 3.7 V) sits in the middle, close to the centre of the drone.
  Heavy things near the centre make the drone easier to balance and turn.
- The **printed frame** carries the four motors at the end of its arms.
- The **carrier PCB** at the bottom holds the electronics that Elyssa cannot do alone: switching
  the motor current (several amps) with MOSFETs, and the power switch.

**Why a sandwich?** Each part does one job, the battery is protected on both sides, and the
whole drone is only about 26 mm thick.

---

## 2. The frame layout

![Frame top and side view](images/frame_layout.png)

- Motors sit on a **104 mm square** (diagonal 147 mm), with **75 mm propellers** (dashed circles).
  The propellers must not touch each other or the body: the size of the frame comes from this.
- The **front** is where Elyssa's antenna is, so Wi-Fi is not blocked by the battery.
- In the side view, the motors are higher than the body so the propellers clear the battery.
- This was the first drawing (concept B). The carrier was later reshaped into a bone (section 5).

---

## 3. Making the arms strong and light: topology optimisation

![Topology optimisation result](images/topology_optimization.png)

We asked the computer: *"where does material actually carry the load?"* (`frame/topopt.py`).

- The program split one arm into small cubes (a finite element model, `frame/fem.py`) and applied
  the real loads: full motor thrust, a hard landing, a side hit and a head-on crash.
- Step by step it removed the cubes that carried almost nothing, keeping 20 % of the material.
- **Result:** material stays at the **top and bottom**, joined by thin walls: a **closed tube**.
  This is the same reason bicycle frames and aircraft wings are hollow tubes: the outside skin
  carries the bending, the middle carries almost nothing.
- We then designed a real tube arm from this result, with walls 1.2 mm thick (3 lines from a
  0.4 mm nozzle, printable on a basic printer).

| Load case (PLA) | Old arm breaks at | Tube arm breaks at |
|---|---|---|
| Full throttle | 23.7 N | 64.2 N |
| Hard landing | 17.3 N | 50.7 N |
| Side hit | 10.8 N | 55.4 N |

Two to five times stronger, for about 5 g more. Details: `frame/compare_frames.py`, [strength report](rdm_report.md).

---

## 4. Balance: why the carrier is not symmetric

A drone must have its **centre of mass exactly in the middle**, or one motor works harder all
the time, heats up, and the drone drifts.

`carrier/balance.py` adds up every part: its mass and where it sits. The result showed one
problem: Elyssa's **pin headers** (about 4 g) are all on one side, which pulled the centre of
mass 0.31 mm to the right.

The fix: the carrier puts its **heavy parts (battery connector, bulk capacitor, power button)
on the left**, around x = -7 mm. New result: the centre of mass is **0.01 mm** from the middle.

---

## 5. The carrier PCB shape

![Carrier outline](images/carrier_outline.png)

- A **bone shape**: wide at the ends where the screws are, narrow in the middle.
  It uses **23 % less board** than a rectangle, so it is lighter (6.9 g).
- The left waist stops exactly under the battery's edge, so the battery is fully supported.
- 6 screw holes: 4 to the frame (M2 steel self-tapping), 2 through Elyssa (M2 nylon).

![Carrier in KiCad](images/carrier_kicad_3d.png)

The KiCad project in `carrier_pcb/` already has this outline, the Elyssa header, the holes and
drawings that show where each part may go. The electrical parts are left for you to draw.

---

## 6. The motors and how the drone turns

![Motor layout](images/motor_layout.png)

A quadcopter has **no moving surfaces**: it steers only by changing the speed of its motors.

- **Climb:** all four motors faster.
- **Roll** (tilt right): the left motors faster than the right motors.
- **Pitch** (nose up): the front motors faster than the rear motors.
- **Yaw** (turn flat): each spinning propeller pushes the frame the opposite way. Diagonal
  motors spin the same way, so normally these pushes cancel. Speeding up one pair (CCW) and
  slowing the other (CW) leaves a push that turns the drone.

The motors are 8523 brushed "coreless" motors (8.5 mm wide, 23 mm long), driven by the carrier's MOSFETs.

---

## 7. The brain: the flight loop

![Flight loop](images/flight_loop.png)

A quadcopter is unstable: without a computer it flips over in less than a second. Elyssa runs
this loop **1000 times per second** (`firmware/elyssa_flight/elyssa_flight.ino`):

1. **Measure** rotation (gyroscope) and gravity (accelerometer) with the IMU on Elyssa.
2. **Estimate** the tilt angles by mixing both (complementary filter).
3. **Compare** with the angle asked by the pilot's stick.
4. **Correct** with a PID controller: P pushes back, I removes slow drift, D brakes overshoot.
5. **Mix** the corrections into four motor powers.

You fly from a phone (Elyssa makes its own Wi-Fi) and tune the PID live with sliders.
Start with [START_HERE](../firmware/elyssa_flight/START_HERE.md), then [TUNING](../firmware/elyssa_flight/TUNING.md).

---

## What to learn from this project

| Topic | Where |
|---|---|
| Finite elements and topology optimisation | `frame/fem.py`, `frame/topopt.py` |
| Beam strength by hand (RDM) | `frame/rdm_study.py`, [rdm_report.md](rdm_report.md) |
| Centre of mass and balance | `carrier/balance.py` |
| Battery choice, flight time, thrust-to-weight | [performance.md](performance.md) |
| PCB outline from code | `carrier/carrier_outline.py`, `carrier/make_kicad_board.py` |
| Parametric CAD (Onshape FeatureScript) | `frame/elyssa_frame.fs` |
| Sensor fusion, PID, motor mixing | `firmware/elyssa_flight/elyssa_flight.ino` |
