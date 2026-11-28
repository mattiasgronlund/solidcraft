"""Generate VectorCraft commands for solidcraft#23764's corner-cell schematic.

Numbers come from PROBE_TRACE runs of the probe crates/ssi/tests/corner_touch_probe.rs
(not merged) on solidcore 432006634, whose crates/ssi equals solidcraft f20142d5ff:
  route 1, corner (0, 0), 38 mm rise: valley over t in [0.04534, 1]; swept gap
    [0, 0.04534]; arc over t in [0, 4.052e-8], first point (3.889988e-6, 0),
    last (0, 3.889987e-6) mm; corner value -3.734e-16.
  route 2, corner (1, 1), 19 mm rise: valley over t in [0, 0.03624]; swept
    gap [0.03624, 1]; no arc; corner value +1.656e-17.
  link = 1e-7 x 155.8 mm = 1.558e-5 mm (the issue).
Run: python3 -I gen.py > commands.json
"""

import json
import math

BLUE = "#1f6fb2"
BLACK = "#000000"
PALE_BLUE = "#dce9f5"
GREY = "#999999"
DARK = "#555555"
PALE_GREY = "#f0f0f0"
FONT = "Helvetica"
W, H = 1280, 1010
STAMP = 1795867200  # fixed, for a reproducible file

cmds = []


def add(command, **params):
    cmds.append({"command": command, "params": params})
    return f"${len(cmds) - 1}.id"


def path(d, stroke=BLACK, weight=1.0, dash=None, fill=None):
    ref = add("path.create", anchors=[], d=d, closed=False)
    if fill is None:
        add("paint.setFill", id=ref, none=True)
    else:
        add("paint.setFill", id=ref, color=fill)
    if stroke is None:
        add("paint.setStroke", id=ref, none=True)
    else:
        add("paint.setStroke", id=ref, color=stroke)
        add("stroke.set", id=ref, weight=weight, cap="butt", join="round", dash=dash,
            startArrow=None, endArrow=None, arrowAlign="tip")
    return ref


def poly(points):
    head, *rest = points
    return f"M {head[0]:.4f} {head[1]:.4f} " + " ".join(f"L {x:.4f} {y:.4f}" for x, y in rest)


def line(p, q, **kw):
    return path(poly([p, q]), **kw)


def rect(x, y, w, h, fill=None, stroke=None, weight=1.0):
    ref = add("shape.rectangle", x=x, y=y, width=w, height=h)
    if fill is None:
        add("paint.setFill", id=ref, none=True)
    else:
        add("paint.setFill", id=ref, color=fill)
    if stroke is None:
        add("paint.setStroke", id=ref, none=True)
    else:
        add("paint.setStroke", id=ref, color=stroke)
        add("stroke.set", id=ref, weight=weight, cap="butt", join="miter", dash=None,
            startArrow=None, endArrow=None, arrowAlign="tip")
    return ref


def dot(x, y, r, color):
    ref = add("shape.ellipse", x=x - r, y=y - r, width=2 * r, height=2 * r)
    add("paint.setFill", id=ref, color=color)
    add("paint.setStroke", id=ref, none=True)
    return ref


def text(x, y, s, size=14, bold=False, justify="left"):
    ref = add("text.create", x=x, y=y, text=s, size=size, font=FONT,
              style="Bold" if bold else "Regular", color=BLACK, justify=justify)
    add("text.setStyle", id=ref, fill=BLACK, stroke="none")
    return ref


def leader(p, q):
    return line(p, q, stroke=BLACK, weight=0.75)


# The exact field: g is a positive constant times z_A, with
# z_A proportional to X^2 + Y^2 + X^2 Y^2 / 4096 in mm, X and Y the distances
# from the touch along the patch's edges. A level set X^2 + Y^2 + X^2Y^2/4096 = c.
def level_set(c, n=96):
    pts = []
    xmax = math.sqrt(c)
    for i in range(n + 1):
        # cluster samples where the curve turns towards the X axis
        x = xmax * math.sin(0.5 * math.pi * i / n)
        y2 = (c - x * x) / (1.0 + x * x / 4096.0)
        pts.append((x, math.sqrt(max(y2, 0.0))))
    return pts


L = 280.0  # a patch's side, in points: 96 mm
LEVELS = [24.0 ** 2, 48.0 ** 2, 72.0 ** 2, 96.0 ** 2]

# ---------------------------------------------------------------- the page
rect(0, 0, W, H, fill="#ffffff")
text(40, 50, "The field path loses a touch at a patch's corner", size=20, bold=True)
text(40, 76, "One bicubic patch of the dish A, on its parameters (s, t). The field is g = f(A(s, t)), with f the lid's fitted "
     "degree-4 form. Exactly, g ≥ 0, and it is zero only at", size=12)
text(40, 92, "the touch, where its gradient is zero too. Each run traced the whole patch as one cell. The squares are to scale "
     "in (s, t), and g's scale is 1.", size=12)

# ---------------------------------------------------------------- route 1
X0, Y0 = 560.0, 460.0  # the corner (0, 0): s = 0, t = 0


def p1(s, t):
    return (X0 + L * s, Y0 - L * t)


text(40, 140, "Route 1: the touch at corner (0, 0), rise 38 mm. An arc is traced about the corner, then dropped.",
     size=14, bold=True)
rect(X0, Y0 - L, L, L, fill=PALE_GREY)
for c in LEVELS:
    path(poly([p1(x / 96.0, y / 96.0) for x, y in level_set(c)]), stroke=DARK, weight=1.0)
# the exact valley, g_s = 0: the whole edge s = 0
line(p1(0, 0), p1(0, 1), stroke=GREY, weight=1.5, dash=[7, 5])
# the valley found and proved clear of zero
VALLEY1 = 0.04534087085751516
line(p1(0, VALLEY1), p1(0, 1), stroke=BLACK, weight=3.0)
# the lines below it, swept
for k in (1, 2, 3):
    t = VALLEY1 * k / 4.0
    line(p1(0, t), p1(1, t), stroke=BLACK, weight=0.6)
# a bracket on the swept band
bx = X0 + L + 6
path(poly([(bx - 3, p1(0, VALLEY1)[1]), (bx, p1(0, VALLEY1)[1]), (bx, Y0), (bx - 3, Y0)]),
     stroke=BLACK, weight=0.75)
text(X0, Y0 - L - 8, "t = 1", size=12, justify="center")
text(X0 + L, Y0 + 18, "s = 1", size=12, justify="center")

# the corner's callout and the inset
rect(X0 - 6, Y0 - 6, 12, 12, stroke=DARK, weight=1.0)
dot(X0, Y0, 4.5, BLUE)

IX, IY, IS = 270.0, 460.0, 240.0  # inset: bottom-left corner = (0, 0); IS points across
K = IS / 2.0e-5  # points per mm in the inset
ARC = 3.889988e-6 * K
LINK = 1.558e-5 * K
rect(IX, IY - IS, IS, IS, fill=PALE_GREY)
# f64's g < 0: the quarter disc about the corner bounded by the rounded zero set
disc = [(IX, IY)] + [(IX + ARC * math.cos(a), IY - ARC * math.sin(a))
                     for a in [0.5 * math.pi * i / 48 for i in range(49)]] + [(IX, IY)]
path(poly(disc) + " Z", stroke=None, fill=PALE_BLUE)
# the rounded zero set, and its 3 points
path(poly([(IX + ARC * math.cos(a), IY - ARC * math.sin(a))
           for a in [0.5 * math.pi * i / 48 for i in range(49)]]), stroke=BLACK, weight=2.0)
for a in (0.0, 0.25 * math.pi, 0.5 * math.pi):
    dot(IX + ARC * math.cos(a), IY - ARC * math.sin(a), 3.5, BLACK)
# link about the arc's first point, inside the frame
cx = IX + ARC
a_left = math.pi - math.acos((cx - IX) / LINK)
link_pts = [(cx + LINK * math.cos(a), IY - LINK * math.sin(a))
            for a in [a_left * i / 120 for i in range(121)]]
path(poly(link_pts), stroke=GREY, weight=1.5, dash=[7, 5])
dot(IX, IY, 4.5, BLUE)
rect(IX, IY - IS, IS, IS, stroke=DARK, weight=1.0)
leader((X0 - 6, Y0), (IX + IS, IY))

# inset labels
text(335, 372, "rounded zero set:", size=12)
text(335, 387, "an arc of 3 points,", size=12)
text(335, 402, "radius 3.9e-6 mm", size=12)
leader((333, 398), (IX + ARC * math.cos(0.25 * math.pi) + 3, IY - ARC * math.sin(0.25 * math.pi) - 3))
link_y = IY - math.sqrt(LINK ** 2 - (cx - IX) ** 2)
text(262, link_y - 4, "link = 1.6e-5 mm about", size=12, justify="right")
text(262, link_y + 12, "the arc's first point", size=12, justify="right")
leader((264, link_y), (IX - 1, link_y))
text(262, IY - 8, "g < 0 in f64", size=12, justify="right")
leader((264, IY - 12), (IX + 18, IY - 14))
text(IX, IY + 20, "corner (0, 0), magnified 4 million times", size=12)
text(530, IY + 40, "Every point is within link of the first, so join_arcs's", size=12, justify="right")
text(530, IY + 56, "last retain drops the arc as having no length.", size=12, justify="right")

# main-square labels, route 1
text(548, Y0 - L + 16, "valley (g_s = 0), found from t = 0.045 to 1 and proved clear of zero", size=14, justify="right")
text(548, Y0 - L + 32, "exactly, the valley is the whole edge s = 0", size=12, justify="right")
leader((551, Y0 - L + 12), (X0 - 2, Y0 - L + 12))
text(X0 - 4, Y0 + 26, "the touch", size=14)
text(X0 - 4, Y0 + 42, "corner value −3.7e-16: inside CLEAR = 1e-14,", size=12)
text(X0 - 4, Y0 + 58, "zero by ssi's band, but read as negative", size=12)
text(bx + 16, Y0 - 4, "lines t from 0 to 0.045, swept:", size=14)
text(bx + 16, Y0 + 12, "g monotone along each; an arc where its ends", size=12)
text(bx + 16, Y0 + 28, "differ in sign, which is only for t < 4.1e-8", size=12)
x75 = 0.75
y75 = math.sqrt((96.0 ** 2 - 72.0 ** 2) / (1 + 72.0 ** 2 / 4096.0)) / 96.0
text(X0 + L + 18, Y0 - L + 84, "exact level sets of g", size=12)
leader((X0 + L + 16, Y0 - L + 82), p1(x75 + 0.006, y75 + 0.006))

text(40, 545, "Result: Ok, with no curve and no point.", size=14, bold=True)

# ---------------------------------------------------------------- route 2
X2, Y2 = 560.0, 905.0  # the corner (0, 0) of the turned patch; the touch is at (1, 1)


def p2(s, t):
    return (X2 + L * s, Y2 - L * t)


text(40, 590, "Route 2: the touch at corner (1, 1), rise 19 mm, the patch turned 180°. No arc is traced.",
     size=14, bold=True)
rect(X2, Y2 - L, L, L, fill=PALE_GREY)
for c in LEVELS:
    path(poly([p2(1 - x / 96.0, 1 - y / 96.0) for x, y in level_set(c)]), stroke=DARK, weight=1.0)
# the swept lines t in [0.036, 1]; t = 1 is the top edge
for t in (0.2, 0.4, 0.6, 0.8, 1.0):
    line(p2(0, t), p2(1, t), stroke=BLACK, weight=0.75)
# the exact valley: the whole edge s = 1
line(p2(1, 0), p2(1, 1), stroke=GREY, weight=1.5, dash=[7, 5])
VALLEY2 = 0.03624095101699762
line(p2(1, 0), p2(1, VALLEY2), stroke=BLACK, weight=3.0)
# + at both ends of each swept line (the touch's end: in its label)
for t in (0.2, 0.4, 0.6, 0.8, 1.0):
    y = p2(0, t)[1] + 5
    text(X2 - 4, y, "+", size=14, justify="right")
    if t < 1.0:
        text(X2 + L + 5, y, "+", size=14)
dot(*p2(1, 1), 4.5, BLUE)
text(X2, Y2 + 18, "s = 0", size=12, justify="center")
text(X2 + L, Y2 + 18, "s = 1", size=12, justify="center")

# labels, route 2
tx = X2 + L + 30
text(tx, Y2 - L - 2, "the touch, at the end of line t = 1: a double zero", size=14)
text(tx, Y2 - L + 14, "corner value +1.7e-17: inside CLEAR = 1e-14,", size=12)
text(tx, Y2 - L + 30, "zero by ssi's band, but read as positive", size=12)
leader((tx - 3, Y2 - L - 6), (X2 + L + 5, Y2 - L - 1))
ym = p2(1, 0.5)[1] + 4
text(tx, ym, "exact valley: g_s = 0 on the whole edge s = 1", size=14)
leader((tx - 3, ym - 4), (X2 + L + 2, ym - 4))
yv = Y2 - 4
text(tx, yv, "valley found only for t from 0 to 0.036,", size=14)
text(tx, yv + 16, "and proved clear of zero", size=12)
leader((tx - 3, yv - 4), (X2 + L + 3, Y2 - 0.5 * VALLEY2 * L))
text(X2 - 22, p2(0, 0.7)[1] - 6, "lines t from 0.036 to 1, swept:", size=14, justify="right")
text(X2 - 22, p2(0, 0.7)[1] + 10, "g > 0 at both ends of each (+), so", size=12, justify="right")
text(X2 - 22, p2(0, 0.7)[1] + 26, "no sign change and no arc", size=12, justify="right")
x70 = 0.7
X = 96.0 * (1 - x70)
t70 = 1 - math.sqrt((96.0 ** 2 - X * X) / (1 + X * X / 4096.0)) / 96.0
text(X2 - 22, Y2 - 26, "exact level sets of g", size=12, justify="right")
leader((X2 - 20, Y2 - 30), p2(x70 - 0.006, t70 - 0.006))

text(40, 950, "Result: Ok, with no curve and no point.", size=14, bold=True)
text(40, 985, "Neither route tests the corner as a zero. A cell's tests prove critical points inside it; one on the patch's "
     "edge or corner has no test of its own, so the sign of the rounding decides.", size=12)

# ---------------------------------------------------------------- out
cmds.insert(0, {"command": "file.new", "params": {
    "name": "solidcraft#23764: the corner cell", "width": W, "height": H, "units": "Points",
    "backgroundContents": "white", "created": STAMP}})


# file.new now sits at 0: shift every $N reference by one
def shift(o):
    if isinstance(o, dict):
        return {k: shift(v) for k, v in o.items()}
    if isinstance(o, list):
        return [shift(v) for v in o]
    if isinstance(o, str) and o.startswith("$") and o.endswith(".id"):
        return f"${int(o[1:-3]) + 1}.id"
    return o


cmds[1:] = [shift(c) for c in cmds[1:]]
cmds.append({"command": "text.fonts", "params": {}})
cmds.append({"command": "document.save", "params": {
    "path": "corner-cell.vectorcraft", "format": "vectorcraft", "compress": False,
    "preview": False, "pdfCompatible": False, "modified": STAMP}})
cmds.append({"command": "document.export", "params": {
    "path": "corner-cell.png", "format": "png", "scale": 1.5, "background": "white", "artboard": 0}})
print(json.dumps(cmds, indent=1, ensure_ascii=False))
