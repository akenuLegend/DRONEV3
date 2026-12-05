"""Single-layer PCB engine for the drone carrier board v4.

Coordinates are millimetres in TOP VIEW, origin at the top-left board corner,
x to the right, y downwards. All copper is on layer "B" (bottom, copper side).
Through-hole parts sit on the top, SMD parts on the bottom. Exporters flip y
where the target format uses y upwards.

Every copper item is a capsule: a segment a-b with radius r. A round pad is a
capsule with a == b, an obround pad a short segment, a track segment a long
one. Clearance is then segment-to-segment distance minus both radii.
"""
import math
from collections import defaultdict

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

P = 2.54
POWER_NETS = ("GND", "+5V", "+3V3")
THT_LAYERS = ("B",)     # single layer: through-hole pads have copper on the bottom only


# --------------------------------------------------------------------------
# data model
# --------------------------------------------------------------------------
class Pad:
    def __init__(self, ref, num, name, x, y, net, d=1.9, drill=1.0, w=None, h=None,
                 side="top"):
        self.ref, self.num, self.name = ref, str(num), name
        self.x, self.y, self.net = x, y, net
        self.d, self.drill = d, drill
        self.w, self.h = (w, h) if w else (d, d)   # obround size, x by y
        self.side = side

    @property
    def id(self):
        return f"{self.ref}.{self.num}"

    @property
    def layers(self):
        if self.drill:
            return THT_LAYERS
        return ("B",) if self.side == "bottom" else ("F",)

    def capsule(self):
        w, h = self.w, self.h
        if abs(w - h) < 1e-9:
            return (self.x, self.y), (self.x, self.y), w / 2
        if w > h:
            k = (w - h) / 2
            return (self.x - k, self.y), (self.x + k, self.y), h / 2
        k = (h - w) / 2
        return (self.x, self.y - k), (self.x, self.y + k), w / 2


class Via:
    def __init__(self, x, y, net, d=1.2, drill=0.6):
        self.x, self.y, self.net, self.d, self.drill = x, y, net, d, drill
        self.layers = ("F", "B")


class Hole:
    """Non-plated hole. `keep` is the radius from the centre that copper on
    either layer and the ground pour must stay out of."""

    def __init__(self, x, y, drill, kind, ref, keep):
        self.x, self.y, self.drill, self.kind, self.ref, self.keep = x, y, drill, kind, ref, keep


class Part:
    def __init__(self, ref, value, fp, x, y, desc="", side="top"):
        self.ref, self.value, self.fp = ref, value, fp
        self.x, self.y = x, y
        self.desc = desc
        self.side = side      # "bottom" for SMD parts on the bottom
        self.pads = []
        self.silk = []        # (x1, y1, x2, y2) on the part's side
        self.circles = []     # (x, y, r) silk circles on the part's side
        self.texts = []       # (x, y, text, size, rot) on the part's side
        self.body = None      # (x0, y0, x1, y1) outline of a plugged module, documentation only
        self.outline = None   # (x0, y0, x1, y1) used by the 5 mm spacing check
        self.body_label = None

    def add_pad(self, num, name, x, y, net, d=1.9, drill=1.0, w=None, h=None):
        p = Pad(self.ref, num, name, x, y, net, d, drill, w, h, side=self.side)
        self.pads.append(p)
        return p


class Track:
    def __init__(self, net, width, pts, layer="B"):
        self.net, self.w, self.layer = net, width, layer
        self.pts = [tuple(p) for p in pts]

    def segs(self):
        for a, b in zip(self.pts, self.pts[1:]):
            yield a, b


class Board:
    def __init__(self, w, h, name):
        self.w, self.h, self.name = w, h, name
        self.parts, self.tracks, self.vias, self.holes = [], [], [], []
        self.silk, self.texts, self.circles = [], [], []       # top silk
        self.bsilk, self.btexts = [], []                       # bottom silk
        self.keepouts = []      # (x0, y0, x1, y1, label): no copper, both layers
        self.pour_keepouts = [] # (x0, y0, x1, y1, label): no ground pour
        self.pour = []          # shapely polygons of the top ground pour
        self.pour_net, self.pour_layer = "GND", "F"
        # pads joined inside a part, not by board copper: (pad id, pad id, reason)
        self.internal = []

    def part(self, p):
        self.parts.append(p)
        return p

    def t(self, net, width, layer, *pts):
        self.tracks.append(Track(net, width, pts, layer))

    def pad(self, pid):
        ref, num = pid.split(".")
        for p in self.parts:
            if p.ref == ref:
                for q in p.pads:
                    if q.num == num:
                        return q
        raise KeyError(pid)

    def all_pads(self):
        for p in self.parts:
            yield from p.pads

    def nets(self):
        n = defaultdict(list)
        for q in self.all_pads():
            if q.net:
                n[q.net].append(q)
        return n


# --------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------
def d_pt_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / L2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def d_seg_seg(a, b, c, d):
    d1, d2 = _ccw(c, d, a), _ccw(c, d, b)
    d3, d4 = _ccw(a, b, c), _ccw(a, b, d)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and a != b and c != d:
        return 0.0
    return min(d_pt_seg(*a, *c, *d), d_pt_seg(*b, *c, *d),
               d_pt_seg(*c, *a, *b), d_pt_seg(*d, *a, *b))


def rect_gap(a, b):
    dx = max(0.0, b[0] - a[2], a[0] - b[2])
    dy = max(0.0, b[1] - a[3], a[1] - b[3])
    return math.hypot(dx, dy)


def capsule_geom(a, b, r):
    if a == b:
        return Point(a).buffer(r, quad_segs=16)
    return LineString([a, b]).buffer(r, quad_segs=16)


# --------------------------------------------------------------------------
# copper items
# --------------------------------------------------------------------------
class Item:
    __slots__ = ("kind", "net", "a", "b", "r", "label", "layer", "obj", "bb")

    def __init__(self, kind, net, a, b, r, label, layer, obj):
        self.kind, self.net, self.a, self.b, self.r = kind, net, a, b, r
        self.label, self.layer, self.obj = label, layer, obj
        self.bb = (min(a[0], b[0]) - r, min(a[1], b[1]) - r,
                   max(a[0], b[0]) + r, max(a[1], b[1]) + r)


def copper_items(b):
    items = []
    for q in b.all_pads():
        a, c, r = q.capsule()
        for L in q.layers:
            items.append(Item("pad", q.net or f"NC:{q.id}", a, c, r, q.id, L, q))
    for k, v in enumerate(b.vias):
        for L in v.layers:
            items.append(Item("via", v.net, (v.x, v.y), (v.x, v.y), v.d / 2,
                              f"via{k}:{v.net}", L, v))
    for i, t in enumerate(b.tracks):
        for a, c in t.segs():
            items.append(Item("seg", t.net, a, c, t.w / 2, f"trk{i}:{t.net}", t.layer, t))
    return items


def item_dist(i, j):
    return d_seg_seg(i.a, i.b, j.a, j.b) - i.r - j.r


def _near(i, j, m):
    return not (i.bb[2] + m < j.bb[0] or j.bb[2] + m < i.bb[0] or
                i.bb[3] + m < j.bb[1] or j.bb[3] + m < i.bb[1])


# --------------------------------------------------------------------------
# ground pour
# --------------------------------------------------------------------------
POUR_CLR = 0.5        # pour to other nets
POUR_EDGE = 0.8       # pour to board edge
SPOKE_W = 0.6         # thermal spoke width
POUR_MIN = 0.3        # narrowest pour neck kept


def make_pour(b, keep_islands_without_gnd=False):
    """Top-layer ground pour: board minus keepouts minus a POUR_CLR halo around
    every top copper item of another net. GND through-hole pads get a thermal
    relief with four spokes, GND vias connect solid. Islands that touch no GND
    pad or via are dropped."""
    L, net = b.pour_layer, b.pour_net
    area = box(POUR_EDGE, POUR_EDGE, b.w - POUR_EDGE, b.h - POUR_EDGE)
    cuts = [box(x0, y0, x1, y1) for (x0, y0, x1, y1, _) in b.keepouts + b.pour_keepouts]
    cuts += [Point(h.x, h.y).buffer(h.keep, quad_segs=16) for h in b.holes]
    other, gnd_pads, gnd_join = [], [], []
    for it in copper_items(b):
        if it.layer != L:
            continue
        g = capsule_geom(it.a, it.b, it.r)
        if it.net != net:
            other.append(capsule_geom(it.a, it.b, it.r + POUR_CLR))
        elif it.kind == "pad" and it.obj.drill:
            gnd_pads.append((it, g))
        else:
            gnd_join.append(g)
    poly = area.difference(unary_union(cuts + other))
    # thermal relief around GND through-hole pads
    rings, spokes = [], []
    for it, g in gnd_pads:
        q = it.obj
        rr = it.r + POUR_CLR
        rings.append(capsule_geom(it.a, it.b, rr))
        ext = it.r + POUR_CLR + 0.8
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            spokes.append(LineString([(q.x, q.y), (q.x + dx * (ext + abs(it.a[0] - q.x)),
                                                   q.y + dy * (ext + abs(it.a[1] - q.y)))])
                          .buffer(SPOKE_W / 2, cap_style="flat"))
    poly = poly.difference(unary_union(rings)) if rings else poly
    poly = poly.buffer(-POUR_MIN / 2).buffer(POUR_MIN / 2)     # drop slivers
    if spokes:
        # spokes never reach into another net's halo or a keepout
        sp = unary_union(spokes).difference(unary_union(cuts + other))
        poly = unary_union([poly, sp])
    poly = poly.intersection(area)
    polys = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    anchors = [g for _, g in gnd_pads] + gnd_join
    keep = []
    for p in polys:
        if p.is_empty or p.area < 0.5:
            continue
        if keep_islands_without_gnd or any(p.intersects(a) for a in anchors):
            keep.append(p)
    b.pour = keep
    return keep


# --------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------
def spacing_check(b, min_gap=5.0, verbose=True):
    """Body or outline of every top-side part keeps min_gap from every other one."""
    errs, rows = [], []
    parts = [p for p in b.parts if p.side == "top" and (p.outline or p.body)]
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            pa, pb = parts[i], parts[j]
            g = rect_gap(pa.outline or pa.body, pb.outline or pb.body)
            rows.append((g, pa.ref, pb.ref))
            if g < min_gap - 1e-6:
                errs.append(f"SPACE {g:.2f} mm {pa.ref} <-> {pb.ref}")
    if verbose:
        for e in errs:
            print("  " + e)
        rows.sort()
        print("spacing: smallest gaps " + ", ".join(f"{r[1]}-{r[2]} {r[0]:.2f}" for r in rows[:5]))
    return errs


def drc(b, clr=0.35, edge=0.5, verbose=True, check_pour=True):
    errs = []
    items = copper_items(b)
    by_layer = defaultdict(list)
    for it in items:
        by_layer[it.layer].append(it)
    # clearance between different nets, per layer
    for L, its in by_layer.items():
        for x in range(len(its)):
            i = its[x]
            for y in range(x + 1, len(its)):
                j = its[y]
                if i.net == j.net or not _near(i, j, clr):
                    continue
                g = item_dist(i, j)
                if g < clr - 1e-6:
                    errs.append(f"CLR {L} {g:.3f} {i.label} <-> {j.label}")
    # drill to drill (pads, vias, holes): 0.5 mm wall
    drills = [(q.x, q.y, q.drill / 2, q.id) for q in b.all_pads() if q.drill]
    drills += [(v.x, v.y, v.drill / 2, f"via({v.x:.1f},{v.y:.1f})") for v in b.vias]
    drills += [(h.x, h.y, h.drill / 2, h.ref) for h in b.holes]
    for x in range(len(drills)):
        for y in range(x + 1, len(drills)):
            a, c = drills[x], drills[y]
            g = math.hypot(a[0] - c[0], a[1] - c[1]) - a[2] - c[2]
            if g < 0.5:
                errs.append(f"DRILL {g:.2f} {a[3]} <-> {c[3]}")
    # mounting and standoff holes
    for h in b.holes:
        for i in items:
            g = d_pt_seg(h.x, h.y, *i.a, *i.b) - i.r
            if g < h.keep - 1e-6:
                errs.append(f"HOLE {h.ref} {g:.2f} < {h.keep} {i.label}")
    # board edge
    for i in items:
        xs, ys = (i.a[0], i.b[0]), (i.a[1], i.b[1])
        m = min(min(xs), min(ys), b.w - max(xs), b.h - max(ys)) - i.r
        if m < edge - 1e-6:
            errs.append(f"EDGE {m:.3f} {i.label}")
    # copper keepouts
    for (x0, y0, x1, y1, lab) in b.keepouts:
        r = box(x0, y0, x1, y1)
        for i in items:
            if capsule_geom(i.a, i.b, i.r).intersects(r):
                errs.append(f"KEEPOUT {lab} {i.label}")
    # pour against non-GND top copper (should hold by construction)
    if check_pour and b.pour:
        pu = unary_union(b.pour)
        for i in by_layer[b.pour_layer]:
            if i.net != b.pour_net and capsule_geom(i.a, i.b, i.r + clr - 1e-3).intersects(pu):
                errs.append(f"POUR-CLR {i.label}")
    # connectivity: union-find over items (both layers) and pour islands
    n = len(items)
    parent = list(range(n + len(b.pour)))

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def union(x, y):
        parent[find(x)] = find(y)

    first = {}
    for k, it in enumerate(items):        # same pad or via on both layers
        key = id(it.obj) if it.kind != "seg" else None
        if key is not None:
            if key in first:
                union(k, first[key])
            else:
                first[key] = k
    for L, its in by_layer.items():
        idx = {id(it): k for k, it in enumerate(items)}
        by_net = defaultdict(list)
        for it in its:
            by_net[it.net].append(it)
        for net, lst in by_net.items():
            for x in range(len(lst)):
                for y in range(x + 1, len(lst)):
                    if _near(lst[x], lst[y], 0.02) and item_dist(lst[x], lst[y]) <= 0.01:
                        union(idx[id(lst[x])], idx[id(lst[y])])
    for pk, poly in enumerate(b.pour):
        for k, it in enumerate(items):
            if it.layer == b.pour_layer and it.net == b.pour_net and \
                    capsule_geom(it.a, it.b, max(it.r - 0.05, 0.05)).intersects(poly):
                union(n + pk, k)
    pad_idx = {}
    for k, it in enumerate(items):
        if it.kind == "pad":
            pad_idx.setdefault(it.obj.id, k)
    for a_id, c_id, _why in b.internal:
        union(pad_idx[a_id], pad_idx[c_id])
    for net, pads in b.nets().items():
        groups = defaultdict(list)
        for q in pads:
            groups[find(pad_idx[q.id])].append(q.id)
        if len(groups) > 1:
            errs.append(f"OPEN {net}: " + " | ".join(",".join(g) for g in groups.values()))
    # dangling track ends: every track end touches a pad, via or another track
    for t_i, t in enumerate(b.tracks):
        for end in (t.pts[0], t.pts[-1]):
            ok = False
            for it in by_layer[t.layer]:
                if it.net != t.net or it.obj is t:
                    continue
                if d_pt_seg(*end, *it.a, *it.b) <= it.r + 0.01:
                    ok = True
                    break
            if not ok:
                errs.append(f"DANGLE trk{t_i}:{t.net} at ({end[0]:.2f},{end[1]:.2f})")
    if verbose:
        for e in errs:
            print("  " + e)
        print(f"DRC: {len(errs)} problem(s)")
    return errs


def min_clearances(b):
    """Smallest copper gap per layer and smallest copper distance to each hole."""
    items = copper_items(b)
    out = {}
    for L in ("F", "B"):
        its = [i for i in items if i.layer == L]
        best = (9e9, "", "")
        for x in range(len(its)):
            for y in range(x + 1, len(its)):
                i, j = its[x], its[y]
                if i.net == j.net or not _near(i, j, 1.0):
                    continue
                g = item_dist(i, j)
                if g < best[0]:
                    best = (g, i.label, j.label)
        out[L] = best
    holes = {}
    for h in b.holes:
        g = min(d_pt_seg(h.x, h.y, *i.a, *i.b) - i.r for i in items)
        holes[h.ref] = g - h.drill / 2      # gap from hole edge to copper
    return out, holes


# --------------------------------------------------------------------------
# angle rules and chamfering
# --------------------------------------------------------------------------
def _turn_deg(a, v, c):
    ux, uy = v[0] - a[0], v[1] - a[1]
    wx, wy = c[0] - v[0], c[1] - v[1]
    nu, nw = math.hypot(ux, uy), math.hypot(wx, wy)
    if nu < 1e-9 or nw < 1e-9:
        return 0.0
    cos = max(-1.0, min(1.0, (ux * wx + uy * wy) / (nu * nw)))
    return math.degrees(math.acos(cos))


def _chamfer_pts(pts, L, joins, end_r=(0.0, 0.0)):
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, v, c = pts[k - 1], pts[k], pts[k + 1]
        if _turn_deg(a, v, c) <= 45.5:
            out.append(v)
            continue
        la, lc = math.hypot(v[0] - a[0], v[1] - a[1]), math.hypot(c[0] - v[0], c[1] - v[1])
        lim = min(L, 0.45 * la, 0.45 * lc)
        if k == 1 and end_r[0]:
            lim = min(lim, la - end_r[0] - 0.25)
        if k == len(pts) - 2 and end_r[1]:
            lim = min(lim, lc - end_r[1] - 0.25)
        for j in joins:
            dj = math.hypot(j[0] - v[0], j[1] - v[1])
            if dj < lim + 0.3 and (d_pt_seg(*j, *a, *v) < 0.01 or d_pt_seg(*j, *v, *c) < 0.01):
                lim = dj - 0.3
        if lim < 0.3:
            out.append(v)
            continue
        out.append((v[0] - (v[0] - a[0]) / la * lim, v[1] - (v[1] - a[1]) / la * lim))
        out.append((v[0] + (c[0] - v[0]) / lc * lim, v[1] + (c[1] - v[1]) / lc * lim))
    out.append(pts[-1])
    return [(round(x, 3), round(y, 3)) for x, y in out]


def _node_points(b, net, layer):
    pts = [(q.x, q.y, q.capsule()) for q in b.all_pads() if q.net == net and layer in q.layers]
    pts += [(v.x, v.y, ((v.x, v.y), (v.x, v.y), v.d / 2)) for v in b.vias if v.net == net]
    return pts


def chamfer_tracks(b, L=1.5, steps=(1.5, 1.0, 0.7, 0.5, 0.0)):
    """Replace 90-degree corners with two 135-degree bends. Each track starts with
    the longest chamfer leg and steps down only while DRC reports a problem on it."""
    orig = [list(t.pts) for t in b.tracks]
    joins, ends = [], []
    for i, t in enumerate(b.tracks):
        others = [p for j, u in enumerate(b.tracks) if j != i and u.net == t.net
                  and u.layer == t.layer for p in (u.pts[0], u.pts[-1])]
        nodes = _node_points(b, t.net, t.layer)
        others += [(x, y) for x, y, _ in nodes]
        joins.append(others)

        def end_r(p):
            rs = [cap[2] for x, y, cap in nodes if d_pt_seg(*p, *cap[0], *cap[1]) <= cap[2]]
            return max(rs or [0.0])
        ends.append((end_r(t.pts[0]), end_r(t.pts[-1])))
    level = [0] * len(b.tracks)
    for _ in range(len(steps)):
        for i, t in enumerate(b.tracks):
            Li = steps[level[i]]
            t.pts = _chamfer_pts(orig[i], Li, joins[i], ends[i]) if Li > 0 else list(orig[i])
        bad = set()
        for e in drc(b, verbose=False, check_pour=False):
            if not (e.startswith("CLR") or e.startswith("HOLE") or e.startswith("KEEPOUT")):
                continue
            for tok in e.split():
                if tok.startswith("trk"):
                    bad.add(int(tok[3:].split(":")[0]))
        bad = {i for i in bad if level[i] < len(steps) - 1}
        if not bad:
            break
        for i in bad:
            level[i] += 1
    left = sum(1 for t in b.tracks for k in range(1, len(t.pts) - 1)
               if _turn_deg(t.pts[k - 1], t.pts[k], t.pts[k + 1]) > 45.5)
    print(f"chamfer: legs {sorted(set(steps[l] for l in level))} mm, "
          f"{left} corner(s) over 45 degrees left")
    return left


def angle_check(b, verbose=True):
    """At every point where tracks of one net meet on one layer outside a pad or via:
    - a plain bend (2 directions) turns at most 45 degrees,
    - a junction (3 or more directions) has no angle under 90 degrees."""
    errs = []
    for layer in ("F", "B"):
        segs = [(t.net, a, c) for t in b.tracks if t.layer == layer for a, c in t.segs()]
        pts = set()
        for net, a, c in segs:
            pts.add((net, round(a[0], 2), round(a[1], 2)))
            pts.add((net, round(c[0], 2), round(c[1], 2)))
        for (net, x, y) in pts:
            inside = False
            for nx, ny, cap in _node_points(b, net, layer):
                if d_pt_seg(x, y, *cap[0], *cap[1]) < cap[2]:
                    inside = True
                    break
            if inside:
                continue
            dirs = []
            for n2, a, c in segs:
                if n2 != net or d_pt_seg(x, y, *a, *c) > 0.01:
                    continue
                for e in (a, c):
                    if math.hypot(e[0] - x, e[1] - y) > 0.01:
                        dirs.append(math.degrees(math.atan2(e[1] - y, e[0] - x)) % 360)
            dirs = sorted(set(round(d, 1) for d in dirs))
            if len(dirs) < 2:
                continue
            gaps = [(dirs[(k + 1) % len(dirs)] - dirs[k]) % 360 for k in range(len(dirs))]
            need = 134.5 if len(dirs) == 2 else 89.5
            if min(gaps) < need:
                kind = "BEND" if len(dirs) == 2 else "ACUTE"
                errs.append(f"{kind} {min(gaps):.0f} deg {net} {layer} at ({x:.2f},{y:.2f})")
    if verbose:
        for e in errs:
            print("  " + e)
        print(f"angles: {len(errs)} problem(s)")
    return errs


def width_check(b, sig, pwr, verbose=True):
    errs = []
    for t in b.tracks:
        want = pwr if t.net in POWER_NETS else sig
        if abs(t.w - want) > 1e-6:
            errs.append(f"WIDTH {t.net} {t.w} mm, expected {want} mm")
    if verbose:
        for e in sorted(set(errs)):
            print("  " + e)
        print(f"widths: signal {sig} mm, power {pwr} mm, {len(errs)} problem(s)")
    return errs


# --------------------------------------------------------------------------
# render (matplotlib)
# --------------------------------------------------------------------------
NET_COLORS = {}


def net_color(net):
    import colorsys
    fixed = {"GND": "#3c8dbc", "+5V": "#d9534f", "+3V3": "#f0ad4e"}
    if net in fixed:
        return fixed[net]
    if net not in NET_COLORS:
        h = (len(NET_COLORS) * 0.137 + 0.3) % 1.0
        r, g, bb = colorsys.hsv_to_rgb(h, 0.65, 0.9)
        NET_COLORS[net] = (r, g, bb)
    return NET_COLORS[net]


def _poly_patches(ax, polys, X, color, alpha, z):
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path
    for p in polys:
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            cs = list(ring.coords)
            verts += [(X(x), y) for x, y in cs]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(cs) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="none", alpha=alpha, zorder=z))


def render(b, path, mode="assembly", dpi=600, show_netnames=False, notes=None, legend=None):
    """mode: assembly (top view, both layers faint) | debug (nets coloured, top
    tracks solid, bottom tracks dashed) | top (top copper) | bottom (bottom
    copper seen from below, mirrored).

    notes: list of (ref, text, lx, ly) in board mm, for documentation images only.
    A red box is drawn around the pads of part ref and a leader goes to the text
    at (lx, ly). legend: lines of text in a strip under the board."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle

    margin = 3.0
    extra = 4.0 * len(legend) + 2.0 if legend else 0.0
    s = 3 / 25.4
    fig = plt.figure(figsize=((b.w + 2 * margin) * s, (b.h + 2 * margin + extra) * s))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-margin, b.w + margin)
    ax.set_ylim(b.h + margin + extra, -margin)
    ax.set_aspect("equal")
    ax.axis("off")
    mirror = mode == "bottom"

    def X(x):
        return b.w - x if mirror else x

    lw_mm = 72 / 25.4 * 3
    fig.patch.set_facecolor("#ffffff")
    ax.add_patch(Rectangle((0, 0), b.w, b.h, color="#1f5f3a" if mode != "debug" else "#1d2b22",
                           zorder=0))
    show_F = mode in ("assembly", "debug", "top")
    show_B = mode in ("assembly", "debug", "bottom")
    if show_F and b.pour:
        col = "#2f8f55" if mode != "debug" else "#2a4a7a"
        _poly_patches(ax, b.pour, X, col, 0.55 if mode == "assembly" else 0.8, 1)
    for t in b.tracks:
        if (t.layer == "F" and not show_F) or (t.layer == "B" and not show_B):
            continue
        if mode == "debug":
            c, a, ls = net_color(t.net), 0.95, "-" if t.layer == "F" else (0, (2, 1))
        elif mode == "assembly":
            c, a, ls = ("#e8b04a", 0.85, "-") if t.layer == "F" else ("#c98a3a", 0.45, "-")
        else:
            c, a, ls = "#d8a24a", 0.95, "-"
        ax.plot([X(p[0]) for p in t.pts], [p[1] for p in t.pts], color=c, lw=t.w * lw_mm,
                solid_capstyle="round", solid_joinstyle="round", dash_capstyle="round",
                ls=ls, alpha=a, zorder=3 if t.layer == "F" else 2)
    for q in b.all_pads():
        if (not show_B and q.layers == ("B",)) or (not show_F and q.layers == ("F",)):
            continue
        c = net_color(q.net) if (mode == "debug" and q.net) else "#d8a24a"
        if mode == "debug" and not q.net:
            c = "#888888"
        a, e, r = q.capsule()
        if a == e:
            ax.add_patch(Circle((X(q.x), q.y), r, color=c, zorder=4))
        else:
            ax.plot([X(a[0]), X(e[0])], [a[1], e[1]], color=c, lw=2 * r * lw_mm,
                    solid_capstyle="round", zorder=4)
        if q.drill:
            ax.add_patch(Circle((X(q.x), q.y), q.drill / 2, color="#111111", zorder=5))
        if show_netnames and q.net:
            ax.text(X(q.x), q.y + 0.1, q.net.replace("+", ""), fontsize=2.0, ha="center",
                    va="center", color="white", zorder=9)
    for v in b.vias:
        c = net_color(v.net) if mode == "debug" else "#d8a24a"
        ax.add_patch(Circle((X(v.x), v.y), v.d / 2, color=c, zorder=4))
        ax.add_patch(Circle((X(v.x), v.y), v.drill / 2, color="#111111", zorder=5))
    for h in b.holes:
        ax.add_patch(Circle((X(h.x), h.y), h.drill / 2, color="#f4f4f4", zorder=5))
        ax.add_patch(Circle((X(h.x), h.y), h.keep, fill=False, ec="#ffcc66", lw=0.4,
                            ls=":", zorder=5))
    top_side = mode != "bottom"
    silk_c = "white"
    for p in b.parts:
        if (p.side == "top") != top_side and mode != "debug":
            continue
        for (x1, y1, x2, y2) in p.silk:
            ax.plot([X(x1), X(x2)], [y1, y2], color=silk_c, lw=0.15 * lw_mm, zorder=6)
        for (cx, cy, r) in p.circles:
            ax.add_patch(Circle((X(cx), cy), r, fill=False, ec=silk_c, lw=0.15 * lw_mm, zorder=6))
        for (x, y, txt, size, rot) in p.texts:
            ax.text(X(x), y, txt, fontsize=size * 7.2, ha="center", va="center",
                    rotation=rot, color=silk_c, zorder=7, family="DejaVu Sans")
        if p.body and p.side == "top" and mode in ("assembly", "debug"):
            x0, y0, x1, y1 = p.body
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#9fd3ff",
                                   lw=0.2 * lw_mm, ls="--", zorder=8))
    silk = b.silk if top_side else b.bsilk
    texts = b.texts if top_side else b.btexts
    for (x1, y1, x2, y2) in silk:
        ax.plot([X(x1), X(x2)], [y1, y2], color=silk_c, lw=0.15 * lw_mm, zorder=6)
    if top_side:
        for (cx, cy, r) in b.circles:
            ax.add_patch(Circle((cx, cy), r, fill=False, ec=silk_c, lw=0.15 * lw_mm, zorder=6))
    for (x, y, txt, size, rot) in texts:
        ax.text(X(x), y, txt, fontsize=size * 7.2, ha="center", va="center", rotation=rot,
                color=silk_c, zorder=7)
    for (x0, y0, x1, y1, lab) in b.keepouts:
        ax.add_patch(Rectangle((X(x0) if not mirror else X(x1), y0), x1 - x0, y1 - y0,
                               fill=False, ec="#ff9999", lw=0.15 * lw_mm, ls=":", zorder=8))
    red = "#ff2a2a"
    for ref, txt, lx, ly in notes or []:
        part = next(p for p in b.parts if p.ref == ref)
        xs = [X(q.x) + sgn * q.w / 2 for q in part.pads for sgn in (-1, 1)]
        ys = [q.y + sgn * q.h / 2 for q in part.pads for sgn in (-1, 1)]
        x0, x1, y0, y1 = min(xs) - 0.6, max(xs) + 0.6, min(ys) - 0.6, max(ys) + 0.6
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=red,
                               lw=0.25 * lw_mm, zorder=10))
        tx = X(lx)
        cx, cy = min(max(tx, x0), x1), min(max(ly, y0), y1)
        ax.plot([tx, cx], [ly, cy], color=red, lw=0.15 * lw_mm, zorder=10)
        ax.text(tx, ly, txt, fontsize=1.25 * 7.2, ha="center", va="center", color="white",
                zorder=11, bbox=dict(boxstyle="round,pad=0.25", fc=red, ec="none"))
    for k, line in enumerate(legend or []):
        ax.text(0, b.h + margin + 2.0 + 4.0 * k, line, fontsize=1.6 * 7.2, ha="left",
                va="center", color="black", zorder=11)
    fig.savefig(path, dpi=dpi // 3, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_toner(b, path, copies=2, title=""):
    """A4 PDF at scale 1:1 for toner transfer: copper black, seen from the
    component side (x-ray). Ironed face down on the copper, the print lands
    mirrored, which is the copper as seen from below. Drill centres are white
    dots of 0.6 mm so the bit finds the centre. Print at 100 %, no "fit to page"."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle

    PW, PH = 210.0, 297.0
    fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, PW)
    ax.set_ylim(PH, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    pt = 72 / 25.4          # points per mm
    ox = (PW - b.w) / 2
    half = PH / copies      # each copy owns one strip of the page, cut apart on the dashed line
    for k in range(copies):
        top = k * half
        oy = top + (half - b.h) / 2 + 6.0
        def P(x, y):
            return ox + x, oy + y
        ax.text(PW / 2, oy - 16.0, f"{title} - ban {k + 1}/{copies}", fontsize=8,
                ha="center", va="center")
        ax.text(PW / 2, oy - 11.0, "In 100 % (Actual size), khong chon Fit to page. Do o vuong "
                "10 x 10 mm va canh board 80 mm truoc khi ui.", fontsize=6, ha="center",
                va="center")
        ax.add_patch(Rectangle(P(0, 0), b.w, b.h, fill=False, lw=0.15 * pt, ec="black"))
        for t in b.tracks:
            xs, ys = zip(*[P(*q) for q in t.pts])
            ax.plot(xs, ys, color="black", lw=t.w * pt, solid_capstyle="round",
                    solid_joinstyle="round")
        for q in b.all_pads():
            a, e, r = q.capsule()
            if a == e:
                ax.add_patch(Circle(P(q.x, q.y), r, color="black", lw=0))
            else:
                (x1, y1), (x2, y2) = P(*a), P(*e)
                ax.plot([x1, x2], [y1, y2], color="black", lw=2 * r * pt, solid_capstyle="round")
            if q.drill:
                ax.add_patch(Circle(P(q.x, q.y), 0.3, color="white", lw=0, zorder=5))
        for h in b.holes:
            ax.add_patch(Circle(P(h.x, h.y), h.drill / 2, fill=False, lw=0.15 * pt, ec="black"))
            ax.add_patch(Circle(P(h.x, h.y), 0.3, color="black", lw=0))
        # 10 mm check square next to the board
        sx, sy = P(b.w + 4.0, 0)
        if sx + 10 < PW:
            ax.add_patch(Rectangle((sx, sy), 10, 10, fill=False, lw=0.2 * pt, ec="black"))
            ax.text(sx + 5, sy + 12.5, "10 mm", fontsize=6, ha="center", va="center")
        ax.text(ox, oy - 3.0, f"{b.name}: lop dong, nhin tu mat linh kien, ti le 1:1",
                fontsize=6, ha="left", va="center")
        if k:
            ax.plot([6, PW - 6], [top, top], color="black", lw=0.2 * pt, ls=(0, (6, 4)))
            ax.text(PW - 6, top - 2.0, "cat theo duong nay", fontsize=6, ha="right",
                    va="center")
    fig.savefig(path, facecolor="white")
    plt.close(fig)
