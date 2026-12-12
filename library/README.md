# Elyssa KiCad library

Symbol, footprint and 3D model of the [Moovma Elyssa](https://github.com/moovma/Elyssa-dev-board)
dev board (v5), to plug it into your own PCB. Made with KiCad 10. License: MIT.

| File | Content |
|---|---|
| `Elyssa.kicad_sym` | Symbol, 22 pins named like the silkscreen, with GPIO numbers |
| `Elyssa.pretty/Elyssa_Module.kicad_mod` | Through-hole footprint: 22 pads, 2 mounting holes, board outline |
| `3dmodels/Elyssa.step` | 3D model of the board, exported from its KiCad design |

## Install

1. Download this whole folder.
2. **Preferences → Configure Paths**: add `ELYSSA_LIB` = the folder's path (needed for the 3D model).
3. **Preferences → Manage Symbol Libraries**: add `Elyssa.kicad_sym` with the nickname `Elyssa`.
4. **Preferences → Manage Footprint Libraries**: add `Elyssa.pretty` with the nickname `Elyssa`.

## Where things are

Seen from above, with the header pins on the right. The footprint draws each of these on silkscreen.

| Part | Position | On your PCB |
|---|---|---|
| Wi-Fi / Bluetooth antenna | top end, printed trace (marked `ANT >` on the 3D model) | The footprint has a **keepout**: no copper, tracks, vias or pads under it. Also keep metal and batteries away; best is to let this end overhang your board edge. |
| USB-C | middle of the left edge | Leave room for the plug: do not put tall parts next to this edge. |
| microSD socket | bottom end, **under** Elyssa (dashed outline) | The card goes in from the bottom end: keep that side clear. |
| RESET / BOOT buttons | left edge, above / below USB-C | Keep reachable. |
| Qwiic connector | bottom end, top side | Leave room for the cable. |

## Mechanical

- Board 32.05 x 70.05 mm, 1.6 mm thick.
- One row of header pins, 2.54 mm pitch, 24 positions with positions 12 and 13 empty (22 pins).
- Pin 1 (GND) is the footprint origin.
- Two mounting holes (2.2 mm in the footprint), on the side opposite the header.
- The 3D model sits 2.54 mm above your PCB (pin header plastic). The microSD slot is under Elyssa:
  do not place tall parts below it.
- USB-C sticks out about 1 mm on the side opposite the header.

## Power rules

- `VIN_5V` is wired to USB: never power it while USB is plugged in.
- 3.3 V logic, not 5 V tolerant. Keep each GPIO under about 20 mA.
- The battery connector (J10) is not fitted on the assembled board and is not in the 3D model.

## Regenerate

```
python ../tools/make_library.py
```

rewrites the symbol and footprint. The STEP file comes from `kicad-cli pcb export step` on the Elyssa
v5 board, with the user origin on header pin 1 (`--user-origin 162.705x63.44mm --subst-models --no-dnp
--include-pads --include-silkscreen --include-soldermask`; tracks are left out). It was exported from a
copy of the board where the antenna drawing is repeated on silkscreen, the `ANT >` label is added and
the Qwiic connector model is corrected, so a plain re-export will not include those three.
