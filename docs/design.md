# Carrier PCB design notes (draft)

## Mechanical (concept B, see ../frame/README.md)

- Outline: **bone shape**, 41.7 x 70.4 mm overall, 23 % less board than the old 41 x 70 rectangle.
  KiCad project with this outline and the 6 holes already on Edge.Cuts: `../carrier_pcb/`
  (schematic empty). Made by `../carrier/carrier_outline.py` then `make_kicad_board.py` (KiCad's Python);
  `carrier_outline.dxf` is the same outline for import elsewhere. The right side stays straight under Elyssa's header; the left side, front and
  rear curve in; the left waist stops at x = -14 so the battery is fully supported.
  Place the `Elyssa_Module` footprint in the middle; its two holes take the left through screws.
- **Balance** (`../carrier/balance.py`): the header rows (about 4 g at x = +14.5) pull the drone to the
  header side. Compensate on the carrier: put the **heavy carrier parts (battery connector, bulk
  capacitor, power button) on the bottom, left of centre, their combined centre near x = -7 mm**
  (zone x -13.5 to -0.5, y -22 to +22). The MOSFETs and resistors are too light to matter.
  Estimated drone centre of mass: x -0.01, y +0.01 mm. Weigh the real parts and rerun the script.
- Hold the battery with foam tape on the carrier.
- Female headers 1 x 11, 8.5 mm high, on the top side.
- Four 2.2 mm corner holes, mirrored left/right and front/rear: from the board centre (+-18.2, +-32).
  From footprint pin 1 in KiCad: (3.73, -4.57), (3.73, 59.43), (-32.67, -4.57), (-32.67, 59.43).
  Steel M2 x 6 self-tapping screws, from below, into the 1.7 mm pilot holes of the printed frame
  (nylon is too soft to cut a thread in PLA or ABS). They are 7 mm or more from the antenna end.
  Keep copper and parts 2.2 mm around them.
- The two through screws (Elyssa holes): M2 x 18 nylon with nylon lock nuts under the carrier
  (stack 14.2 mm + nut). Battery swaps need these two removed.
- **All other parts on the bottom side, 2.5 mm high or less.** The battery sits on the top side.
- Keep the footprint's antenna keepout: no copper under Elyssa's antenna.

## Block diagram

```
1S LiPo --connector--> P-MOSFET switch --> VBAT_SW --+--> 4 x motor + MOSFET driver
                            ^                        +--> bulk capacitors (low profile)
                      latching button                +--> 2 pins up to Elyssa J10 (battery)
```

## Motor driver (x4)

```
VBAT_SW ----+----------+--------+
            |          |        |
          MOTOR    SS34 diode  100 nF      (diode: cathode to VBAT_SW)
            |          |        |
            +----------+--------+---- drain
GPIO --[100R]-------------------+---- gate    AO3400A
                              [10k] 
GND ----------------------------+---- source
```

The 10 k pull-down keeps the motor off while Elyssa boots or is not plugged in.

| Motor | Elyssa pin | GPIO |
|---|---|---|
| M1 front right | IO0 | 1 |
| M2 front left | IO1 | 2 |
| M3 rear left | PWM1 | 14 |
| M4 rear right | IO3 | 4 |

Not PWM2/PWM3 (GPIO47/48): they run from the chip's flash supply, which can be 1.8 V, too low for the
AO3400A gate. Free for later: IO4, IO5, TX, RX, Qwiic SDA/SCL. IO6 = battery sense (JP3). Firmware: `../firmware/elyssa_flight/`.

Start with PWM around 20 kHz.

## Power button

A push button cannot carry the motor current (several amps), so it only drives the gate of a
P-channel MOSFET:

- source = battery +, drain = VBAT_SW
- 100 k from gate to source (off by default)
- latching push button from gate to GND (pressed = on)

Candidate: AON7407. Check on its datasheet: at least 15 A, low RDS(on) at VGS = -2.5 V.

## Powering Elyssa

- Elyssa's header has **no battery pin**: `VIN_5V` is USB 5 V. Power it through its **J10** holes
  (pin 1 = battery +, pin 2 = GND) with two straight pins or wires up from the carrier.
- J10 pin 2 is very close to the microSD socket under Elyssa (0.3 mm inside its drawn outline, about 0.6 mm
  from its nearest pad edge in x): check on the real board before soldering, then check for shorts with a meter.
- The battery connector must carry the motor current (not JST-PH, rated about 2 A) and must be small.
  XT30 does not fit in this stack: choose a BT2.0-type or solder the battery leads.
- Charge through Elyssa's USB with the power button **on**: swapping the battery needs the 2 screws removed.

## Battery voltage

Bridge **JP3** on Elyssa: IO6 (GPIO7) then reads battery / 2. Use it for a low-battery landing.

## Risk to test early: reset when the motors start

Motors pull the battery voltage down, and Elyssa's 3.3 V regulator has little margin on one cell.
Use a high-discharge battery (25C or more), the bulk capacitor, short wide power traces, and test all
4 motors at full throttle (props off, then held down) before flying.

## Layout rules

- Elyssa's IMU is about 3 mm from the board centre, which is the centre of the frame.
- Motor current paths: wide copper (2 oz if possible), away from the header signals.
- One solid ground plane; motor MOSFETs close to the motor connectors.
- Keep the area under and around the ESP32 antenna free of copper and battery.

## Weight estimate (weigh the real parts)

| Part | Estimate |
|---|---|
| 4 x 8523 motors | 24 g |
| 1S LiPo 600 mAh | 20 g |
| Elyssa + carrier PCB | 20 g |
| Frame, props, wires, screws | 25 g |
| **Total** | **about 92 g** (see performance.md) |

Thrust, flight time and electrical figures: [performance.md](performance.md).
