# Elyssa drone: setup and tuning, fastest path (about 30 minutes)

Tuning is live: open the phone page, press **TUNE**, move a slider, the drone changes at once.
Press **SAVE** when it flies well. No re-upload. **DEFAULTS** goes back to the starting values.

## 0. Upload (once)
Arduino IDE, board **Moovma > Elyssa**, open `elyssa_flight.ino`, Upload.
Bridge **JP3** on Elyssa for the battery reading (or set `BATTERY_SENSE 0` in `config.h`).

## 1. Bench checks, PROPS OFF (5 min)
Serial Monitor at 115200 baud, with USB only, no battery needed for the IMU check.

1. Type `imu` and tilt the drone:
   - right side down: **roll +**, nose up: **pitch +**, turn nose right: **yaw +**.
   - Wrong sign or wrong axis: change `AX_*` / `SG_*` in `config.h` and upload again. This is the
     only setting that needs an upload, and it must be right before flying.
2. Battery plugged in. Type `m1 20`, `m2 20`, `m3 20`, `m4 20`. Each motor spins 2 s. Check:
   - the right motor turns (M1 front right, M2 front left, M3 rear left, M4 rear right),
   - M1 and M3 turn counter-clockwise seen from above, M2 and M4 clockwise,
   - the propeller type matches the spin direction, and the air blows **down**.

## 2. First hover, in your hand (10 min)
Hold the drone from below by the frame, arm in the air, over grass. Join Wi-Fi `Elyssa-Drone`
(password in `config.h`), open `http://192.168.4.1`.

Left stick: throttle up/down (stays where you leave it) and yaw. Right stick: roll and pitch.
Arm: throttle fully down, press ARM. LED white = armed, green = ready, blinking red = battery low.

| What you feel | Slider | Move |
|---|---|---|
| Stick in the middle and it lifts or sinks | **Hover throttle** | until middle stick = floats |
| Fast shaking / buzzing, hot motors | **Roll/pitch P** | down 20 % at a time |
| Soft, wobbles slowly, does not hold its angle | **Roll/pitch P** | up 20 % at a time |
| Holds level, then slowly leans one way | **Roll/pitch I** | up |
| Slow swaying back and forth (1-2 per second) | **Roll/pitch I** | down |
| Overshoots after a quick stick move | **Roll/pitch D** | up a little (too much = hot motors, noise) |
| Spins slowly on its own | **Yaw P**, then **Yaw I** | up |
| Leans one way even with I | **Trim roll / Trim pitch** | the opposite way, a degree at a time |

**The fast method:** raise **Roll/pitch P** until a fast shake starts, then take 30 % off. Raise
**I** until it holds level for 5 s without leaning. Add **D** only if it overshoots. Then yaw. Then trim.
Stop and SAVE as soon as it is calm. Brushed micro quads need little D.

## 3. Free flight (10 min)
Low, over grass. If it flies off: press DISARM (motors stop at once), or let go of the phone:
with no command for 0.4 s it lands at a lower throttle and stops after 2.5 s.
It also stops by itself if it tilts over 70° (crash).

**Angle P** sets how quickly it levels (higher = snappier, too high = shakes at level).
**Max angle** sets how far it tilts with full stick (start at 30°, 40° for faster flight).

## Serial commands (disarmed, USB)
`p` list values · `set rp_kp 0.002` change one · `save` keep them · `imu` · `m1 20` motor test
