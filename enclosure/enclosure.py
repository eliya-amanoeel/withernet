"""withernet enclosure: a snap-fit PETG case for one WT32-ETH01 dongle.

Models (run `cad run enclosure.py` from this folder; each prints its id):

    layout       the board, the USB-C socket and its two leads, no case (fit study)
    assembly     case + board + socket + leads + solder joints, as installed
                 -> export/withernet-assembly.step
    base         the tray, in print orientation (floor on the plate)
                 -> export/base.step, export/base.3mf
    lid_nibe     the snap-on lid and its label inlay ("withernet" / "nibe"), in print
                 orientation (top face on the plate)
                 -> export/lid-nibe.step, export/lid-nibe.3mf
    lid_checkwatt  the same with "checkwatt"
                 -> export/lid-checkwatt.step, export/lid-checkwatt.3mf
    plate_nibe   base + Nibe lid + label on one 256 x 256 plate -> export/withernet-nibe.3mf
    plate_checkwatt  the same for the Checkwatt -> export/withernet-checkwatt.3mf
    plate_both_lids  one base and both lids with their labels
                 -> export/withernet-base-and-both-lids.3mf

Ids are stable (uuid5 of this file's path and the function name), on this computer:

    layout    ef9e8faa-8420-551f-ac71-6e16e61253c8
    assembly  e3c70ca8-5ef2-515b-a44f-b1d4a19a2a70
    base      bbb791b0-e828-5362-9904-7cd4fe945df9
    lid_nibe         76877a2b-9fcf-5bd7-af45-f3cd0bded34d
    lid_checkwatt    72b9b2dc-759b-5af8-9fdf-f0ea882a959e
    plate_nibe       ff59056b-04fc-5d88-9793-971bd10a4654
    plate_checkwatt  c2316ecb-efff-548c-841a-9b19554e45ae

Checks:

    cad model interference "<assembly id>"     # only vendor-internal overlaps expected (8)
    cad run check_fit.py                       # lead clearances and bend radius
    cad model dfm "<base id>" --process printing --technology fdm --material petg \
        --build-volume 256x256x256 --nozzle 0.4 --layer-height 0.2
    cad model dfm "<lid_nibe id>"   (same options; errors expected in the label layers only)
    cad threemf dfm export/withernet-nibe.3mf  (same options; the mesh as the slicer gets it)

Frame: the WT32-ETH01 STEP's own axes, kept for the assembly. PCB bottom at z = 0,
antenna end towards +Y, RJ-45 mouth facing -Y, component side up (+Z). Seen from the top
with the antenna end up, the "left" header row is at -X.
"""

from pathlib import Path

import build123d as bd
from cad import model, step, threemf, xbf
from cad.build123d import memo

HERE = Path(__file__).parent

# --------------------------------------------------------------------------------------
# Adjustable parameters
# --------------------------------------------------------------------------------------
WALL = model.param("wall", 2.0, min=1.2, max=4.0)                # side walls and floor
END_WALL = model.param("end_wall", 2.4, min=1.6, max=2.6)        # RJ-45 end; the USB-C socket snaps into it
LID_T = model.param("lid_thickness", 2.0, min=1.2, max=4.0)
LID_GAP = model.param("lid_clearance", 0.2, min=0.05, max=0.5)   # skirt to wall, per side
SNAP = model.param("snap_depth", 0.4, min=0.2, max=0.8)          # lid snap ridge height
BOARD_GAP = model.param("board_clearance", 0.4, min=0.1, max=1.0)  # PCB edge to wall
RJ45_GAP = model.param("rj45_clearance", 0.25, min=0.1, max=0.6)   # jack to its wall opening, per side
USB_CUT_X = model.param("usb_cut_width", 5.9, min=5.2, max=7.0)    # PLA test plate 2026-12-04: 13.8 x 5.9 fits
USB_CUT_Z = model.param("usb_cut_height", 13.8, min=12.0, max=15.0)  # (usb_cutout_test.py); the clips need it
JACK_RIM_SIDE = model.param("jack_rim_side", 1.0, min=0.4, max=3.0)    # jack support pocket: side rims
JACK_RIM_END = model.param("jack_rim_end", 1.0, min=0.4, max=3.0)      # front wall and back rim
JACK_SLOT_DEPTH = model.param("jack_slot_depth", 0.4, min=0.0, max=2.0)  # front slot of the pocket
JACK_SLOT_WIDEN = model.param("jack_slot_widen", 0.25, min=0.0, max=0.9)  # slot wider than pocket, per side
PIN_SLOT = model.param("pin_slot_width", 2.9, min=2.6, max=3.4)    # Dupont housing 2.54 + clearance
UNDER = model.param("under_board", 3.5, min=2.5, max=6.0)          # floor to PCB bottom (leads, joints)
FONT = "Verdana"                # Arial's pointed "w" leaves sub-0.8 mm walls
FONT_STYLE = bd.FontStyle.REGULAR  # bold tried for the inlay: thicker strokes, thinner gaps; no better
TEXT_SIZE = model.param("label_size", 8.0, min=6.0, max=10.0)
TEXT_DEPTH = model.param("label_depth", 0.6, min=0.4, max=1.0)   # inlay thickness (3 layers)
TEXT_TRACK = model.param("label_tracking", 1.0, min=0.0, max=2.0)  # extra gap between letters
SUB_SIZE = model.param("sublabel_size", 5.5, min=4.0, max=8.0)     # dongle name under "withernet"
LINE_GAP = model.param("label_line_gap", 1.0, min=0.8, max=4.0)    # between the two lines
DONGLES = ("nibe", "checkwatt")                                  # one lid per dongle, its name engraved
WIRE_OD = model.param("wire_od", 1.4, min=1.0, max=2.2)            # socket leads, from the drawing's exit holes
BEND_R = model.param("wire_bend_radius", 3.0, min=1.5, max=6.0)    # centreline radius of every lead bend
FILLET = model.param("corner_radius", 2.0, min=0.5, max=4.0)

# --------------------------------------------------------------------------------------
# WT32-ETH01, measured from "vendor/WT32-ETH01 ESP32/WT32-ESP01 v2.step" (Wireless-Tag v1.4 model, 2021)
# --------------------------------------------------------------------------------------
PCB_X = (-12.0, 13.4)       # PCB solid bounding box
PCB_Y = (-29.26, 24.0)
PCB_T = 1.6                 # PCB solid z 0 .. 1.6
ROW_X = (-10.88, 12.12)     # header pin centres (pad solids x -11.78..-9.98 and 11.22..13.02)
PIN1_Y = 15.12              # pin 1 (antenna end) centre; pitch 2.54, 13 pins to y -15.36
PITCH = 2.54
N_PINS = 13
HDR_TOP = 4.3               # header plastic top (cross-sections: plastic from z 1.6 to ~4.3)
HDR_X = ((-12.15, -9.61), (10.85, 13.39))  # header plastic x extents
PIN_TAIL = -1.29            # pin tails below the PCB
RJ_X = (-7.52, 8.52)        # HY911130A jack body
RJ_Y = (-36.3, -15.0)       # front face at -36.3 (overhangs the PCB end by 7.04)
RJ_Z = (1.50, 15.05)        # body above the PCB (its bottom dips to 1.50 at y -30); THT pins reach z -1.5
RJ_PINS_Y = (-26.88, -16.14)
MODULE_X = (-8.0, 9.0)      # WT32-S1 module (antenna end flush with PCB y 24.0)

# Pinout (datasheet v1.4 top view, antenna up; matches egnor/wt32-eth01 and docs/01-flashing.md)
LEFT_ROW = ["EN", "GND", "3V3", "EN", "CFG", "485_EN", "RXD", "TXD", "GND", "3V3", "GND", "5V", "LINK"]
RIGHT_ROW = ["TXD0", "RXD0", "IO0", "GND", "IO39", "IO36", "IO15", "IO14", "IO12", "IO35", "IO4", "IO2", "GND"]


def pin_y(n):
    """Centre y of header pin n (1 = antenna end)."""
    return PIN1_Y - (n - 1) * PITCH


PIN_5V_Y = pin_y(LEFT_ROW.index("5V") + 1)    # -12.82
PIN_GND_Y = pin_y(LEFT_ROW.index("GND", 9) + 1)  # pin 11, -10.28

# LEDs: not in the vendor STEP. From the datasheet v1.4 top-view photo (scaled by the 2.54 mm
# pin pitch and the 23.0 mm row spacing): three 0603 LEDs 3.8 mm inside the left row, long axis
# along X, RXD0 0.6 mm, TXD0 2.2 mm and POWER 6.6 mm below the module's jack-side edge.
# Against the pins the photo puts that edge at y +0.1 and the STEP at y -1.0, so the STEP's
# module sits ~1.1 mm nearer the jack than on a real board. The stand-ins follow the STEP's
# module (so they fit its model); the lid window spans both positions.
MODULE_EDGE_Y = -1.0        # STEP module solid y min
MODULE_EDGE_PHOTO = 0.1     # same edge measured on the photo
LED_X = ROW_X[0] + 3.8
LED_BELOW_EDGE = {"led_rxd0": 0.6, "led_txd0": 2.2, "led_power": 6.6}   # to LED centre
LEDS = {k: MODULE_EDGE_Y - d for k, d in LED_BELOW_EDGE.items()}
LED_SIZE = (1.6, 0.8, 0.55)

# --------------------------------------------------------------------------------------
# USB-C panel socket (2-wire, snap-in), from the seller's drawing in vendor/usbc female chassis/
# No STEP exists: modelled as a stand-in from these numbers.
# --------------------------------------------------------------------------------------
USB_FLANGE = (15.6, 8.2, 2.0)   # long axis, short axis, thickness (R1 edge)
USB_BODY = (12.0, 5.2)          # behind the flange
USB_DEPTH = 12.5                # flange front to body end
USB_LATCH_SPAN = 15.5           # latch tips, 2.6 behind the flange (4.6 - 2.0)
USB_LATCH_GAP = 2.6
USB_WIRE_PITCH = 3.6            # wire exits along the long axis
# Placement: upright (long axis vertical) in the RJ-45 end wall, beside the jack on the -X side.
USB_X = -14.7                   # body x -17.3..-12.1: clear of the PCB edge (-12.0)
USB_Z = 7.0                     # flange z -0.8..14.8, latches z -0.75..14.75

# --------------------------------------------------------------------------------------
# Case envelope
# --------------------------------------------------------------------------------------
IN_X = (-17.9, PCB_X[1] + BOARD_GAP)          # left side leaves room for the socket body and leads
IN_Y = (RJ_Y[0] + END_WALL, PCB_Y[1] + BOARD_GAP)
FLOOR_Z = -UNDER                               # inner floor
TOP_Z = RJ_Z[1] + 0.1                          # wall top = lid underside; the lid holds the jack down
OUT_X = (IN_X[0] - WALL, IN_X[1] + WALL)
OUT_Y = (RJ_Y[0], IN_Y[1] + WALL)              # jack front flush with the outer face
OUT_Z = (FLOOR_Z - WALL, TOP_Z)
SKIRT_T, SKIRT_H = 1.2, 3.5
SNAP_Z = TOP_Z - 2.0                           # snap ridge centre height
LID_TOP = TOP_Z + LID_T

SLOT_Y = (pin_y(1) + PITCH / 2 + 0.25, pin_y(N_PINS) - PITCH / 2 - 0.25)
LED_WIN = (LED_X - 1.2, LED_X + 1.2, LEDS["led_power"] - 1.0,
           MODULE_EDGE_PHOTO - LED_BELOW_EDGE["led_rxd0"] + 1.0)


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def named(shape, label, color=None):
    shape.label = label
    if color:
        shape.color = bd.Color(color)
    return shape


# --------------------------------------------------------------------------------------
# Parts that are not ours
# --------------------------------------------------------------------------------------
@memo
def board():
    wt32 = xbf.read(HERE / "vendor/wt32-eth01.xbf")
    wt32.label = "wt32-eth01"
    return wt32


@memo
def leds():
    out = []
    for name, y in LEDS.items():
        led = bd.Pos(LED_X, y, PCB_T + LED_SIZE[2] / 2) * bd.Box(*LED_SIZE)
        out.append(named(led, name, "white"))
    return out


@memo
def usbc_socket():
    """Stand-in for the 2-wire snap-in USB-C socket, upright in the end wall."""
    long_, short, t = USB_FLANGE
    front = RJ_Y[0]
    # Built along -Y with its long axis on Z.
    flange = bd.extrude(bd.Plane.XZ * bd.SlotOverall(long_, short, rotation=90), amount=t)
    flange = bd.fillet(flange.edges().filter_by(bd.Axis.Y, reverse=True), 0.9)
    body = bd.extrude(bd.Plane.XZ * bd.RectangleRounded(USB_BODY[1], USB_BODY[0], 1.2),
                      amount=-(USB_DEPTH - t))
    mouth = bd.extrude(bd.Plane.XZ.offset(t) * bd.SlotOverall(8.94, 3.26, rotation=90), amount=-6)
    latches = []
    for sgn in (1, -1):
        tip = sgn * USB_LATCH_SPAN / 2
        root = sgn * USB_BODY[0] / 2
        prof = bd.Polyline((USB_LATCH_GAP, root), (USB_LATCH_GAP, tip), (USB_LATCH_GAP + 5.4, root),
                           close=True)
        latch = bd.extrude(bd.Plane.YZ.offset(-1.5) * bd.make_face(prof), amount=3.0)
        latches.append(latch)
    sock = flange + body + latches - mouth
    sock = bd.Pos(USB_X, front, USB_Z) * sock
    return named(sock, "usb-c-socket (stand-in)", "black")


def _lead_path(points):
    return bd.FilletPolyline(*points, radius=BEND_R)


LEAD_Z = -2.2      # lead centreline under the board (top 0.7 below the pin tails' -1.29... at -1.5)
LEAD_START_Y = RJ_Y[0] - USB_FLANGE[2] + USB_DEPTH   # socket body end, y -25.8
LEADS = {
    # 5V (red) leaves the lower exit, drops early, runs under the board to pin 12's tail.
    "lead-5v": ("red", [
        (USB_X, LEAD_START_Y, USB_Z - USB_WIRE_PITCH / 2),
        (USB_X, -22.3, USB_Z - USB_WIRE_PITCH / 2),
        (USB_X, -22.3, LEAD_Z),
        (USB_X, PIN_5V_Y, LEAD_Z),
        (ROW_X[0], PIN_5V_Y, LEAD_Z),
    ]),
    # GND (black) leaves the upper exit, runs over the 5V lead, drops at pin 11 and turns in.
    "lead-gnd": ("black", [
        (USB_X, LEAD_START_Y, USB_Z + USB_WIRE_PITCH / 2),
        (USB_X, PIN_GND_Y, USB_Z + USB_WIRE_PITCH / 2),
        (USB_X, PIN_GND_Y, LEAD_Z),
        (ROW_X[0], PIN_GND_Y, LEAD_Z),
    ]),
}
JOINT_D, JOINT_Z = 2.4, (LEAD_Z - WIRE_OD / 2, 0.0)


@memo
def solder_joints():
    """Solder fillet around each pin tail on the underside, wrapping the lead's end."""
    hdr = [c for c in board().children if c.label.startswith("13WayHeader")]
    assert len(hdr) == 2, [c.label for c in board().children]
    out = []
    for name, y in (("joint-5v", PIN_5V_Y), ("joint-gnd", PIN_GND_Y)):
        j = bd.Pos(ROW_X[0], y, sum(JOINT_Z) / 2) * bd.Cylinder(JOINT_D / 2, JOINT_Z[1] - JOINT_Z[0])
        for h in hdr:
            j = j - h
        out.append(named(j, name, "silver"))
    return out


@memo
def leads():
    joints = solder_joints()
    out = []
    for (name, (color, pts)) in LEADS.items():
        path = _lead_path(pts)
        start = bd.Vector(*pts[0])
        tangent = (bd.Vector(*pts[1]) - start).normalized()
        prof = bd.Plane(origin=start, z_dir=tangent) * bd.Circle(WIRE_OD / 2)
        wire = bd.sweep(prof, path=path)
        for j in joints:
            wire = wire - j
        out.append(named(wire, name, color))
    return out


# --------------------------------------------------------------------------------------
# Our parts, in the assembly frame
# --------------------------------------------------------------------------------------
def _rounded_block(x, y, z):
    blk = box(*x, *y, *z)
    return bd.fillet(blk.edges().filter_by(bd.Axis.Z), FILLET)


@memo
def base_part():
    shell = _rounded_block(OUT_X, OUT_Y, OUT_Z)
    shell -= box(*IN_X, *IN_Y, FLOOR_Z, TOP_Z + 1)
    # RJ-45 opening: the jack rests on the opening's floor (z 1.55), open to the top.
    shell -= box(RJ_X[0] - RJ45_GAP, RJ_X[1] + RJ45_GAP, OUT_Y[0] - 1, IN_Y[0] + 0.1, RJ_Z[0], TOP_Z + 1)
    # USB-C socket opening: 45-degree corners (no flat-ish arcs to overhang), clear of the
    # socket body's R1.2 corners.
    w, h, c = USB_CUT_X / 2, USB_CUT_Z / 2, 0.8
    octagon = bd.Polygon((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h),
                         (-w, h - c), (-w, -h + c))
    cut = bd.extrude(bd.Plane.XZ * octagon, amount=-(END_WALL + 2))
    shell -= bd.Pos(USB_X, OUT_Y[0] - 1, USB_Z) * cut

    # Board supports, all ending on the PCB bottom (z 0) or the jack bottom (z 1.55).
    supports = [
        box(RJ_X[0], RJ_X[1], IN_Y[0], PCB_Y[0] - 0.1, FLOOR_Z, RJ_Z[0]),   # under the jack overhang; stops the PCB end
        box(ROW_X[0] + 1.3, ROW_X[0] + 3.3, -14.0, 14.0, FLOOR_Z, 0.0),    # beside the left row's tails
        box(ROW_X[1] - 3.5, ROW_X[1] - 1.5, -14.0, 14.0, FLOOR_Z, 0.0),    # beside the right row's tails
        box(-11.6, -8.6, 17.5, 23.5, FLOOR_Z, 0.0),                        # antenna-end corners
        box(9.6, 13.0, 17.5, 23.5, FLOOR_Z, 0.0),
    ]
    for s in supports:
        shell += s

    # Pocket in the jack support (cut by hand in base.step after the first PLA test print,
    # 2026-12-04, and taken into the model as it was). T-shaped in plan, from the floor up to
    # the jack bottom: a main pocket leaving JACK_RIM_SIDE at the sides and JACK_RIM_END at the
    # back (towards the PCB end), and in front of it a JACK_SLOT_DEPTH slot JACK_SLOT_WIDEN
    # wider on each side, which leaves JACK_RIM_END of wall behind the outer face.
    slot_y0 = OUT_Y[0] + JACK_RIM_END
    main_y0 = slot_y0 + JACK_SLOT_DEPTH
    shell -= box(RJ_X[0] + JACK_RIM_SIDE, RJ_X[1] - JACK_RIM_SIDE,
                 main_y0, PCB_Y[0] - 0.1 - JACK_RIM_END, FLOOR_Z, RJ_Z[0])
    shell -= box(RJ_X[0] + JACK_RIM_SIDE - JACK_SLOT_WIDEN, RJ_X[1] - JACK_RIM_SIDE + JACK_SLOT_WIDEN,
                 slot_y0, main_y0, FLOOR_Z, RJ_Z[0])

    # Snap grooves (45-degree V) in the walls the lid skirt clips into.
    groove = SNAP + 0.1
    for seg in _skirt_segments():
        (x0, x1, y0, y1, side) = seg
        if side in ("-x", "+x"):
            xw = IN_X[0] if side == "-x" else IN_X[1]
            v = bd.Pos(xw, (y0 + y1) / 2, SNAP_Z) * _vbar(y1 - y0 + 1, groove, axis="y")
        else:
            v = bd.Pos((x0 + x1) / 2, IN_Y[1], SNAP_Z) * _vbar(x1 - x0 + 1, groove, axis="x")
        shell -= v
    return named(shell, "case-base", "#2f6f8f")


def _vbar(length, depth, axis):
    """A square bar turned 45 degrees (a V both ways), centred on a wall face line."""
    bar = bd.Rot(45, 0, 0) * bd.Box(length, depth * 2 ** 0.5, depth * 2 ** 0.5) if axis == "x" else \
        bd.Rot(0, 45, 0) * bd.Box(depth * 2 ** 0.5, length, depth * 2 ** 0.5)
    return bar


def _skirt_segments():
    """Where the lid skirt runs: clear of the socket, the jack and the Dupont housings."""
    g = LID_GAP
    return [
        (IN_X[0] + g, IN_X[0] + g + SKIRT_T, -24.0, IN_Y[1] - 1.0, "-x"),
        (IN_X[1] - g - SKIRT_T, IN_X[1] - g, IN_Y[0] + 0.5, SLOT_Y[1] - 0.8, "+x"),
        (IN_X[1] - g - SKIRT_T, IN_X[1] - g, SLOT_Y[0] + 0.8, IN_Y[1] - 1.0, "+x"),
        (IN_X[0] + 3.0, IN_X[1] - 3.0, IN_Y[1] - g - SKIRT_T, IN_Y[1] - g, "+y"),
    ]


def _line(text, height):
    """One line, regular weight, letters spaced out, centred on the origin.

    height is the height of the tallest letters (h, t, b, k), not the font size."""
    probe = bd.Text("h", font_size=10, font=FONT, font_style=FONT_STYLE).bounding_box().size.Y
    font_size = 10 * height / probe
    sk = None
    x = 0.0
    for ch in text:
        t = bd.Text(ch, font_size=font_size, font=FONT, font_style=FONT_STYLE, align=(bd.Align.MIN, bd.Align.NONE))
        sk = bd.Pos(x, 0) * t if sk is None else sk + bd.Pos(x, 0) * t
        x += t.bounding_box().max.X + TEXT_TRACK
    bb = sk.bounding_box()
    return bd.Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2) * sk


def _label(dongle):
    """'withernet' with the dongle's name in smaller letters under it, reading from the jack end."""
    block = TEXT_SIZE + LINE_GAP + SUB_SIZE
    top = bd.Pos(0, block / 2 - TEXT_SIZE / 2) * _line("withernet", TEXT_SIZE)
    under = bd.Pos(0, -block / 2 + SUB_SIZE / 2) * _line(dongle, SUB_SIZE)
    return top + under


LABEL_CX = (LED_WIN[1] + ROW_X[1] - PIN_SLOT / 2) / 2
LABEL_CY = -6.0


@memo
def label_part(dongle):
    """'withernet' and the dongle's name as a separate body, flush with the lid top."""
    label = bd.Pos(LABEL_CX, LABEL_CY, LID_TOP) * bd.Rot(0, 0, 90) * _label(dongle)
    return named(bd.extrude(label, amount=-TEXT_DEPTH), f"label-{dongle}", "white")


@memo
def lid_part(dongle):
    plate = _rounded_block(OUT_X, OUT_Y, (TOP_Z, LID_TOP))
    plate = bd.chamfer(plate.edges().group_by(bd.Axis.Z)[-1], 0.6)

    # Pin slots over both header rows; Dupont housings slide through onto the pins.
    for x in ROW_X:
        plate -= box(x - PIN_SLOT / 2, x + PIN_SLOT / 2, SLOT_Y[1], SLOT_Y[0], TOP_Z - 1, LID_TOP + 1)
    # Window over the RXD0 / TXD0 / POWER LEDs.
    plate -= box(LED_WIN[0], LED_WIN[1], LED_WIN[2], LED_WIN[3], TOP_Z - 1, LID_TOP + 1)
    # Pocket for the label inlay (label_part fills it flush, printed in another filament).
    plate -= label_part(dongle)

    # Skirt segments with snap ridges.
    for (x0, x1, y0, y1, side) in _skirt_segments():
        plate += box(x0, x1, y0, y1, TOP_Z - SKIRT_H, TOP_Z)
        if side == "-x":
            plate += bd.Pos(x0, (y0 + y1) / 2, SNAP_Z) * _vbar(y1 - y0 - 2, SNAP, axis="y")
        elif side == "+x":
            plate += bd.Pos(x1, (y0 + y1) / 2, SNAP_Z) * _vbar(y1 - y0 - 2, SNAP, axis="y")
        else:
            plate += bd.Pos((x0 + x1) / 2, y1, SNAP_Z) * _vbar(x1 - x0 - 2, SNAP, axis="x")

    # Hold-downs: posts on the PCB's bare antenna-end corners, pads on the jack top,
    # and a rib behind the jack so the board cannot slide out of the front opening.
    plate += box(-11.6, -9.0, 18.0, 21.0, PCB_T + 0.1, TOP_Z)
    plate += box(9.8, 12.8, 18.0, 21.0, PCB_T + 0.1, TOP_Z)
    plate += box(-5.0, 6.0, RJ_Y[1] + 0.2, RJ_Y[1] + 1.4, 12.0, TOP_Z)
    return named(plate, f"case-lid-{dongle}", "#9fc5d6")


# --------------------------------------------------------------------------------------
# Models
# --------------------------------------------------------------------------------------
def _contents():
    return [board(), usbc_socket(), *leads(), *solder_joints(), *leds()]


@model
def layout():
    return bd.Compound(children=_contents(), label="layout")


@step("export/withernet-assembly.step")
def assembly():
    # Shown with the Nibe lid; the Checkwatt lid differs only in its engraving.
    return bd.Compound(children=[base_part(), lid_part("nibe"), label_part("nibe"), *_contents()],
                       label="withernet")


def _base_print():
    return bd.Pos(0, 0, -OUT_Z[0]) * base_part()


def _lid_print(dongle):
    """Lid and its label inlay, upside down: the top face (with the label) on the plate."""
    flip = bd.Pos(0, 0, LID_TOP) * bd.Rot(180, 0, 0)
    return [named(flip * lid_part(dongle), f"case-lid-{dongle}", "#9fc5d6"),
            named(flip * label_part(dongle), f"label-{dongle}", "white")]


@step("export/base.step")
@threemf("export/base.3mf")
def base():
    return named(_base_print(), "case-base", "#2f6f8f")


@step("export/lid-nibe.step")
@threemf("export/lid-nibe.3mf")
def lid_nibe():
    return bd.Compound(children=_lid_print("nibe"), label="lid-nibe")


@step("export/lid-checkwatt.step")
@threemf("export/lid-checkwatt.3mf")
def lid_checkwatt():
    return bd.Compound(children=_lid_print("checkwatt"), label="lid-checkwatt")


def _plate(dongle):
    b = named(bd.Pos(-25, 0, 0) * _base_print(), "case-base", "#2f6f8f")
    lid, label = (named(bd.Pos(25, 0, 0) * part, part.label, part.color) for part in _lid_print(dongle))
    return bd.Compound(children=[b, lid, label], label=f"withernet-{dongle}")


@threemf("export/withernet-nibe.3mf")
def plate_nibe():
    return _plate("nibe")


@threemf("export/withernet-checkwatt.3mf")
def plate_checkwatt():
    return _plate("checkwatt")


@threemf("export/withernet-base-and-both-lids.3mf")
def plate_both_lids():
    """One base and both lids (with their labels) on one plate, 45 mm apart."""
    parts = [named(bd.Pos(-45, 0, 0) * _base_print(), "case-base", "#2f6f8f")]
    for x, dongle in ((0, "nibe"), (45, "checkwatt")):
        parts += [named(bd.Pos(x, 0, 0) * part, part.label, part.color) for part in _lid_print(dongle)]
    return bd.Compound(children=parts, label="withernet-base-and-both-lids")


if __name__ == "__main__":
    layout()
    assembly()
    base()
    lid_nibe()
    lid_checkwatt()
    plate_nibe()
    plate_checkwatt()
    plate_both_lids()
