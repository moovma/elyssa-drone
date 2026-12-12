# Make the Elyssa drone fly: steps in order

## A. Today, with Elyssa alone (no carrier needed)
1. Arduino IDE: **Tools > Board > Moovma > Elyssa**. Open `elyssa_flight.ino`, plug Elyssa by USB, **Upload**.
2. Open the Serial Monitor at 115200. Expect `Elyssa drone ready`. LED: blue (calibrating, keep it still)
   then green. Blinking red + "IMU not found" = IMU problem.
3. Type `imu`. Hold Elyssa as it sits in the drone (antenna to the front, header on the right, parts up):
   - right side down -> **roll +**, antenna up -> **pitch +**, turn the antenna to the right -> **yaw +**.
   - If a sign is wrong, flip that `SG_` in `config.h`; if roll and pitch are swapped, swap `AX_X` / `AX_Y`. Upload again.
4. Phone: Wi-Fi **Elyssa-Drone** (password `elyssa123`, change it in `config.h`), open **http://192.168.4.1**.
   You should see the joysticks and the battery/angles live. Tilt Elyssa: the numbers follow.

## B. Build the carrier (KiCad project in `carrier_pcb/`)
5. Draw the electrical parts: 4 x (AO3400A + 100 R + 10 k pull-down + SS34 + 100 nF) on GPIO 1, 2, 14, 4,
   the P-MOSFET power switch and button, battery connector, bulk capacitor. Heavy parts in the marked zone.
6. Order, solder, fit the 2 x 11 female headers. **Bridge JP3** on Elyssa (battery reading).
7. Solder the battery leads to Elyssa **J10** through the carrier pins J1 (pin 1 = BAT+).

## C. First power with motors, PROPS OFF
8. Battery in, USB unplugged. Serial over USB is OK again after plugging it back.
9. Type `m1 20`, `m2 20`, `m3 20`, `m4 20`: the right motor turns, M1/M3 counter-clockwise and M2/M4
   clockwise seen from above. Wrong way = swap that motor's two wires.
10. Arm from the phone (throttle down), raise throttle with props off: Elyssa must **not reset**
    (watch the LED stay white). If it resets: bigger bulk capacitor near J10.

## D. Props on, tune, fly
11. Props: CCW props on M1/M3, CW props on M2/M4, air blowing down.
12. Follow `TUNING.md`: hover throttle, then P, I, D, yaw, trim, all with the sliders, then **SAVE**.
