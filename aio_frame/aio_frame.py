"""
Screen holder for a 15.6" panel, an LCD controller, and a Pi.

One solid upright and one solid base. The glass overhangs both sides. The
Pi lies in a pocket on the base. The controller stands against the spine,
on a ledge that follows the glass. Both tall prints lie on their side, so
that ledge is in the layer and needs no supports. Power leaves the viewer's
right.

`one_stand` is that shape as a single print. `two_cradle` and `two_base`
are the same shape split so the cradle slides into the base from the left.

World coordinates: X across, Y up, Z back. +X is the viewer's left when
facing the screen, so the power side is -X. Millimetres.
`/tmp/cqenv/bin/python aio_frame.py`
"""
import math
import os
import cadquery as cq

# --------------------------------------------------------------- PARAMETERS
# Measured glass: 14.125 in wide, 8.25 in tall. The slot is 6 mm, a little
# deeper than the 5.7 mm panel, which is how the first print fit.
PW = 14.125 * 25.4
PH = 8.25 * 25.4
PT = 6.0
TILT = 12.0

# Pi Model B+. Same 85 x 56 outline as the later B+ boards. Power, HDMI, and
# the audio jack share one long edge, facing the viewer's right, so the board
# is 56 mm across and 85 mm front to back. USB and Ethernet face the back.
# The controller is 140 x 60, already rounded up. Its port edge is the long
# one, so it stands in the spine: 60 mm across, 140 mm up the glass.
PI_X, PI_Z = 56.0, 85.0
CTRL_ACROSS, CTRL_ALONG = 60.0, 140.0
CTRL_U0 = 58.0              # where the controller starts, up the glass
CLEAR = 0.8                 # pocket outline is this much larger than the PCB
BTN_L, BTN_W = 86.0, 22.0   # button-strip slot, a guess from the photo

GAP = 0.80                  # air behind the glass, before the back plate
SEAT = 0.40                 # air under the glass
HOOK_GAP = 1.6              # air above the glass, so the bottom can ride the lip
BACK_T = 12.0
FRONT_LIP = 3.4             # lip thickness in front of the glass
LIP_H = 4.6                 # lip rises this far; the upper part is a lead-in
HOOK_DROP = 6.0             # hook covers this much of the top front
HOOK_T = 2.8                # hook tongue thickness
BASE_T = 10.0
RAISE = 8.0                 # glass bottom sits this far above the base top
WALL = 4.0
RIGHT_LIP = 3.0             # low wall on the power side
RIGHT_H = 3.6
WALL_H = 12.0
GUSSET = 34.0               # brace depth behind the back plate
RECESS = 1.5                # pocket floor drops so solder clears
RIM = 1.8
STOP = 5.0                  # dovetail stop on the power side
NECK_W, HEAD_W = 12.0, 18.0
NECK_H, HEAD_H = 3.2, 3.6
SLACK = 0.25                # dovetail play on each side

# --------------------------------------------------------------- DERIVED
T = math.radians(TILT)
CT, ST = math.cos(T), math.sin(T)
YB = BASE_T + RAISE
ZB = FRONT_LIP * CT
T_PLATE0 = PT + GAP
T_PLATE1 = PT + GAP + BACK_T
W = max(RIGHT_LIP + CTRL_ACROSS + CLEAR + WALL, BTN_L + 10.0)
X0, X1 = -W / 2, W / 2
X_IN0 = X0 + RIGHT_LIP


def ut_yz(u, t):
    """Panel coordinates to world YZ. u grows up the glass, t grows toward the back."""
    return (YB + u * CT - t * ST, ZB + u * ST + t * CT)


def _wp(shape):
    if isinstance(shape, cq.Workplane):
        return shape
    return cq.Workplane("XY").newObject([shape])


def world_box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def extrude_yz(pts, x0, x1):
    solid = cq.Workplane("YZ").polyline(list(pts)).close().extrude(x1 - x0)
    return solid.translate((x0, 0, 0))


def extrude_ut(u0, u1, t0, t1, x0, x1):
    quad = [ut_yz(u0, t0), ut_yz(u1, t0), ut_yz(u1, t1), ut_yz(u0, t1)]
    return extrude_yz(quad, x0, x1)


def clip_y(solid, y0, y1):
    bb = solid.val().BoundingBox()
    block = world_box(bb.xmin - 4, bb.xmax + 4, y0, y1, bb.zmin - 4, bb.zmax + 4)
    return solid.intersect(block)


def fuse(parts, name="solid"):
    solid = _wp(parts[0])
    for index, part in enumerate(parts[1:], start=1):
        solid = solid.union(part)
        n = len(solid.solids().vals())
        if n != 1:
            raise SystemExit(f"fuse {name} split at part {index} into {n} solids")
    return solid


def t_profile(zc, neck, head, y_top, neck_h, head_h):
    y_neck = y_top - neck_h
    y_bot = y_neck - head_h
    hn, hh = neck / 2, head / 2
    return [
        (y_top, zc - hn), (y_top, zc + hn),
        (y_neck, zc + hn), (y_neck, zc + hh),
        (y_bot, zc + hh), (y_bot, zc - hh),
        (y_neck, zc - hh), (y_neck, zc - hn),
    ]


def to_origin(solid):
    bb = solid.val().BoundingBox()
    return solid.translate((-bb.xmin, -bb.ymin, -bb.zmin))


def _inside(solid, p):
    return solid.val().isInside(cq.Vector(*p))


def _hit(a, b):
    hit = a.intersect(b)
    sols = hit.solids().vals()
    return sum(v.Volume() for v in sols) if sols else 0.0


def _report(name, solid):
    bb = solid.val().BoundingBox()
    print(f"{name:16s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  "
          f"vol={solid.val().Volume() / 1000:7.1f} cm3")
    return bb


def _expect(cond, msg):
    if not cond:
        raise SystemExit("check failed: " + msg)


def panel_box():
    return extrude_ut(0, PH, 0, PT, -PW / 2, PW / 2)


def pocket_walls(x_in1, z0, z1, low_back=False, front_gap=0.0, left_gap=16.0):
    """Walls around a pocket. The power side (-X) is always low.

    low_back drops the rear wall so plugs on that edge clear it.
    front_gap opens the screen-side wall. left_gap opens the far wall.
    """
    y0, y1 = BASE_T, BASE_T + WALL_H
    y_low = BASE_T + RIGHT_H
    parts = [world_box(X_IN0 - RIGHT_LIP, X_IN0, BASE_T, y_low, z0, z1)]
    if left_gap > 0:
        zc = (z0 + z1) / 2
        parts.append(world_box(x_in1, x_in1 + WALL, y0, y1, z0, zc - left_gap / 2))
        parts.append(world_box(x_in1, x_in1 + WALL, y0, y1, zc + left_gap / 2, z1))
    else:
        parts.append(world_box(x_in1, x_in1 + WALL, y0, y1, z0, z1))
    if front_gap > 0:
        xc = (X_IN0 + x_in1) / 2
        parts.append(world_box(X_IN0 - RIGHT_LIP, xc - front_gap / 2, y0, y1, z0 - WALL, z0))
        parts.append(world_box(xc + front_gap / 2, x_in1 + WALL, y0, y1, z0 - WALL, z0))
    else:
        parts.append(world_box(X_IN0 - RIGHT_LIP, x_in1 + WALL, y0, y1, z0 - WALL, z0))
    y_back = y_low if low_back else y1
    parts.append(world_box(X_IN0 - RIGHT_LIP, x_in1 + WALL, BASE_T, y_back, z1, z1 + WALL))
    return parts


def recess_box(x_in1, z0, z1, depth=RECESS):
    return world_box(X_IN0 + RIM, x_in1 - RIM, BASE_T - depth, BASE_T + 0.2,
                     z0 + RIM, z1 - RIM)


def _pcb(x_len, z0, z1):
    x1 = X_IN0 + x_len + CLEAR
    return world_box(X_IN0 + 0.3, x1 - 0.3, BASE_T + 0.25, BASE_T + 1.9, z0 + 0.3, z1 - 0.3)


def _right_plug(z_center, z_span, reach):
    """A plug hanging over the low right wall. z_center is measured from the pocket's front."""
    return world_box(X_IN0 - RIGHT_LIP - reach, X_IN0 - 0.4,
                     BASE_T + RIGHT_H + 0.6, BASE_T + 14,
                     z_center - z_span / 2, z_center + z_span / 2)


def _spine_plug(u_center, u_span, reach):
    """A plug on the controller's right edge. u_center is up the glass."""
    return extrude_ut(u_center - u_span / 2, u_center + u_span / 2,
                      T_PLATE1 + 1.2, T_PLATE1 + 10,
                      X_IN0 - reach, X_IN0 - 0.6)


def controller_meshes():
    """Board against the spine, ports leaving the right edge, from the bottom up."""
    board = extrude_ut(CTRL_U0 + 0.6, CTRL_U0 + CTRL_ALONG - 0.8,
                       T_PLATE1 + 0.6, T_PLATE1 + 2.2,
                       X_IN0 + 0.5, X_IN0 + CTRL_ACROSS + CLEAR - 0.6)
    u = CTRL_U0
    plugs = {
        "ctrl_power": _spine_plug(u + 16, 12, 12),
        "ctrl_vga": _spine_plug(u + 40, 16, 14),
        "ctrl_dvi": _spine_plug(u + 66, 18, 16),
        "ctrl_hdmi": _spine_plug(u + 94, 16, 16),
        "ctrl_audio": _spine_plug(u + 118, 10, 10),
    }
    return board, plugs


def pi_meshes(z0, z1):
    """Model B+ plugs. Centres are millimetres along the port edge from the screen end."""
    x1 = X_IN0 + PI_X + CLEAR
    power = _right_plug(z0 + 10.6, 12, 10)
    hdmi = _right_plug(z0 + 32.0, 20, 16)
    audio = _right_plug(z0 + 53.5, 10, 8)
    usb = world_box(X_IN0 + 2, x1 - 2, BASE_T + RIGHT_H + 0.6, BASE_T + 16,
                    z1 - 1.0, z1 + WALL + 14)
    return _pcb(PI_X, z0, z1), power, hdmi, audio, usb


def build():
    plate = clip_y(extrude_ut(-6, PH + 4, T_PLATE0, T_PLATE1, X0, X1), BASE_T - 1, 400)
    seat = clip_y(extrude_ut(-16, -SEAT, -FRONT_LIP, T_PLATE0 + 0.3, X0, X1), BASE_T - 1, 400)
    lip = extrude_ut(-1.2, LIP_H, -FRONT_LIP, -0.35, X0, X1)
    cap = extrude_ut(PH + HOOK_GAP, PH + HOOK_GAP + HOOK_T, -0.2, T_PLATE1, X0, X1)

    tongues = []
    chamfers = []
    span = 18.0
    margin = 14.0
    for x_a in (X0 + margin, X1 - margin - span):
        x_b = x_a + span
        drop = extrude_ut(PH - HOOK_DROP, PH + HOOK_GAP, -HOOK_T - 0.4, -0.35, x_a, x_b)
        bridge = extrude_ut(PH + HOOK_GAP - 0.4, PH + HOOK_GAP + HOOK_T, -HOOK_T - 0.4, 0.6, x_a, x_b)
        tongues.append(fuse([drop, bridge], "tongue"))
        chamfers.append(extrude_yz([
            ut_yz(PH - HOOK_DROP, -0.35),
            ut_yz(PH - HOOK_DROP + 2.6, -0.35),
            ut_yz(PH - HOOK_DROP, -0.35 - 2.6),
        ], x_a - 0.2, x_b + 0.2))
    # Lead-in on the bottom lip. The lower 2 mm stays square and keeps the glass.
    chamfers.append(extrude_yz([
        ut_yz(2.0, -0.35),
        ut_yz(LIP_H, -0.35),
        ut_yz(LIP_H, -0.35 - (LIP_H - 2.0)),
    ], X0 - 0.2, X1 + 0.2))

    # Bite 2 mm into the plate so the brace fuses, then run back along the base.
    # The apex stays below the controller, which occupies the spine above it.
    t_bite = T_PLATE1 - 2.0
    u_low = (BASE_T - 1 - YB + t_bite * ST) / CT
    y_low, z_low = ut_yz(u_low, t_bite)
    y_high, z_high = ut_yz(40, t_bite)
    _, z_root = ut_yz(u_low, T_PLATE1)
    gusset = extrude_yz([
        (y_low, z_low),
        (y_high, z_high),
        (BASE_T - 1, z_root + GUSSET),
    ], X0, X1)

    # Controller channel on the back of the spine. The ledge follows the glass,
    # so the board sits flat on it. Both tall prints lie on their side, which
    # puts this ledge in the layer instead of out in the air.
    ctrl_x1 = X_IN0 + CTRL_ACROSS + CLEAR
    u_top = CTRL_U0 + CTRL_ALONG
    ledge = extrude_ut(CTRL_U0 - 8, CTRL_U0 + 0.2, T_PLATE1 - 3, T_PLATE1 + 14,
                       X_IN0 - 0.6, ctrl_x1 + 0.4)
    stop = extrude_ut(CTRL_U0 - 1, CTRL_U0 + 4.0, T_PLATE1 + 10.5, T_PLATE1 + 14.5,
                      X_IN0 - 0.6, ctrl_x1 + 0.4)
    cheek = extrude_ut(CTRL_U0 - 2, u_top - 1, T_PLATE1 - 2, T_PLATE1 + 7,
                       ctrl_x1, ctrl_x1 + WALL)
    # Lips sit behind the board, so it drops in from the top and cannot fall off the right.
    tab = extrude_ut(CTRL_U0 - 2.0, CTRL_U0 + 8, T_PLATE1 + 3.6, T_PLATE1 + 7,
                     X_IN0 - 3.0, X_IN0 + 1.6)
    tab_stem = extrude_ut(u_top - 8, u_top + 1, T_PLATE1 - 2, T_PLATE1 + 7,
                          X_IN0 - 3.0, X_IN0 + 0.2)
    tab_top = extrude_ut(u_top - 8, u_top + 1, T_PLATE1 + 3.2, T_PLATE1 + 7,
                         X_IN0 - 0.4, X_IN0 + 1.6)

    cradle_raw = fuse(
        [plate, seat, lip, cap, gusset, ledge, stop, cheek, tab, tab_stem, tab_top, *tongues],
        "cradle")

    z_pi0 = z_root + GUSSET + 8.0
    z_pi1 = z_pi0 + PI_Z + CLEAR
    z_heel = z_pi1 + WALL + 8.0
    _, z_lip = ut_yz(0, -FRONT_LIP)
    # In front of the glass, so the buttons can be pressed while looking at the screen.
    btn_z1 = -3.0
    btn_z0 = btn_z1 - 18.0
    btn_x0 = X0 + 4.0
    btn_x1 = btn_x0 + BTN_L

    base = world_box(X0, X1, 0, BASE_T, z_lip, z_heel)
    # The button strip sits in the foot, in front of the glass, open on top.
    foot = world_box(X0, X1, 0, BASE_T, btn_z0 - 2.5, z_lip + 0.8)
    walls = pocket_walls(X_IN0 + PI_X + CLEAR, z_pi0, z_pi1,
                         low_back=True, front_gap=16.0, left_gap=0.0)
    base_raw = fuse([base, foot, *walls], "base")

    slot = extrude_ut(CTRL_U0 + 28, CTRL_U0 + 78, T_PLATE0 - 0.3, T_PLATE1 + 0.6,
                      X_IN0 + 10, X_IN0 + 38)
    btn_cut = world_box(btn_x0 + 1.6, btn_x1 - 1.6, BASE_T - 6.0, BASE_T + 0.4,
                        btn_z0 + 1.6, btn_z1 - 1.6)
    recesses = [
        # The microSD holder hangs under the Pi.
        recess_box(X_IN0 + PI_X + CLEAR, z_pi0, z_pi1, depth=2.5),
    ]

    zc = z_root + 18.0
    # The head has to stay inside the slot head. A shared neck_h puts the
    # tongue's wide part up into the slot's narrow neck.
    dovetail = extrude_yz(
        t_profile(zc, NECK_W, HEAD_W, BASE_T + 0.3, NECK_H, HEAD_H),
        X0 + STOP, X1 + 0.4)
    tongue = extrude_yz(
        t_profile(zc, NECK_W - 2 * SLACK, HEAD_W - 2 * SLACK,
                  BASE_T + 1.4, NECK_H + 1.3, HEAD_H - 0.7),
        X0 + STOP + 0.45, X1 - 0.3)

    one = fuse([clip_y(cradle_raw, BASE_T - 0.6, 500), base_raw], "one")
    for cut in (slot, btn_cut, *chamfers, *recesses):
        one = one.cut(cut)

    two_cradle = clip_y(cradle_raw, BASE_T + 0.15, 500)
    two_cradle = fuse([two_cradle, tongue], "two cradle")
    for cut in (slot, *chamfers):
        two_cradle = two_cradle.cut(cut)

    two_base = base_raw.cut(dovetail).cut(btn_cut)
    for cut in recesses:
        two_base = two_base.cut(cut)

    ctrl, ctrl_plugs = controller_meshes()
    pi, pi_power, pi_hdmi, pi_audio, pi_usb = pi_meshes(z_pi0, z_pi1)
    keys = world_box(btn_x0 + 2.4, btn_x1 - 2.4, BASE_T - 4.2, BASE_T - 1.4,
                     btn_z0 + 2.6, btn_z1 - 2.6)
    boards = {
        "ctrl": ctrl, "pi": pi, "keys": keys,
        "pi_power": pi_power, "pi_hdmi": pi_hdmi, "pi_audio": pi_audio, "pi_usb": pi_usb,
    }
    boards.update(ctrl_plugs)
    layout = {
        "z_root": z_root, "z_pi0": z_pi0, "z_pi1": z_pi1,
        "z_heel": z_heel, "z_lip": z_lip, "zc": zc,
        "btn_z0": btn_z0, "btn_z1": btn_z1, "btn_x0": btn_x0, "btn_x1": btn_x1,
    }
    return one, two_cradle, two_base, boards, layout


def lay_base_down(solid):
    """Floor on the bed, pockets and hooks pointing up."""
    return to_origin(solid.rotate((0, 0, 0), (1, 0, 0), 90))


def lay_cradle(solid):
    """Side profile on the bed. Print height is the stand width."""
    laid = solid.rotate((0, 0, 0), (0, 1, 0), -90)
    return to_origin(laid)


def _check(one, cradle, base, layout):
    panel = panel_box()
    _expect(one.val().isValid() and cradle.val().isValid() and base.val().isValid(), "invalid")
    _expect(len(one.solids().vals()) == 1, "one piece is not a single solid")
    _expect(len(cradle.solids().vals()) == 1, "cradle is not a single solid")
    _expect(len(base.solids().vals()) == 1, "base is not a single solid")

    hit = _hit(panel, one)
    print(f"panel x stand   {hit:8.2f} mm3")
    _expect(hit < 0.1, "panel collides with the stand")
    joint = _hit(cradle, base)
    print(f"cradle x base   {joint:8.2f} mm3")
    _expect(joint < 2.0, "cradle and base collide")

    # Glass top is under a side hook, glass bottom is over the ledge, pocket is open.
    hook_x = X0 + 14.0 + 9.0
    top_y, top_z = ut_yz(PH - 1.0, -1.2)
    _expect(_inside(one, (hook_x, top_y, top_z)), "top hook missing")
    bot_y, bot_z = ut_yz(-1.0, 1.0)
    _expect(_inside(one, (0, bot_y, bot_z)), "bottom ledge missing")
    cy, cz = ut_yz(CTRL_U0 + 50.0, T_PLATE1 + 3.5)
    _expect(not _inside(one, (X_IN0 + 24.0, cy, cz)), "controller channel is filled")
    ly, lz = ut_yz(CTRL_U0 - 2.0, T_PLATE1 + 6.0)
    _expect(_inside(one, (X_IN0 + 20.0, ly, lz)), "controller ledge missing")
    sy, sz = ut_yz(CTRL_U0 + 50.0, (T_PLATE0 + T_PLATE1) / 2)
    _expect(not _inside(one, (X_IN0 + 22.0, sy, sz)), "ribbon slot missing")
    bcx = (layout["btn_x0"] + layout["btn_x1"]) / 2
    bcz = (layout["btn_z0"] + layout["btn_z1"]) / 2
    _expect(not _inside(one, (bcx, BASE_T - 2.0, bcz)), "button slot is filled")
    _expect(_inside(one, (bcx, BASE_T - 7.0, bcz)), "button slot floor missing")
    pix = X_IN0 + (PI_X + CLEAR) / 2
    _expect(not _inside(one, (pix, BASE_T + RIGHT_H + 2, layout["z_pi1"] + WALL / 2)),
            "pi usb wall is too tall")
    _expect(not _inside(one, (X_IN0 - RIGHT_LIP / 2, BASE_T + RIGHT_H + 2, layout["z_pi0"] + 32)),
            "pi hdmi wall is too tall")

    # Open the glass 18 degrees toward the viewer. The ledge still holds the
    # bottom edge, and the glass is clear of the hooks.
    # Axis is the bottom front edge. Negative angle swings the top toward the viewer.
    # A small lift is the glass riding the lip lead-in.
    up = cq.Vector(0, CT, ST)

    def swing(angle, lift):
        return panel.rotate((0, YB, ZB), (1, YB, ZB), angle).translate(up.multiply(lift))

    for angle in (-12, -20):
        hit = _hit(swing(angle, 1.4), one)
        print(f"open {angle:4d} deg   {hit:8.1f} mm3")
    _expect(_hit(swing(-20, 1.4), one) < 5.0, "hooks block the tilt-in")

    # On its side, the spine ledge is part of the layer. Upright, that ledge
    # would be a shelf and would need supports.
    one_bed = lay_cradle(one)
    cradle_bed = lay_cradle(cradle)
    base_bed = lay_base_down(base)
    ob, cb, bb = _report("one on bed", one_bed), _report("cradle on bed", cradle_bed), _report("base on bed", base_bed)
    _expect(ob.xlen < 256 and ob.ylen < 256, "one piece misses the plate")
    _expect(cb.xlen < 256 and cb.ylen < 256, "cradle misses the plate")
    _expect(bb.xlen < 256 and bb.ylen < 256, "base misses the plate")
    _expect(abs(ob.zlen - one.val().BoundingBox().xlen) < 1.5, "one piece not on its side")
    return one_bed, cradle_bed, base_bed


def write_outputs():
    here = os.path.dirname(os.path.abspath(__file__))
    out, prev = os.path.join(here, "stl"), os.path.join(here, "preview")
    os.makedirs(out, exist_ok=True)
    os.makedirs(prev, exist_ok=True)

    one, cradle, base, boards, layout = build()
    print(f"stand width {W:.1f}   panel {PW:.1f} x {PH:.1f} x {PT:.1f}")
    print("layout " + "  ".join(f"{k}={v:.1f}" for k, v in layout.items()))
    one_bed, cradle_bed, base_bed = _check(one, cradle, base, layout)
    for key, solid in boards.items():
        hit = _hit(solid, one)
        print(f"{key:12} x stand {hit:8.2f} mm3")
        _expect(hit < 1.0, f"{key} intersects the stand")

    prints = {"one_stand": one_bed, "two_cradle": cradle_bed, "two_base": base_bed}
    for name, solid in prints.items():
        cq.exporters.export(solid, os.path.join(out, name + ".stl"),
                            tolerance=0.05, angularTolerance=0.2)
        cq.exporters.export(solid, os.path.join(out, name + ".step"))
    for name in os.listdir(out):
        stem, ext = os.path.splitext(name)
        if ext.lower() in (".stl", ".step") and stem not in prints:
            os.remove(os.path.join(out, name))

    panel = panel_box()
    preview = {
        "one_stand": one,
        "one_panel": panel,
        "two_cradle": cradle,
        "two_base": base,
        "two_panel": panel,
    }
    for key in boards:
        preview["one_" + key] = boards[key]
        preview["two_" + key] = boards[key]
    written = set()
    for name, solid in preview.items():
        cq.exporters.export(solid, os.path.join(prev, name + ".stl"),
                            tolerance=0.1, angularTolerance=0.3)
        written.add(name + ".stl")
    for name in os.listdir(prev):
        if name.lower().endswith(".stl") and name not in written:
            os.remove(os.path.join(prev, name))
    print("wrote stl/ and preview/")


if __name__ == "__main__":
    write_outputs()
