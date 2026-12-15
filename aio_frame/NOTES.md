# Screen holder — panel, controller, Pi

A solid upright holds the panel. The controller stands against the spine, and the Pi lies in a pocket on the base. The panel overhangs both sides. The upright matches the panel height.

The glass goes in bottom edge first, then tilts up under two hooks. The controller drops in from the top of the spine. The Pi drops into the pocket. Power leaves the right side as you face the screen.

`one` is that shape in a single print. `two` is the same shape split: the cradle slides into the base from the left on a dovetail, and stops flush at the right.

The controller ledge follows the glass. Both tall prints lie on their side, so that ledge is drawn in the layer. Nothing in this model needs supports.

## Sizes

Edit the PARAMETERS at the top of `aio_frame.py` and run
`/tmp/cq312/bin/python aio_frame.py`.

- `PW, PH, PT`: 14.125 in × 8.25 in × 6.0 mm. The slot is 0.8 mm deeper than the 6 mm glass.
- `PI_X, PI_Z`: Pi Model B+, 56 across by 85 front to back. Power, HDMI, and audio face right. USB and Ethernet face the back.
- `CTRL_ACROSS, CTRL_ALONG`: controller, 60 across by 140 up the spine. Already rounded up, then 0.8 mm of extra room.
- `BTN_L`: button strip, 86 mm, a guess from the photo. The slot is in the foot, open on top.

## Print

| File | What it is | On the bed |
|---|---|---|
| `one_stand.stl` | Upright and base in one piece, on its side | 184 × 228 mm, 96 mm tall |
| `two_cradle.stl` | Upright, hooks, controller ledge, dovetail | 72 × 224 mm, 96 mm tall |
| `two_base.stl` | Base, Pi pocket, button slot, dovetail | 96 × 184 mm, 22 mm tall |

All three fit a 256 × 256 mm plate. PLA, 0.2 mm layers, 4 walls, 20% infill. Lay the one-piece and the cradle on the long face, the way the STL is saved. The base prints with the pockets up.

## Assembly

1. One piece: hook the glass, drop the controller into the spine, drop the Pi into the base.
2. Two pieces: slide the cradle into the base from the left until it stops.
3. Set the bottom edge of the glass behind the front lip, then tilt the glass up under the hooks.
4. Set the controller on the ledge in the spine, port edge to the right. The ribbon to the panel goes through the slot in the upright. Drop the Pi in behind the brace, power edge to the right. HDMI on the Pi goes to DVI on the controller. The button strip sits in the slot in the foot.

The Pi pocket is open on top. Its right wall is low so the plugs clear it, and the back wall is low for USB and Ethernet. The wall toward the screen has a gap for the microSD card.

## Not verified

- No test print yet.
- The button strip length is a guess. The slot is 86 mm.
- Port spacing on the controller is a guess from the photos: power, VGA, DVI, HDMI, audio, from the bottom. The colors match the Pi where the job is the same.
- The Pi outline is the official 85 × 56 mm drawing, with 0.8 mm of extra room.
