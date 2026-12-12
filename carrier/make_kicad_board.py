"""Write carrier_pcb/elyssa_drone_carrier.kicad_pcb with everything that comes from the drone design:
outline, Elyssa header and holes, 4 frame screw holes, battery power pins, and placeholder drawings
(battery, frame contact, heavy parts zone, motor wire exits). No electrical parts.

Run with KiCad's Python, after carrier_outline.py (it writes carrier_outline.json).
Frame origin = (100, 100) mm in KiCad. KiCad Y points down: the drone front (antenna) is at the top.
"""
import json

import pcbnew

ROOT = "C:/Users/bejao/Desktop/Desktop/drone based on elyssa/"
OUT = ROOT + "carrier_pcb/elyssa_drone_carrier.kicad_pcb"
STOCK = "C:/Program Files/KiCad/10.0/share/kicad/footprints/"
DATA = json.load(open(ROOT + "carrier/carrier_outline.json"))
CX, CY = 100.0, 100.0
mm = pcbnew.FromMM


def p(x, y):
    return pcbnew.VECTOR2I(mm(CX + x), mm(CY - y))


board = pcbnew.BOARD()
board.GetDesignSettings().SetBoardThickness(mm(1.6))


def shape(kind, layer, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(kind)
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)
    return s


def line(layer, a, b, width=0.1):
    s = shape(pcbnew.SHAPE_T_SEGMENT, layer, width)
    s.SetStart(p(*a))
    s.SetEnd(p(*b))


def rect(layer, x0, x1, y0, y1, width=0.1):
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        line(layer, a, b, width)


def circle(layer, x, y, r, width=0.1):
    s = shape(pcbnew.SHAPE_T_CIRCLE, layer, width)
    s.SetCenter(p(x, y))
    s.SetEnd(p(x + r, y))


def text(layer, x, y, words, size=0.8, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(words)
    t.SetLayer(layer)
    t.SetPosition(p(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.15))
    if mirror:
        t.SetMirrored(True)
    board.Add(t)


def footprint(lib, name, ref, value, x, y, angle=0):
    fp = pcbnew.FootprintLoad(lib, name)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(p(x, y))
    if angle:
        fp.SetOrientationDegrees(angle)
    board.Add(fp)
    return fp


# outline
pts = DATA["outline"]
for a, b in zip(pts[:-1], pts[1:]):
    line(pcbnew.Edge_Cuts, a, b)

# Elyssa footprint: origin = header pin 1, at (14.473, 27.43) in frame coordinates.
# Brings the 24 header pads (female sockets go here), Elyssa's 2 screw holes and the antenna keepout.
u1 = footprint(ROOT + "library/Elyssa.pretty", "Elyssa_Module", "U1", "Elyssa (female headers 1x11, 8.5 mm)", 14.473, 27.43)
# Elyssa sits 11 mm above the carrier: its outline goes to F.Fab and its courtyard to Cmts.User here,
# so they do not clash with the carrier edge, holes and pins in the design rule check
for item in u1.GraphicalItems():
    if item.GetLayer() == pcbnew.F_SilkS:
        item.SetLayer(pcbnew.F_Fab)
    elif item.GetLayer() == pcbnew.F_CrtYd:
        item.SetLayer(pcbnew.Cmts_User)
u1.Reference().SetLayer(pcbnew.F_Fab)

# 4 frame screws (steel M2 x 6 self-tapping from below)
for k, (x, y) in enumerate([(18.2, 32), (-18.2, 32), (-18.2, -32), (18.2, -32)]):
    h = footprint(STOCK + "MountingHole.pretty", "MountingHole_2.2mm_M2", f"H{k + 1}", "M2 x 6 to frame", x, y)
    h.Reference().SetLayer(pcbnew.F_Fab)       # the corner lobes are too small for silkscreen text

# battery power up to Elyssa J10: pin 1 = battery +, pin 2 = GND, 2.0 mm pitch
j = footprint(STOCK + "Connector_PinHeader_2.00mm.pretty", "PinHeader_1x02_P2.00mm_Vertical",
              "J1", "to Elyssa J10 (1 = BAT+, 2 = GND)", -11.455, -26.84, 90)
pads = sorted(j.Pads(), key=lambda q: q.GetNumber())
dx = pcbnew.ToMM(pads[1].GetPosition().x - pads[0].GetPosition().x)
if dx < 0:                                     # pin 2 must be at +x (towards the centre)
    j.SetOrientationDegrees(-90)

# placeholder drawings ------------------------------------------------------------------
dw, cm = pcbnew.Dwgs_User, pcbnew.Cmts_User

# battery on the top side
rect(dw, -13.9, 11.1, -24.3, 25.3, 0.15)
text(dw, -1.4, 2.0, "BATTERY 1S (top side)")
text(dw, -1.4, 0.0, "49.6 x 25 x 8.5 max, foam tape")

# where the printed frame sits on the board (top side): no parts on top here
frame = [(-15.8, -14.2, -33.5, 31), (11.4, 12.8, -33.5, 31), (-15.8, 12.8, 25.5, 26.7), (-15.8, 12.8, -25.6, -24.5),
         (-19, 19, 29, 34.7), (-19, 19, -34.7, -32.6), (16.4, 19, -34.7, 34.7), (-19, -16.4, -34.7, 34.7),
         (11.4, 19, -3.9, 0.3), (-19, -14.2, -3.9, 0.3)]
for x0, x1, y0, y1 in frame:
    rect(cm, x0, x1, y0, y1, 0.05)
for x, y, r in [(-13.1, 32, 2.4), (-13.1, -32, 2.4), (18.2, 32, 2.2), (-18.2, 32, 2.2), (18.2, -32, 2.2), (-18.2, -32, 2.2)]:
    circle(cm, x, y, r, 0.05)
text(cm, 0, 37.5, "FRAME sits on the top side (thin outlines): only the female headers on top")

# heavy parts zone on the bottom (balance, see carrier/balance.py)
rect(pcbnew.B_Fab, -13.5, -0.5, -22, 22, 0.15)
text(pcbnew.B_Fab, -7, 6, "HEAVY PARTS HERE", 0.8, True)
text(pcbnew.B_Fab, -7, 4.6, "connector, bulk cap,", 0.7, True)
text(pcbnew.B_Fab, -7, 3.4, "power button", 0.7, True)
text(pcbnew.B_Fab, -7, 2.2, "centre near x = -7", 0.7, True)
text(cm, 0, -37.5, "BOTTOM: all electrical parts, 2.5 mm high max. Keep 2.2 mm around the M2 holes.")

# motor wire exits at the arm roots (arms point to the motors at (+-52, +-52))
for name, (x, y), (tx, ty) in [("M1 front right, IO0", (17.7, 32.5), (22, 37)), ("M2 front left, IO1", (-17.7, 32.5), (-22, 37)),
                               ("M3 rear left, PWM1", (-17.7, -32.5), (-22, -37)), ("M4 rear right, IO3", (17.7, -32.5), (22, -37))]:
    line(dw, (x, y), (x + (tx - x) * 0.8, y + (ty - y) * 0.8), 0.15)
    text(dw, tx + (6 if tx > 0 else -6), ty + (1 if ty > 0 else -1), name + " wires")
text(dw, 0, 40, "Diagonal motors spin the same way: M1 + M3 one way, M2 + M4 the other")
text(dw, 0, 42, "FRONT (antenna)", 1.2)

board.Save(OUT)
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or pad.GetNumber() in ("1", "2") and fp.GetReference() == "J1":
            q = pad.GetPosition()
            print(fp.GetReference(), pad.GetNumber() or "hole", round(pcbnew.ToMM(q.x) - CX, 2), round(CY - pcbnew.ToMM(q.y), 2))
print("saved", OUT)
