# Screen holder — panel, controller, Pi

A solid upright holds the panel. A solid base holds the two boards. The panel
overhangs both sides. The upright matches the panel height.

The glass goes in bottom edge first, then tilts up under two hooks. Each board
drops into an open pocket. Power leaves the right side as you face the screen.

`one` is that shape in a single print. `two` is the same shape split: the
cradle slides into the base from the left on a dovetail, and stops flush at
the right.

## Sizes still waiting on calipers

Edit the PARAMETERS at the top of `aio_frame.py` and run
`/tmp/cqenv/bin/python aio_frame.py`.

- `PW, PH, PT`: panel width, height, thickness. Still the old estimate, 359.5 × 223.8 × 6.0. Height is the one that changes the upright.
- `PI_X, PI_Z`: Pi 3 Model B+, 56 across by 85 front to back. The long edge with power, HDMI, and the audio jack faces right. USB and Ethernet face the back.
- `CTRL_X, CTRL_Z`: controller placeholder, 120 × 48, same orientation. Replace with the real outline.
- `CLEAR`: 0.8 mm. The pocket outline is this much larger than the PCB.

## Print

| File | What it is | On the bed |
|---|---|---|
| `one_stand.stl` | Upright and base in one piece | 128 × 229 mm, 242 mm tall |
| `two_cradle.stl` | Upright, hooks, brace, dovetail | 71 × 238 mm, 128 mm tall |
| `two_base.stl` | Base, pockets, dovetail slot | 128 × 227 mm, 22 mm tall |

All three fit a 256 × 256 mm plate. PLA, 0.2 mm layers, 4 walls, 20% infill.
The one-piece print stands the upright up, so its layers run across the brace.
The cradle prints on its side, so its layers run the height of the upright.

## Assembly

1. One piece: hook the glass and drop the boards in.
2. Two pieces: slide the cradle into the base from the left until it stops.
3. Set the bottom edge of the glass behind the front lip, then tilt the glass up under the hooks.
4. Drop the controller into the pocket nearer the glass, and the Pi into the one behind it. Both power edges face right. On the Pi, HDMI is on that same edge, so the video lead leaves to the right. USB and Ethernet leave the back. The microSD slot faces the screen. The ribbon passes through the slot in the upright.

Pockets are open on top. The right wall is low so the power and HDMI plugs clear it. The Pi's back wall is low for USB and Ethernet. The wall toward the screen has a gap for the microSD card.

## Not verified

- No test print yet.
- Panel height and both board outlines are still estimates.
- The controller pocket assumes the power jack is on a short edge. If it is on a long edge, the pocket turns.
- The Pi outline is the official 85 × 56 mm drawing, with 0.8 mm of extra room in the pocket.
