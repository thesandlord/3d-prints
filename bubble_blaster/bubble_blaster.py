"""
Replacement face for the Sun Squad Mega Bubble Blaster, and a cup to dip it in.

The stock face has eighty holes, so the fan cannot push a bubble off. This
plate is that face, with six rings. The rim carries the same clips: a pair of
hook windows on every side, which snap into the slots in the green mouth.

The numbers are the caliper readouts, in millimetres.

/tmp/cq3/bin/python bubble_blaster.py
"""
import math
import os

import cadquery as cq

# --------------------------------------------------------------- PLATE
# Purple plate, outside. The wall slips over the green mouth.
PLATE_L = 121.0
PLATE_W = 116.4
PLATE = 2.4
RAD = 8.0
WALL_H = 11.0
IN_RAD = 3.0

MOUTH_L = 109.7            # green mouth, outside, side to side
MOUTH_W = 104.5            # green mouth, outside, front to back
CLEAR = 0.40               # per side, between the wall and the mouth

# Stock clips. A pair on each side, 44.2 apart. The hook sits 6.13 down
# from the rim and reaches 1.6 in, past the catch that stands 1.11 proud.
CLIP_PITCH = 44.2
CLIP_W = 12.0
CLIP_H = 7.0
CLIP_DROP = 6.13
HOOK = 1.6
TONGUE_W = 8.0

# Six rings. Three across the long side, two across the short side.
RING_R = 7.0
LIP = 1.0
LIP_W = 1.3
PITCH_L = 32.0
PITCH_W = 34.0
# The stock holes are flowers. Notches in the lip and grooves in the bore
# give the film something to hang on.
TEETH = 18
NOTCH_W = 0.8
NOTCH_D = 1.0
GROOVE_W = 0.55
GROOVE_D = 0.45

# ------------------------------------------------------------------- CUP
# A little room around the plate, 36 mm deep.
CUP_CLEAR = 6.0
CUP_IN_L = PLATE_L + 2 * CUP_CLEAR
CUP_IN_W = PLATE_W + 2 * CUP_CLEAR
CUP_WALL = 2.6
CUP_FLOOR = 2.8
CUP_DEPTH = 36.0
CUP_RAD = 12.0

IN_L = MOUTH_L + 2 * CLEAR
IN_W = MOUTH_W + 2 * CLEAR
CUP_L = CUP_IN_L + 2 * CUP_WALL
CUP_W = CUP_IN_W + 2 * CUP_WALL
CUP_H = CUP_FLOOR + CUP_DEPTH


def _report(name, solid):
    bb = solid.val().BoundingBox()
    n = len(solid.solids().vals()) or 1
    print(f"{name:14s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f}  "
          f"vol={solid.val().Volume() / 1000:6.1f} cm3  shells={n}")
    return bb


def _rounded(l, w, h, rad):
    body = cq.Workplane("XY").box(l, w, h, centered=(True, True, False))
    return body.edges("|Z").fillet(rad)


def _cyl(x, y, z0, z1, r):
    return (cq.Workplane("XY").circle(r).extrude(z1 - z0)
            .translate((x, y, z0)))


def _rings():
    xs = (-PITCH_L, 0.0, PITCH_L)
    ys = (-PITCH_W / 2, PITCH_W / 2)
    return [(x, y) for x in xs for y in ys]


def _window(axis, sign, pos):
    """Rectangular opening through one wall, where the stock plate has a clip."""
    z0 = PLATE + CLIP_DROP - CLIP_H / 2
    if axis == "x":
        thick = (PLATE_L - IN_L) / 2 + 4.0
        mid = sign * (PLATE_L + IN_L) / 4
        return (cq.Workplane("XY")
                .box(thick, CLIP_W, CLIP_H, centered=(True, True, False))
                .translate((mid, pos, z0)))
    thick = (PLATE_W - IN_W) / 2 + 4.0
    mid = sign * (PLATE_W + IN_W) / 4
    return (cq.Workplane("XY")
            .box(CLIP_W, thick, CLIP_H, centered=(True, True, False))
            .translate((pos, mid, z0)))


def _hook(axis, sign, pos):
    """Tongue on the sill of a clip window. Ramp leads, flat face locks."""
    z0 = PLATE + CLIP_DROP - CLIP_H / 2
    z_tip = z0 + 1.3
    z_root = z0 + 3.2
    if axis == "x":
        face = sign * IN_L / 2
        tip = face - sign * HOOK
        embed = face + sign * 0.6
        pts = [
            (embed, z0),
            (tip, z0),
            (tip, z_tip),
            (face, z_root),
            (embed, z_root),
        ]
        tool = cq.Workplane("XZ").polyline(pts).close().extrude(TONGUE_W)
        return tool.translate((0, pos + TONGUE_W / 2, 0))
    face = sign * IN_W / 2
    tip = face - sign * HOOK
    embed = face + sign * 0.6
    pts = [
        (embed, z0),
        (tip, z0),
        (tip, z_tip),
        (face, z_root),
        (embed, z_root),
    ]
    tool = cq.Workplane("YZ").polyline(pts).close().extrude(TONGUE_W)
    return tool.translate((pos - TONGUE_W / 2, 0, 0))


def _radial_slot(x, y, ang, r_mid, length, width, z0, z1):
    """A slot aimed out from a ring centre. `length` runs along the radius."""
    return (cq.Workplane("XY")
            .transformed(offset=(x, y, 0), rotate=(0, 0, math.degrees(ang)))
            .center(r_mid, 0)
            .rect(length, width)
            .extrude(z1 - z0)
            .translate((0, 0, z0)))


def _rough_ring(x, y, top):
    """Open the ring, then nick the lip and the bore so solution clings."""
    cuts = [
        _cyl(x, y, -1, top, RING_R),
        _cyl(x, y, LIP, top, RING_R + LIP_W),
    ]
    for i in range(TEETH):
        ang = 2 * math.pi * i / TEETH
        cuts.append(_radial_slot(
            x, y, ang, RING_R + NOTCH_D / 2, NOTCH_D + 0.4, NOTCH_W, -0.2, LIP + 0.15))
        cuts.append(_radial_slot(
            x, y, ang + math.pi / TEETH, RING_R + GROOVE_D / 2,
            GROOVE_D + 0.3, GROOVE_W, LIP - 0.05, top))
    return cuts


def faceplate():
    """Print front-down. Rings on the bed, clips up."""
    solid = _rounded(PLATE_L, PLATE_W, PLATE + WALL_H, RAD)
    cavity = _rounded(IN_L, IN_W, WALL_H + 2, IN_RAD)
    solid = solid.cut(cavity.translate((0, 0, PLATE)))
    for sign in (1, -1):
        for pos in (CLIP_PITCH / 2, -CLIP_PITCH / 2):
            solid = solid.cut(_window("x", sign, pos))
            solid = solid.cut(_window("y", sign, pos))
    for sign in (1, -1):
        for pos in (CLIP_PITCH / 2, -CLIP_PITCH / 2):
            solid = solid.union(_hook("x", sign, pos))
            solid = solid.union(_hook("y", sign, pos))
    top = PLATE + WALL_H + 1
    for x, y in _rings():
        for cut in _rough_ring(x, y, top):
            solid = solid.cut(cut)
    return solid


def cup():
    """Print opening-up. Flat floor, straight walls."""
    outer = _rounded(CUP_L, CUP_W, CUP_H, CUP_RAD)
    inner = _rounded(CUP_IN_L, CUP_IN_W, CUP_DEPTH + 1, CUP_RAD - CUP_WALL)
    inner = inner.translate((0, 0, CUP_FLOOR))
    return outer.cut(inner)


def _y_up(solid):
    return solid.rotate((0, 0, 0), (1, 0, 0), -90)


def _inside(solid, x, y, z):
    return solid.val().isInside((x, y, z), tolerance=1e-6)


def _check(plate, well):
    bad = []
    z0 = PLATE + CLIP_DROP - CLIP_H / 2
    for x, y in _rings():
        if _inside(plate, x, y, PLATE / 2):
            bad.append(f"ring {x:.0f},{y:.0f} is solid")
        # Between two notches. A notch sits on the +x axis of each ring.
        a = math.pi / TEETH
        lip_r = RING_R + LIP_W / 2
        if not _inside(plate, x + lip_r * math.cos(a), y + lip_r * math.sin(a), LIP / 2):
            bad.append(f"lip {x:.0f},{y:.0f} missing")
        if _inside(plate, x + RING_R + NOTCH_D / 2, y, LIP / 2):
            bad.append(f"notch {x:.0f},{y:.0f} missing")
    if _inside(plate, 0, 0, PLATE + 4):
        bad.append("cavity is solid")
    # Wall between the clips.
    if not _inside(plate, (PLATE_L + IN_L) / 4, 0, PLATE + 2):
        bad.append("wall missing")
    # The window is open above the tongue. The tongue tip is there.
    y = CLIP_PITCH / 2
    if _inside(plate, (PLATE_L + IN_L) / 4, y, z0 + CLIP_H - 1.0):
        bad.append("clip window is solid")
    if not _inside(plate, IN_L / 2 - HOOK + 0.4, y, z0 + 0.5):
        bad.append("hook missing")
    if _inside(plate, IN_L / 2 - HOOK - 0.6, y, z0 + 0.5):
        bad.append("hook sticks out past the catch")
    bb = plate.val().BoundingBox()
    if abs(bb.xlen - PLATE_L) > 0.5 or abs(bb.ylen - PLATE_W) > 0.5:
        bad.append(f"outline {bb.xlen:.1f} x {bb.ylen:.1f}")
    if _inside(well, 0, 0, CUP_FLOOR + 4):
        bad.append("cup is solid")
    if not _inside(well, 0, 0, CUP_FLOOR / 2):
        bad.append("cup has no floor")
    if bad:
        raise SystemExit("fit check failed: " + "; ".join(bad))
    print("fit ok")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out, prev = os.path.join(here, "stl"), os.path.join(here, "preview")
    os.makedirs(out, exist_ok=True)
    os.makedirs(prev, exist_ok=True)

    plate, well = faceplate(), cup()
    _check(plate, well)

    print("-- prints. each one has to stay under 256")
    _report("faceplate", plate)
    _report("cup", well)
    print(f"plate {PLATE_L:.1f} x {PLATE_W:.1f}   "
          f"slips over {MOUTH_L:.1f} x {MOUTH_W:.1f}")
    print(f"clips 2 per side, {CLIP_PITCH:.1f} apart, "
          f"{CLIP_DROP:.2f} down, hook {HOOK:.1f}")
    print(f"cup inside {CUP_IN_L:.0f} x {CUP_IN_W:.0f} x {CUP_DEPTH:.0f}   "
          f"8 mm of solution is {CUP_IN_L * CUP_IN_W * 8 / 1000:.0f} ml")
    rings = _rings()
    print(f"rings {len(rings)}   id {2 * RING_R:.0f}   lip {LIP:.1f} thick")

    for folder in (out, prev):
        for name in os.listdir(folder):
            if name.endswith((".stl", ".step")):
                os.remove(os.path.join(folder, name))

    for name, solid in (("faceplate", plate), ("cup", well)):
        cq.exporters.export(solid, os.path.join(out, name + ".stl"),
                            tolerance=0.05, angularTolerance=0.15)
        cq.exporters.export(solid, os.path.join(out, name + ".step"))

    dip_plate = _y_up(plate).translate((0, CUP_H + 30, 0))
    dip_cup = _y_up(well)
    print_plate = _y_up(plate).translate((-(CUP_L / 2 + 24), 0, 0))
    print_cup = _y_up(well).translate((PLATE_L / 2 + 24, 0, 0))
    preview = {
        "dip_faceplate": dip_plate,
        "dip_cup": dip_cup,
        "print_faceplate": print_plate,
        "print_cup": print_cup,
    }
    for name, solid in preview.items():
        cq.exporters.export(solid, os.path.join(prev, name + ".stl"),
                            tolerance=0.12, angularTolerance=0.35)
    print("wrote stl/ and preview/")


if __name__ == "__main__":
    main()
