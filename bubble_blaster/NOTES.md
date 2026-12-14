# Bubble blaster

A faceplate for the Sun Squad Mega Bubble Blaster, and a cup to dip it in.

The stock face has eighty holes. The fan splits its air across all of them, and the films pile up on the face instead of leaving. This plate is that face, with six rings. The rim has the stock clips: two hook windows on every side, the same spacing as the purple plate, so it snaps into the slots in the green mouth. The cup is 6 mm clear of the plate on every side.

Each ring is notched. The lip that carries the film is cut like the stock flowers, and the bore behind it is grooved, so solution stays on the hole instead of sheeting off a smooth edge.

## Measured

Caliper readouts, in millimetres.

The purple plate is 121.0 by 116.4 outside. The green mouth is 109.7 side to side and 104.5 front to back, outside. The wall of this plate slips over that mouth.

The catches sit 6.13 down from the rim and stand 1.11 proud. A pair of them is 44.2 apart, on every side.

## Parts

| File | Qty | Prints as |
|---|---|---|
| `stl/faceplate.stl` | 1 | Front face on the bed, clips up. 121 × 116 × 13 mm |
| `stl/cup.stl` | 1 | Opening up. 138 × 134 × 39 mm |

Each one fits a 256 mm plate. They do not fit on the plate together.

0.2 mm layers, 4 walls, 20% infill. No slicer supports. The hook is a ramp, so the lip under it is the layer it sits on. PLA is fine. The plate lives in soapy water, so the extra walls are worth it.

## Fit

The wall is 0.4 mm clear of the green mouth, per side. `CLEAR` in `bubble_blaster.py` is that gap. If the plate will not start over the mouth, add 0.3 mm to `CLEAR` and regenerate. If it goes on and the hooks never catch, add 0.3 mm to `HOOK`.

`CLIP_DROP` is how far down the hook sits. If the plate seats and the hooks miss the slots, move it by a millimetre.

## Use

1. Take the purple face off. Press this plate onto the green mouth, rings out. The hooks ramp over the catches and snap into the slots.
2. Pour solution into the cup, about 8 mm deep. That is about 137 ml.
3. Dunk the plate. The cup is loose on purpose. Lift it out and fire.

To take it off, pry at a clip the way the stock plate comes off. The rings are 14 mm across, with a 1 mm lip and 18 notches.

## Not verified

No test print yet. The first plate is the fit check.
