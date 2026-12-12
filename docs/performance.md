# Performance, battery, parts to buy

All figures are estimates until the parts are weighed and one motor is thrust tested.
Run `python docs/performance.py` after changing a number.

## Best battery

**1S LiPo, 600 mAh, 25C or more, about 41 x 25 x 8 mm** (cell size code 802540).

- Example with published size: [Beez2B 1S 600 mAh 25C, 8 x 25 x 41 mm, 20 g](https://www.mcmracing.com/fr/home/92447-beez2b-beewal02-batterie-lipo-1s-37v-600mah-25c-pour-v120d02s-w100-traxxas-latrax-BEEWAL02).
- It fits the bay (49.6 x 25 x 8.5). Sizes differ between sellers: check before ordering, including the lead exit.
- Common 550 mAh "whoop" packs are about 69 mm long and do **not** fit.
- These packs usually come with a small PH / MX 2.0 plug, rated around 2 A. Motors need up to 7 A:
  solder the leads or change to a BT2.0-type pigtail.
- Charge limit is 4.20 V (Elyssa's BQ24090). A HV (4.35 V) pack works but is only charged to 4.20 V.

## Voltage

| State | Battery voltage |
|---|---|
| Full | 4.20 V |
| Nominal | 3.7 V |
| Land now (while flying) | 3.4 to 3.5 V |
| Never go below (at rest) | 3.0 V |

- Limit motor duty to **88 %** on a full battery (the motors are 3.7 V parts).
- At full throttle the voltage drops about 0.5 to 0.85 V. Near the end of the battery this can reset
  Elyssa. Reduce maximum throttle as the voltage falls, and test it on the bench.
- Bridge JP3 so IO6 reads battery / 2.

## Weight

| Part | g |
|---|---|
| 4 motors 8523 | 24 |
| 4 propellers | 2 |
| Battery | 20 |
| Elyssa | 10 |
| Carrier PCB with parts (41 x 70) | 13 |
| Frame (PLA, solid; ABS is 14.7) | 17.5 |
| Screws, wires, connector, pins | 5.4 |
| **Total** | **about 92 g (89 in ABS)** |

## Thrust, current, flight time

| | Low case | High case |
|---|---|---|
| Thrust per motor | 35 g | 45 g |
| Total thrust | 140 g | 180 g |
| Thrust / weight | 1.5 | 2.0 |
| Hover, share of maximum thrust | 66 % | 51 % |
| Hover current | 6.4 A | 4.3 A |
| Hover time (80 % of 600 mAh) | 4.5 min | 6.6 min |

- Full throttle: about 7 A (12C), about 4 min. All motors blocked: 13 A or more (22C).
- A ratio of 2 or more flies well. 1.5 flies, but is sluggish and has little margin to recover.
- Thrust figures come from sellers, not measurements. Test first: motor + propeller on a kitchen scale,
  propeller blowing upward so the motor pushes down on the scale.
- Charging: 0.54 A through USB (R60 = 1 k), about 1.4 h from empty. Use a charger of 1 A or more.

## Electronics

| Item | Value |
|---|---|
| Motor MOSFET AO3400A | 0.12 W running, 0.44 W blocked: fine |
| Flyback diode SS34 (3 A) | fine |
| Power switch AON7407 | about 0.64 W at 7 A: give it copper |
| Main power track | 4.4 mm in 1 oz, or 2.2 mm in 2 oz (10 C rise) |
| Motor track | 0.8 mm |
| PWM frequency | 20 kHz or more (no whine) |
| Battery wire | 24 AWG or thicker, short |

## What it can do (once firmware is written)

- Hover and fly indoors in self-levelling or rate mode, using Elyssa's IMU.
- Be controlled over Wi-Fi, Bluetooth or ESP-NOW (phone or a second ESP32).
- Warn and land on low battery; log flight data to the microSD card.
- Take extra sensors on Qwiic or the header.

## What it cannot do

- **Fly today:** no firmware yet. The board file lists an LSM6DSV IMU; check the chip fitted and its driver.
- Hold height or position: Elyssa has no barometer, distance sensor or GPS.
  A VL53L1X distance sensor would add low height hold; position hold also needs an optical flow sensor.
- Fly in wind, carry a camera or other payload, or fly much longer than 6 minutes.
- Survive hard crashes: no propeller guards, thin legs.

## Where to buy

| Part | Where | Note |
|---|---|---|
| 8523 motor (Tunisia) | [2B Trading](https://2btrading.tn/robotique/5459-micro-moteur-cc-8523-37v.html), about 8 TND; [other listing](https://2btrading.tn/moteur-servo-pompe/8225-micro-moteur-8523-cc-37v.html), about 11 TND | Prices from search results; the pages would not open for me. One listing says 20 mm long: ask for 8.5 x **23** |
| 8523 motor (abroad) | [Probots](https://probots.co.in/8523-micro-coreless-dc-motor-for-micro-quadcopters.html) (India) | 1.0 mm shaft, 3.5 mm long |
| Propellers 75 mm, 1 mm bore | [Gemfan 75 mm set of 8](https://www.getfpv.com/gemfan-75mm-3-2-blade-toothpick-propeller-1mm-shaft-set-of-8.html) | 4 CW + 4 CCW. Hub is 5 mm thick: check it grips a 3.5 mm shaft |
| Propellers 60 mm (less current) | [Probots pair](https://probots.co.in/propeller-pair-for-8520-coreless-motor-60mm-with-1mm-shaft-orange.html) | less thrust than 75 mm |
| Battery | link above, or any 802540 600 mAh 25C pack | |
| MOSFETs, diodes, headers | LCSC (with JLCPCB), DigiKey, Mouser | |
| Carrier PCB | JLCPCB or similar, 2 oz copper | |

- Buy **2 clockwise and 2 counter-clockwise** motors and propellers, plus spares.
- Some 8523 motors have a 1.2 mm shaft: measure before ordering propellers.

## Frame changes that add little

| Change | Honest value |
|---|---|
| Spline arm outline | mostly looks |
| Cross ribs inside the arms | very small: the open U still twists easily |
| Curved arm roots | looks better; small strength gain, not calculated |
| Ramps up to the motor holders | small stiffness gain |
| Lightening windows | saves about 0.7 g (under 1 %) and weakens the left wall |
| Curved leg shape | looks; the legs are still the weakest part |
| Detailed silkscreen on the library | helps users, not flight |
| "Lighter frame" | no longer true: 17.5 g now, about 16 g for the first solid design |

Worth keeping: the 7 mm ribbed arm (about 3 times stiffer than the first 4 mm arm), the taller motor
holders, the four carrier screws and the battery in the middle.

## Sources

[8520 thrust test stand](https://notblackmagic.com/projects/motor-test-stand/) (efficiency, propellers),
[motor guide with thrust figures](https://electronics.alibaba.com/product/8520-motor-for-drone),
[8523 listing](https://www.amazon.com/Four-Rotor-Aircraft-Coreless-Brushless-Propeller/dp/B0CBR95VB9),
[Probots motor page](https://probots.co.in/8523-micro-coreless-dc-motor-for-micro-quadcopters.html).
