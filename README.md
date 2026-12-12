# Drone based on Elyssa

A small brushed quadcopter. Elyssa (ESP32-S3, with its on-board IMU) is the flight controller and
plugs into a carrier PCB that drives 4 motors.

![The Elyssa drone in Onshape](docs/images/cad_iso.png)

**New here? Read the illustrated [design tour](docs/DESIGN_TOUR.md)**: every part of the drone, with the reason behind it.

| Folder | Content | State |
|---|---|---|
| `library/` | Elyssa KiCad symbol, footprint and 3D model, for anyone to use | done |
| `carrier/` | Carrier outline, balance study and the script that builds the KiCad board | done |
| `carrier_pcb/` | Carrier PCB (KiCad): outline, Elyssa header, holes, placeholders. Electrical parts to add | outline done |
| `frame/` | Printed frame (Onshape FeatureScript), topology optimisation, strength studies | modelled, not printed |
| `firmware/elyssa_flight/` | Flight code for Elyssa: phone control, live tuning ([start here](firmware/elyssa_flight/START_HERE.md), [tuning](firmware/elyssa_flight/TUNING.md)) | compiles, not flown |
| `docs/` | [Circuit and design notes](docs/design.md), [parts list](docs/bom.csv), [performance](docs/performance.md), [strength](docs/rdm_report.md) | draft |
| `tools/` | Script that regenerates the Elyssa symbol and footprint | done |

## Steps

1. Library (symbol, footprint, 3D model)
2. Carrier schematic, from `docs/design.md`
3. Carrier layout, then export its STEP
4. Frame in Onshape around that STEP and the motors
5. Flight firmware: motor test (props off), IMU filter, PID, phone control

## License

| What | License | File |
|---|---|---|
| Code: firmware, Python scripts, FeatureScript | MIT | [LICENSE](LICENSE) |
| Hardware: carrier PCB, frame, Elyssa KiCad library | CERN-OHL-P-2.0 | [LICENSE-HARDWARE](LICENSE-HARDWARE) |
| Documentation, drawings and pictures | CC BY 4.0 | [LICENSE-DOCS](LICENSE-DOCS) |

Copyright (c) 2026 Bejaoui Hamza (Moovma). Free to use, change and sell; please credit Elyssa by Moovma.
