"""Generate the Elyssa KiCad symbol and footprint (Elyssa v5 geometry).

Run with any Python 3:
    python make_library.py
The 3D model library/3dmodels/Elyssa.step must already exist (see library/README.md).
"""
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "library"

PITCH = 2.54
STANDOFF = 2.54  # height of the pin header plastic under Elyssa

# (pin number, silkscreen name, GPIO, electrical type, header position 0..23)
# Positions 11 and 12 are empty on the real board.
PINS = [
    (1, "GND", None, "power_in", 0),
    (2, "TX", 43, "bidirectional", 1),
    (3, "RX", 44, "bidirectional", 2),
    *[(4 + i, f"IO{i}", 1 + i, "bidirectional", 3 + i) for i in range(7)],
    (11, "+3V3", None, "power_out", 10),
    (12, "GND", None, "passive", 13),
    (13, "PWM1", 14, "bidirectional", 14),
    (14, "PWM2", 47, "bidirectional", 15),
    (15, "PWM3", 48, "bidirectional", 16),
    (16, "MISO", 37, "bidirectional", 17),
    (17, "CLK", 36, "bidirectional", 18),
    (18, "MOSI", 35, "bidirectional", 19),
    (19, "CS", 34, "bidirectional", 20),
    (20, "SCL", 9, "bidirectional", 21),
    (21, "SDA", 8, "bidirectional", 22),
    (22, "VIN_5V", None, "passive", 23),
]

# Relative to header pin 1, from elyssa_v5.kicad_pcb
BOARD = (-30.50, -7.605, 1.55, 62.445)  # x0, y0, x1, y1
HOLES = [(-27.573, -4.570), (-27.567, 59.427)]
ANTENNA = (-18.88, -7.03, -3.23, -0.93)  # PCB trace antenna, top side
KEEPOUT = (-23.50, -12.00, 1.55, -1.40)  # no copper on your PCB here
USB = (-31.98, 22.67, -24.32, 32.19)     # USB-C receptacle, top side
SD = (-23.88, 45.27, -5.06, 62.40)       # microSD socket, bottom side


def font(size=1.27, thick=None):
    t = f" (thickness {thick})" if thick else ""
    return f"(effects (font (size {size} {size}){t}))"


def symbol():
    out = []
    for num, name, gpio, etype, _ in PINS:
        label = f"{name}/GPIO{gpio}" if gpio is not None else name
        y = 12.7 - (num - 1 if num <= 11 else num - 12) * PITCH
        x, angle = (-17.78, 0) if num <= 11 else (17.78, 180)
        out.append(
            f'      (pin {etype} line (at {x} {y:.2f} {angle}) (length 2.54)\n'
            f'        (name "{label}" {font()}) (number "{num}" {font()}))'
        )

    def prop(key, value, y, hide=False):
        h = " (hide yes)" if hide else ""
        return f'    (property "{key}" "{value}" (at 0 {y} 0){h} {font()})'

    props = "\n".join([
        prop("Reference", "U", 17.78),
        prop("Value", "Elyssa", -17.78),
        prop("Footprint", "Elyssa:Elyssa_Module", -20.32, True),
        prop("Datasheet", "https://github.com/moovma/Elyssa-dev-board", -22.86, True),
        prop("Description", "Moovma Elyssa v5 dev board (ESP32-S3FN8), 22-pin 2.54 mm header", -25.4, True),
        prop("ki_keywords", "elyssa moovma esp32-s3 module", -27.94, True),
    ])
    text = (
        '(kicad_symbol_lib (version 20241209) (generator "make_library")\n'
        '  (symbol "Elyssa" (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
        f"{props}\n"
        '    (symbol "Elyssa_0_1"\n'
        "      (rectangle (start -15.24 15.24) (end 15.24 -15.24)\n"
        "        (stroke (width 0.254) (type default)) (fill (type background))))\n"
        '    (symbol "Elyssa_1_1"\n' + "\n".join(out) + ")))\n"
    )
    (LIB / "Elyssa.kicad_sym").write_text(text, encoding="utf-8", newline="\n")


def line(x0, y0, x1, y1, layer, width, style="solid"):
    return (f'  (fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
            f'(stroke (width {width}) (type {style})) (layer "{layer}"))')


def rect(x0, y0, x1, y1, layer, width, style="solid"):
    return [line(x0, y0, x1, y0, layer, width, style), line(x1, y0, x1, y1, layer, width, style),
            line(x1, y1, x0, y1, layer, width, style), line(x0, y1, x0, y0, layer, width, style)]


def text(value, x, y, layer, size=1.0, angle=0, justify=""):
    j = f" (justify {justify})" if justify else ""
    return (f'  (fp_text user "{value}" (at {x:.3f} {y:.3f} {angle}) (layer "{layer}")\n'
            f'    (effects (font (size {size} {size}) (thickness 0.15)){j}))')


def keepout(x0, y0, x1, y1):
    return (
        '  (zone (net 0) (net_name "") (layers "*.Cu") (name "Elyssa antenna keepout") (hatch edge 0.5)\n'
        "    (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no)\n"
        "    (keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed)\n"
        "      (copperpour not_allowed) (footprints allowed))\n"
        "    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n"
        f"    (polygon (pts (xy {x0} {y0}) (xy {x1} {y0}) (xy {x1} {y1}) (xy {x0} {y1}))))"
    )


def landmarks():
    """Show where the antenna, USB-C, microSD, buttons and Qwiic are."""
    out = []
    for layer in ("F.SilkS", "F.Fab"):
        out += rect(*ANTENNA, layer, 0.12)
        out += rect(*USB, layer, 0.12)
        out += rect(*SD, layer, 0.12, "dash")
    mid = (ANTENNA[0] + ANTENNA[2]) / 2
    out.append(text("ANTENNA", mid, -4.0, "F.SilkS", 1.5))
    out.append(text("keep copper, metal and battery away", mid, -13.0, "Cmts.User", 0.8))
    out.append(text("USB-C", (USB[0] + USB[2]) / 2, 27.43, "F.SilkS", 1.5, 90))
    mid = (SD[0] + SD[2]) / 2
    out.append(text("microSD socket", mid, 49.0, "F.SilkS", 1.5))
    out.append(text("(under Elyssa)", mid, 52.0, "F.SilkS", 1.2))
    out.append(text("QWIIC", mid, 59.5, "F.SilkS", 1.0))
    out.append(text("RESET", -26.7, 17.76, "F.SilkS", 1.0))
    out.append(text("BOOT", -26.7, 37.40, "F.SilkS", 1.0))
    out.append(keepout(*KEEPOUT))
    return out


def footprint():
    x0, y0, x1, y1 = BOARD
    out = [
        '(footprint "Elyssa_Module" (version 20241229) (generator "make_library") (layer "F.Cu")',
        '  (descr "Moovma Elyssa v5 plugged on a 2.54 mm pin header (22 pins) with 2 mounting holes")',
        '  (tags "elyssa moovma esp32-s3 module")',
        f'  (property "Reference" "U" (at {(x0 + x1) / 2:.2f} {y0 - 1.8:.2f} 0) (layer "F.SilkS") {font(1, 0.15)})',
        f'  (property "Value" "Elyssa_Module" (at {(x0 + x1) / 2:.2f} {y1 + 1.8:.2f} 0) (layer "F.Fab") {font(1, 0.15)})',
        "  (attr through_hole)",
    ]
    out += rect(x0, y0, x1, y1, "F.Fab", 0.1)
    out += rect(x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, "F.SilkS", 0.12)
    # the USB-C receptacle sticks out about 1 mm past the left edge
    out += rect(x0 - 1.8, y0 - 0.5, x1 + 0.5, y1 + 0.5, "F.CrtYd", 0.05)
    out.append(text("ELYSSA", (x0 + x1) / 2, (y0 + y1) / 2, "F.SilkS", 3.0))
    out += landmarks()
    for num, name, _, _, pos in PINS:
        y = pos * PITCH
        shape = "rect" if num == 1 else "circle"
        out.append(f'  (pad "{num}" thru_hole {shape} (at 0 {y:.3f}) (size 1.7 1.7) (drill 1.0) '
                   '(layers "*.Cu" "*.Mask"))')
        out.append(text(name, -1.6, y, "F.Fab", 0.8, 0, "right"))
    for x, y in HOLES:
        out.append(f'  (pad "" np_thru_hole circle (at {x} {y}) (size 2.2 2.2) (drill 2.2) '
                   '(layers "*.Cu" "*.Mask"))')
    out.append(f'  (model "${{ELYSSA_LIB}}/3dmodels/Elyssa.step" (offset (xyz 0 0 {STANDOFF})) '
               '(scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
    header = "${KICAD10_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x11_P2.54mm_Vertical.step"
    for pos in (0, 13):
        # turned over: plastic under Elyssa, long pins pointing down into the carrier
        out.append(f'  (model "{header}" (offset (xyz 0 {-pos * PITCH:.2f} {STANDOFF})) '
                   '(scale (xyz 1 1 1)) (rotate (xyz 0 180 0)))')
    out.append(")\n")
    path = LIB / "Elyssa.pretty" / "Elyssa_Module.kicad_mod"
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    symbol()
    footprint()
    print("library written to", LIB)
