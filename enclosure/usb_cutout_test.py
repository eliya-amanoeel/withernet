"""Test plate for the USB-C panel socket's opening (cad run usb_cutout_test.py).

A 2.4 mm plate (the case's end wall) with 8 openings of the case's shape: an octagon with
0.8 mm 45-degree corners. Long axis along X, so the long side is horizontal as printed.

    columns (long side, X):  12.6  13.0  13.4  13.8 mm   -> 1, 2, 3, 4 notches on the top edge
    rows (short side, Y):    5.6 (front row)  5.9 (back row) -> 1 and 2 notches on the left edge

Print flat in PLA, no supports. Push the socket in from either face: the right opening is the
smallest one the socket clicks into and then sits in without rattling. Feed the result back
into enclosure.py's usb_cut_height (long) and usb_cut_width (short).

    -> export/usb-cutout-test.step, export/usb-cutout-test.3mf
"""

import build123d as bd
from cad import step, threemf

PLATE_T = 2.4                       # enclosure.py END_WALL
LENGTHS = (12.6, 13.0, 13.4, 13.8)  # along the socket's long axis
WIDTHS = (5.6, 5.9)                 # along its short axis
CHAMFER = 0.8                       # as the case's opening
PITCH_X, PITCH_Y = 21.0, 14.0       # leaves room for the 15.6 x 8.2 flange around each opening
MARGIN = 6.0
NOTCH_D, NOTCH_GAP = 1.6, 1.4


def opening(length, width):
    w, h, c = length / 2, width / 2, CHAMFER
    return bd.Polygon((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h),
                      (-w, h - c), (-w, -h + c))


def notches(count, at, along_x):
    """count semicircular notches centred on 'at', spaced along an edge."""
    span = (count - 1) * (NOTCH_D + NOTCH_GAP)
    out = []
    for i in range(count):
        off = -span / 2 + i * (NOTCH_D + NOTCH_GAP)
        x, y = (at[0] + off, at[1]) if along_x else (at[0], at[1] + off)
        out.append(bd.Pos(x, y) * bd.Circle(NOTCH_D / 2))
    return out


@step("export/usb-cutout-test.step")
@threemf("export/usb-cutout-test.3mf")
def usb_cutout_test():
    size_x = (len(LENGTHS) - 1) * PITCH_X + 2 * (PITCH_X / 2 + MARGIN / 2)
    size_y = (len(WIDTHS) - 1) * PITCH_Y + 2 * (PITCH_Y / 2 + MARGIN / 2)
    face = bd.RectangleRounded(size_x, size_y, 2.0)
    x0 = -(len(LENGTHS) - 1) * PITCH_X / 2
    y0 = -(len(WIDTHS) - 1) * PITCH_Y / 2
    for i, length in enumerate(LENGTHS):
        for j, width in enumerate(WIDTHS):
            face -= bd.Pos(x0 + i * PITCH_X, y0 + j * PITCH_Y) * opening(length, width)
        face -= notches(i + 1, (x0 + i * PITCH_X, size_y / 2), along_x=True)
    for j in range(len(WIDTHS)):
        face -= notches(j + 1, (-size_x / 2, y0 + j * PITCH_Y), along_x=False)
    plate = bd.extrude(face, amount=PLATE_T)
    plate.label = "usb-cutout-test"
    plate.color = bd.Color("#2f6f8f")
    return plate


if __name__ == "__main__":
    usb_cutout_test()
