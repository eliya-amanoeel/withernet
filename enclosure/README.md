# Enclosure

A two-part, snap-fit PETG case for one dongle: the WT32-ETH01 and a 2-wire panel-mount USB-C
socket. Screws aren't needed: the lid clips on and the socket snaps into the wall. The flat base
takes double-sided tape.

![closed](renders/closed.png)

| | |
|---|---|
| Outside | 35.7 × 62.7 × 22.65 mm closed (base 20.65 + lid 2.0); the socket flange sticks out 2 mm at the jack end |
| Parts | `base` (tray) and `lid` |
| Material | PETG for the real part, PLA for test fits |

## Design choices

- **Both cables at one end.** The RJ-45 is flush with the end wall. The USB-C socket stands upright
  beside it in the same wall, so the dongle can sit against a wall with both cables leaving from one side.
- **USB-C leads go under the board.** They are soldered to the **underside** of the `5V` (pin 12) and `GND`
  (pin 11) joints of the left header row. Every header pin stays free on top for Dupont jumpers.
  The leads leave the socket, run down the left side of the board and turn in under it (see
  [layout-left.png](renders/layout-left.png)). Every bend is R3 (centreline), 2.1 × the 1.4 mm wire.
- **Flashing without opening the case.** The lid has a slot over each full 13-pin header row.
  Dupont housings slide through onto the pins, and their tops stand about 1 mm above the lid. The
  flashing pins (`EN`, `GND`, `3V3` on the left; `TXD0`, `RXD0`, `IO0` on the right) are the six at
  the antenna end (the end away from the jack). `5V` and `GND` are pins 12 and 11 on the left,
  next to the jack. See [docs/01-flashing.md](../docs/01-flashing.md) for the wiring, and unplug the USB-C cable while the Nano is connected (never two 5 V sources).
- **LED window.** A 2.4 × 9.8 mm window over the board's RXD0, TXD0 and POWER LEDs. The LEDs aren't in
  the vendor STEP. Their positions come from the datasheet v1.4 photo, and the window covers
  both where the photo puts them and where the STEP's module edge would put them (the two differ by about 1.1 mm).
- **Board held without screws.** Supports under both header rows (so pushing on a jumper doesn't
  flex the board), under the jack overhang and under the antenna-end corners. The jack sits in
  its wall opening. Two lid posts stop 0.1 mm above the bare antenna-end corners, a lid rib behind the jack stops
  the board sliding out of the front, and the lid's underside is 0.1 mm above the jack.
- **Jack support pocket.** The block under the jack's front is hollow from the floor up to the
  jack bottom, so only a rim carries the jack: 1.0 mm at the sides and back, and in front a
  0.4 mm slot 0.25 mm wider per side, behind a 1.0 mm front wall. It was cut by hand in
  `base.step` after the first PLA test print and taken into the model unchanged
  (`jack_rim_side`, `jack_rim_end`, `jack_slot_depth`, `jack_slot_widen`).
- **Lid snap.** A 1.2 mm skirt with a 45° ridge clicks into V-grooves in the walls. The skirt stays
  clear of the socket, the jack and the Dupont housings on the right row.
- **Label.** "withernet", engraved 0.6 mm deep, Verdana regular, letters 8 mm tall, 1 mm extra gap
  between letters. Arial was tried first: its pointed "w" left walls under 0.8 mm.
- Nothing is in front of the antenna except the lid and the antenna-end wall. Keep the dongle out of
  metal cabinets, as before.

## Sources of the dimensions

| Part | Source | Notes |
|---|---|---|
| WT32-ETH01 | `vendor/WT32-ETH01 ESP32/WT32-ESP01 v2.step` (converted to `vendor/wt32-eth01.xbf`) | Board, headers, RJ-45 (HY911130A), regulator. No LEDs; one 1206 resistor misplaced at the origin, inside the PCB. |
| Pinout, LEDs | Wireless-Tag WT32-ETH01 datasheet v1.4 (top-view photo), [egnor/wt32-eth01](https://github.com/egnor/wt32-eth01) | Pinout agrees with both and with the flashing guide. |
| USB-C socket | Seller's drawing, `vendor/usbc female chassis/*.png` | **No STEP exists: the model uses a stand-in** built from the drawing: flange 15.6 × 8.2 × 2, body 12 × 5.2, 12.5 deep, latches 15.5 at 2.6 behind the flange, wires Ø1.4 at 3.6 pitch. |

All measured values are named constants in `enclosure.py`, each with where it came from.
Adjustable ones are `model.param(...)`: wall, end wall (2.4, the socket's panel), lid thickness and
clearance, snap depth, board/jack/socket clearances, pin slot width, space under the board,
label size/depth/tracking, wire OD and bend radius, corner radius.

## Print settings (Bambu Lab X1C)

| | Base | Lid |
|---|---|---|
| Orientation | as exported: floor on the plate | as exported: top face (with the label) on the plate |
| Supports | **off** (see the print check) | **off** |
| Plate | textured PEI | textured PEI |

0.4 mm nozzle, 0.2 mm layers, PETG. Three walls; 15–20 % infill. Turn on elephant-foot
compensation (about 0.1–0.15 mm): the lid prints label-down, and the narrowest engraved strokes are
0.66 mm wide. `export/withernet-base-and-lid.3mf` has both parts on one plate.

## Print check results

`cad model dfm … --process printing --technology fdm --material petg --build-volume 256x256x256 --nozzle 0.4 --layer-height 0.2`

| Part | Result | What is left |
|---|---|---|
| base (model) | **OK**, 2 warnings | The 2 warnings are the jack pocket's 0.4 mm front slot (gap guideline 0.762 mm), kept as designed. No overhang under 45°. The only flat downward face is the top of the USB-C opening, a 4.3 mm bridge. The check's "support ~139 mm³" is its column-fill estimate under that bridge. |
| base (3MF mesh) | OK, 2 warnings | The same 0.4 mm slot, and the mesh reads the same opening top as a 5.2 mm bridge (5 mm guideline). PETG bridges it; making it steeper would cut the opening through the wall top. |
| lid (model) | **OK**, 9 warnings | 6 × engraved strokes 0.66–0.74 mm wide (guideline 0.762), 3 × sharp letter tips. Thinnest wall 0.92 mm. No overhang under 45°; the "support ~67 mm³" is the letter floors, bridges of 1.3 mm at most. |
| lid (3MF mesh), plate | OK | the same warnings |

No supports are needed by the overhang rule on either part: 0 mm² under 45°. The only flat
downward faces are the bridges listed above.

**Fit** (`cad model interference`, `cad run check_fit.py`): the only overlaps are 8 inside the
vendor's WT32 model (header pins, jack pins, parts sunk into its PCB, and the misplaced 1206).
Leads: 1.14 mm apart, 0.6 mm above the floor, 0.88 mm from the other lead's joint, 1.04 mm from
the pin tails.

**Exported volumes match the model**: base 11,468 mm³ (model, STEP; 3MF mesh 11,466), lid 4,610 mm³
(model, STEP, 3MF), plate 3MF 16,076 = both.

## Files

```text
enclosure.py              the parametric model (docstring: models, ids, check commands)
check_fit.py              lead clearances and bend radius
export/base.step  .3mf    base, print orientation
export/lid.step   .3mf    lid, print orientation
export/withernet-base-and-lid.3mf   both parts on one plate
usb_cutout_test.py        test plate for the USB-C opening (8 sizes)
export/usb-cutout-test.step  .3mf
export/withernet-assembly.step   case, board, socket, leads, joints, LEDs, each named
renders/closed.png  open.png  port-side.png  layout-left.png  usb-cutout-test.png
vendor/                   vendor files (the .xbf conversions are git-ignored)
```

## Rebuild

From `enclosure/`, in PowerShell:

```powershell
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
cad step export "vendor\WT32-ETH01 ESP32\WT32-ESP01 v2.step" vendor\wt32-eth01.xbf   # once, after a fresh clone
cad server start
cad run enclosure.py        # builds every model and rewrites export/
cad run check_fit.py
```

The print and fit checks are listed in the docstring of `enclosure.py`.

## Check on the first print (PLA)

0. **Before anything: does the socket power the dongle?** It has only VBUS and GND wires. A
   USB-C charger switches 5 V on only if the socket has 5.1 kΩ CC resistors inside. That's
   untested: plug it into your charger and measure 5 V across the leads before soldering.

1. **Socket in the end wall.** The opening is 13.8 × 5.9 mm in a 2.4 mm wall, the size that
   clicked in and held on the PLA test plate (`usb_cutout_test.py`, 2026-12-04). The first
   guess, 12.3 × 5.5 from the drawing's body size, was too tight for the side clips. Check it
   in the case wall too. Adjust `usb_cut_*` / `end_wall`.
2. **Socket lead length.** The leads in the case are about **20 mm (5V)** and **28 mm (GND)** from
   the socket body to the pin, plus what you strip. The supplied 100 mm won't fit: cut them to length
   before soldering, and solder on the **underside** of pins 12 (5V) and 11 (GND), each lead
   lying flat along the board. Joint plus lead must stay within 2.9 mm below the PCB.
3. **Wire OD.** The model assumes 1.4 mm (from the drawing's exit holes). Measure it; if it's
   thicker, set `wire_od` and check `check_fit.py` again.
4. **LED window.** Is the POWER LED visible from above? Its position came from a photo.
5. **Lid.** Snap force (`snap_depth`), and does it hold the board without rattle?
6. **Dupont jumpers** slide through both slots onto the pins, including the `IO0`→`GND` jumper.
7. **Before powering up:** check that 5V and GND aren't swapped. The board has no reverse-polarity protection.
