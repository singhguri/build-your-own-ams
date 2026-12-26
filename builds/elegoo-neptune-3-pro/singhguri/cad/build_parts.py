"""Builds every printed part with SolidCraft (solidcraft-cli). All sizes in mm.

    python build_parts.py [part ...]

Each part is modelled in its print orientation. Change a number here and run it again:
it writes cad/<part>.sc, step/<part>.step and stl/<part>.stl.
"""
import json, math, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.environ.get("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli") or os.path.expandvars(
    r"%LOCALAPPDATA%\Programs\SolidCraft\solidcraft-cli.exe")

# ---- rack -------------------------------------------------------------------
BAY = 166.0          # clear width between two frames (two spools)
LANE = BAY / 2       # one spool lane
FRAME_T = 10.0
ROD = 8.5            # clearance for M8 or 5/16 in rod
ROLLER_Y = 45.0      # roller rods at y = +-45 (spool centre is y = 0)
ROLLER_Z = 22.0
TIE = (-102.0, 72.0) # third rod, behind the motors
SHELF_Y = -136.0     # motor axis line
SHELF_TOP = 128.0
TRAY_Y = -127.0
TRAY_BOT = 12.0
SHELF_T = 8.0
TENON_W, TENON_L = 32.0, 4.8
FIT = 0.4            # total clearance in the frame slots
# ---- wheels (608 bearing 22 x 8 x 7) ----------------------------------------
WHEEL_L, WHEEL_IN = 13.5, 26.25   # length, distance from lane centre to its inner face
BRG_D, BRG_W, BRG_OUT = 22.1, 7.0, 0.2
# ---- tool head joiner, origin = filament axis at the top of the extruder inlet
ANG = 16.0           # angle of the four inlets
CUT = 9.0            # height of the blade: the joiner starts here, the cutter base is below it
MERGE = CUT+20       # height where they meet
SW_X = 10.5          # filament axis to the switch's mounting hole line
BALL_Z = CUT+12
BACK = 6.8          # flat back of the joiner, where the bracket bolts on
EAR_X, EAR_Z, EAR_TOP = 16.5, CUT+34, CUT+38.5

# ---- cutter: a 9 mm snap-off blade piece (2 segments) on a slider, pushed by a lever
PIVOT = (22.0, 10.0)
ARM_L, ARM_W = 30.0, 8.0
OPEN, SHUT = 18.0, -11.0            # lever angle, waiting and after the cut
SLIDE_W = 11.1; NOSE_R = SLIDE_W/2
EDGE = 2.5                          # blade edge to filament axis while waiting
BOLTS = ((-2.5, -10.4), (9.5, -10.4))
STOP_X = 137.2                      # stop screw head, from the middle of the frame


def slider_x(angle):
    """Centre of the slider's round nose for a lever angle in degrees."""
    t = math.radians(angle)
    return PIVOT[0]+(PIVOT[1]*math.sin(t)-(ARM_W/2+NOSE_R))/math.cos(t)


class Part:
    def __init__(s): s.c = []; s.n = 0
    def do(s, cmd, **p): s.c.append({"command": cmd, "params": p}); return s
    def poly(s, pts, plane="XY", offset=None):
        s.n += 1; s.sk = f"S{s.n}"
        p = {"plane": plane, "name": s.sk}
        if offset is not None: p["offset"] = offset
        s.do("sketch.create", **p)
        s.do("sketch.line", points=[list(map(float, q)) for q in pts], closed=True, infer=False)
        return s.do("sketch.finish")
    def extrude(s, d, op="new", **k): return s.do("solid.extrude", sketch=s.sk, distance=d, operation=op, **k)
    def cyl(s, d, h, base, axis="Z", op="cut"):
        return s.do("solid.cylinder", diameter=d, height=h, base=list(base), axis=axis, operation=op)
    def box(s, a, b, op="cut"):
        return s.do("solid.box", length=b[0]-a[0], width=b[1]-a[1], height=b[2]-a[2], corner=list(a), operation=op)
    def revolve(s, pts, origin, xdir, ydir, op="cut"):
        s.poly(pts, {"origin": list(origin), "x_dir": list(xdir), "y_dir": list(ydir)})
        return s.do("solid.revolve", sketch=s.sk, axis="y", operation=op)


def rect(x0, y0, x1, y1, c=0):
    if not c: return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c)]


def frame():
    p = Part()
    p.poly([(-162, 3), (-159, 0), (-138, 0), (-134, 4), (28, 4), (32, 0), (53, 0), (56, 3), (56, 28), (49, 36),
            (-60, 36), (-70, 46), (-108, 131), (-115, 138), (-157, 138), (-162, 133)]).extrude(FRAME_T)
    p.poly(rect(-148, 32, -115, 107, 6), offset=-1).extrude(FRAME_T+2, "cut")
    p.poly(rect(-28, 12, 28, 28, 5), offset=-1).extrude(FRAME_T+2, "cut")
    w = (TENON_W+FIT)/2
    p.poly(rect(SHELF_Y-w, SHELF_TOP-SHELF_T-FIT/2, SHELF_Y+w, SHELF_TOP+FIT/2), offset=-1).extrude(FRAME_T+2, "cut")
    p.poly(rect(TRAY_Y-w, TRAY_BOT-FIT/2, TRAY_Y+w, TRAY_BOT+SHELF_T+FIT/2), offset=-1).extrude(FRAME_T+2, "cut")
    for y, z in ((-ROLLER_Y, ROLLER_Z), (ROLLER_Y, ROLLER_Z), TIE):
        p.cyl(ROD, FRAME_T+2, (y, z, -1))
    return p


def feeder_shelf():
    """Printed upside down: z = 0 is the top face the BMG feeders sit on."""
    p = Part(); b, t = BAY/2, BAY/2+TENON_L; w = TENON_W/2
    p.poly([(-b, -26), (b, -26), (b, -w), (t, -w), (t, w), (b, w), (b, 26), (-b, 26), (-b, w), (-t, w), (-t, -w), (-b, -w)])
    p.extrude(SHELF_T)
    for x in (-LANE/2, LANE/2):
        p.box((x-21.5, -21.5, 3.5), (x+21.5, 21.5, SHELF_T+1))        # locates the NEMA 17
        p.cyl(23, 6, (x, 0, -1))
        for i in (-15.5, 15.5):
            for j in (-15.5, 15.5): p.cyl(3.4, 6, (x+i, j, -1))
    return p


def tray():
    p = Part(); b, t = BAY/2, BAY/2+TENON_L; w = TENON_W/2
    p.poly(rect(-b, -33, b, 31)).extrude(4)
    p.box((-t, -w, 0), (-b+10, w, SHELF_T), "join")
    p.box((b-10, -w, 0), (t, w, SHELF_T), "join")
    bx, by = -68.0, -29.0                                              # SKR Pico corner (85 x 56 board)
    for x, y in ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)):
        p.cyl(6.4, 6, (bx+x, by+y, 3), op="join"); p.cyl(2.1, 8, (bx+x, by+y, 2))
    for x in (30, 50):                                                 # zip tie slots
        for y in (-22, 16): p.box((x, y, -1), (x+3.5, y+7, 5))
    return p


def wheel():
    return Part().revolve([(9.5, 0), (17, 0), (17, 2), (14, 5), (14, WHEEL_L), (BRG_D/2, WHEEL_L),
                           (BRG_D/2, WHEEL_L-BRG_W+BRG_OUT), (9.5, WHEEL_L-BRG_W+BRG_OUT)],
                          (0, 0, 0), (1, 0, 0), (0, 0, 1), "new")


def tube(length):
    return Part().revolve([(4.3, 0), (6, 0), (6, length), (4.3, length)], (0, 0, 0), (1, 0, 0), (0, 0, 1), "new")
def spacer_long(): return tube(2*(WHEEL_IN-BRG_OUT))
def spacer_short(): return tube(LANE/2-(WHEEL_IN-BRG_OUT)-BRG_W)


def hexagon(x, y, flats=5.7):
    h = flats/2/math.cos(math.pi/6)
    return [(x+h*math.cos(math.radians(30+60*i)), y+h*math.sin(math.radians(30+60*i))) for i in range(6)]


FOOT = [(-7.2, -13.6), (13.2, -13.6), (15.5, -5.7), (19, 4), (26.2, 6.5), (26.2, 14.2), (17.5, 14.2), (17, 9), (-7.2, 9)]


def cutter_base():
    """Sits over the extruder inlet. The slider and blade drop in from above, the joiner closes it."""
    p = Part()
    p.poly(FOOT, offset=-1.5).extrude(3.5)                              # floor
    p.poly([(-7.2, -13.6), (13.2, -13.6), (14.2, -5.7), (3.3, -5.7), (3.3, 5.7), (16.5, 5.7), (16.5, 9), (-7.2, 9)],
           offset=1).extrude(CUT-1, "join")                              # walls round the slider
    p.cyl(5.0, CUT-1, (*PIVOT, 1), op="join")                            # lever axle
    p.revolve([(0, -3), (4.6, -3), (4.6, 0.2), (2, 0.2), (1.2, 1.8), (1.2, 7.4), (2, 8.4), (2, 12), (0, 12)],
              (0, 0, 0), (1, 0, 0), (0, 0, 1))
    p.box((-5.6, -4.9, CUT-0.6), (5, 4.9, CUT+1))                        # blade slot
    for x, y in (*BOLTS, PIVOT):
        p.cyl(3.2, 14, (x, y, -2)); p.cyl(6.2, 2.4, (x, y, -2))
    return p


def cutter_slider():
    """x = 0 is the middle of the round nose, the blade points to -x."""
    p = Part(); w = NOSE_R; f = 8.5-slider_x(OPEN); h = 6.85
    p.poly([(f, -w), (0, -w)]+[(w*math.cos(math.radians(a)), w*math.sin(math.radians(a))) for a in range(-80, 81, 10)]+[(0, w), (f, w)]).extrude(h)
    k = math.tan(math.radians(30)); back = EDGE-slider_x(OPEN)+9/math.cos(math.radians(30))+0.1
    p.poly([(f-9, -4.45), (back-4.45*k, -4.45), (back+4.45*k, 4.45), (f-9, 4.45)], offset=h-0.5).extrude(2, "cut")
    p.box((f-1, -2.5, -1), (f+9.5, 2.5, 5))                              # pen spring
    return p


def cutter_lever():
    p = Part(); w = ARM_W/2
    p.poly([(-w, 0), (-w, -ARM_L)]+[(w*math.cos(math.radians(a)), -ARM_L+w*math.sin(math.radians(a))) for a in range(190, 351, 10)]+[(w, -ARM_L), (w, 0)]).extrude(6.6)
    p.cyl(9, 6.6, (0, 0, 0), op="join"); p.cyl(5.3, 9, (0, 0, -1))
    return p


def cutter_stop():
    """Printed upside down, so y is flipped too: y = towards the front, z = 756 minus the height in Elegoo's CAD."""
    p = Part(); top = 756.0; z = top-745.55
    p.poly([(164, 89), (145, 89), (145, 76), (164, 76), (164, 16), (212, 16), (212, 24), (178, 89)]).extrude(top-743)
    p.poly(rect(164, 16, 212, 24)).extrude(top-724, "join")
    p.cyl(11, 80, (178.7, 19.2, z), "Y"); p.cyl(5.4, 12, (178.7, 10, z), "Y")   # wheel bolt, 3.2 mm under its head
    p.cyl(2.8, 20, (144, 82.5, top-747.8), "X")                                  # M3 x 20 stop screw cuts its own thread
    return p


def hub():
    p = Part(); c = CUT
    front = [(-6.5, c), (13.5, c), (13.5, c+17), (6.5, c+20.5), (13, c+36), (13, c+54), (-13, c+54), (-13, c+36), (-6.5, c+22)]
    side = [(-7, c), (BACK, c), (BACK, EAR_TOP+0.5), (13, c+45.2), (13, c+54), (-13, c+54), (-13, c+36), (-7, c+22)]
    p.poly(front, {"origin": [0, 40, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}).extrude(80)
    p.poly(side, {"origin": [-40, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}).extrude(80, "intersect")
    p.poly(FOOT, offset=c).extrude(3, "join")                            # foot that closes the cutter
    # ears that bolt to the bracket: flush with the back, above the extruder lever, no overhang past 45 degrees
    p.poly([(-6, c+17), (-20.5, c+31.5), (-20.5, EAR_TOP), (20.5, EAR_TOP), (20.5, c+31.5), (6, c+17)],
           {"origin": [0, BACK, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}).extrude(4, "join")
    for x in (-EAR_X, EAR_X): p.cyl(3.4, 8, (x, 1, EAR_Z), "Y")
    p.cyl(2.4, MERGE+0.6-c+1, (0, 0, c-1))                               # the blade shears against this hole
    # four inlets: channel, PTFE seat, M6 thread bore, flat for the fitting
    a = math.radians(ANG)
    for k in range(4):
        f = math.radians(45+90*k)
        ax = (math.sin(a)*math.cos(f), math.sin(a)*math.sin(f), math.cos(a))
        pr = (math.cos(a)*math.cos(f), math.cos(a)*math.sin(f), -math.sin(a))
        p.revolve([(0, -0.5), (1.2, -0.5), (1.2, 19), (2.1, 21), (2.1, 26), (2.65, 26), (2.65, 33), (24, 33), (24, 70), (0, 70)],
                  (0, 0, MERGE), pr, ax)
    # filament switch: 3/16 in ball + Omron D2F, screwed from the front
    p.box((5.5, -20, c+3), (20, 3, c+20))
    p.cyl(5.0, 6, (0.1, 0, BALL_Z), "X")
    for z in (BALL_Z+1.25, BALL_Z-5.25): p.cyl(1.7, 3.8, (SW_X, 2.5, z), "Y")
    for x, y in (*BOLTS, PIVOT):
        p.cyl(3.2, 5, (x, y, c-1)); p.poly(hexagon(x, y), offset=c+1.6).extrude(3, "cut")
    return p


def hub_test():
    """Foot and switch of the joiner only: try the cutter and the switch before printing the real one."""
    p = hub(); p.box((-40, -40, CUT+19), (40, 40, 99)); return p


def bracket():
    """Printed face down. Sketch x = tool head x, y = height above the extruder inlet, z = towards the X beam."""
    cx = 0.95; L, Rr = -29.05-cx, 30.9-cx; b = 719.2-742.3; t = EAR_TOP
    p = Part()
    p.poly([(L-7.5, b), (L+2.4, b), (L+2.4, CUT+17), (L+14, CUT+28), (Rr-13.5, CUT+28), (Rr-2.35, CUT+17), (Rr-2.35, b), (Rr+7.5, b),
            (Rr+7.5, t-6), (Rr+1.5, t), (L-1.5, t), (L-7.5, t-6)]).extrude(6)
    p.box((L-7.5, b, 5), (L+2.4, -8, 10), "join"); p.box((Rr-2.35, b, 5), (Rr+7.5, -8, 10), "join")   # pads to the shroud tabs
    z = 721.9-742.3
    for x in (L, Rr):                                                  # open slots for the two shroud screws
        p.box((x-1.7, b-1, -1), (x+1.7, z, 11)); p.cyl(3.4, 12, (x, z, -1))
        p.box((x-3.3, b-1, -1), (x+3.3, z, 4)); p.cyl(6.6, 5, (x, z, -1))
    for x in (-EAR_X, EAR_X):
        p.cyl(3.4, 8, (x, EAR_Z, -1))
        p.poly(hexagon(x, EAR_Z), offset=3.4).extrude(4, "cut")
    return p


def tube_comb():
    p = Part(); p.poly(rect(-21, -5, 21, 4, 1.5)).extrude(8)
    for i in range(4):
        x = -15+10*i; p.cyl(4.2, 10, (x, 0.6, -1)); p.box((x-1.65, 0.6, -1), (x+1.65, 6, 9))
    return p


PARTS = {f.__name__: f for f in (frame, feeder_shelf, tray, wheel, spacer_long, spacer_short, cutter_base, cutter_slider,
                                    cutter_lever, cutter_stop, hub, hub_test, bracket, tube_comb)}


def build(name):
    fd, j = tempfile.mkstemp(".json"); os.close(fd)
    json.dump(PARTS[name]().c, open(j, "w"))
    r = subprocess.run([CLI, "run", j, "--quiet", "--save", f"{ROOT}/cad/{name}.sc",
                        "--out", f"{ROOT}/step/{name}.step", "--out", f"{ROOT}/stl/{name}.stl"], capture_output=True, text=True)
    os.remove(j)
    return name, r.returncode, (r.stderr+r.stdout)[-600:]


if __name__ == "__main__":
    bad = 0
    with ThreadPoolExecutor(4) as ex:
        for n, rc, out in ex.map(build, sys.argv[1:] or PARTS):
            print(("ok   " if rc == 0 else "FAIL ")+n, "" if rc == 0 else out); bad |= rc != 0
    sys.exit(bad)
