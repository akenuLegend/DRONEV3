"""Small single-layer THT PCB engine: parts, tracks, DRC, render, exporters.

Coordinates are millimetres in TOP VIEW, origin at the top-left board corner,
x to the right, y downwards. Copper is on the bottom layer only. Exporters flip
y where the target format uses y upwards.
"""
import math
from collections import defaultdict


# --------------------------------------------------------------------------
# data model
# --------------------------------------------------------------------------
class Pad:
    def __init__(self, ref, num, name, x, y, net, d=1.9, drill=1.0):
        self.ref, self.num, self.name = ref, str(num), name
        self.x, self.y, self.net = x, y, net
        self.d, self.drill = d, drill

    @property
    def id(self):
        return f"{self.ref}.{self.num}"


class Hole:
    """Non-plated hole without copper (unused ESP32 pin or mounting hole)."""

    def __init__(self, x, y, drill, kind="pin", ref=None):
        self.x, self.y, self.drill, self.kind, self.ref = x, y, drill, kind, ref


class Part:
    def __init__(self, ref, value, fp, x, y, rot=0, desc=""):
        self.ref, self.value, self.fp = ref, value, fp
        self.x, self.y, self.rot = x, y, rot
        self.desc = desc
        self.pads = []
        self.holes = []
        self.silk = []        # (x1, y1, x2, y2) lines, absolute
        self.texts = []       # (x, y, text, size, rot)
        self.body = None      # (x0, y0, x1, y1) outline of a plugged module
        self.outline = None   # (x0, y0, x1, y1) used by the 5 mm part spacing check
        self.side = "top"     # "bottom" for SMD parts on the copper side
        self.body_label = None
        self.sym_pins = []    # (num, name) for schematic symbol, in order

    def add_pad(self, num, name, x, y, net, d=1.9, drill=1.0):
        p = Pad(self.ref, num, name, x, y, net, d, drill)
        self.pads.append(p)
        self.sym_pins.append((str(num), name))
        return p


class Track:
    def __init__(self, net, width, pts):
        self.net, self.w, self.pts = net, width, [tuple(p) for p in pts]

    def segs(self):
        for a, b in zip(self.pts, self.pts[1:]):
            yield a, b


class Wire:
    """Top-side wire link (jumper) between two pads of the same net."""

    def __init__(self, ref, net, p1, p2):
        self.ref, self.net, self.p1, self.p2 = ref, net, p1, p2


class Board:
    def __init__(self, w, h, name):
        self.w, self.h, self.name = w, h, name
        self.parts = []
        self.tracks = []
        self.holes = []      # mounting holes
        self.wires = []
        self.silk = []
        self.texts = []
        self.keepouts = []   # (x0, y0, x1, y1, label) copper keepout

    def part(self, p):
        self.parts.append(p)
        return p

    def t(self, net, width, *pts):
        self.tracks.append(Track(net, width, pts))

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
            for q in p.pads:
                yield q

    def all_holes(self):
        for p in self.parts:
            for h in p.holes:
                yield h
        for h in self.holes:
            yield h

    def nets(self):
        n = defaultdict(list)
        for q in self.all_pads():
            if q.net:
                n[q.net].append(q)
        return n


def translate(b, dx, dy):
    """Move every object on the board by (dx, dy) mm. The board size is unchanged."""
    def rect(r):
        return None if r is None else (r[0] + dx, r[1] + dy, r[2] + dx, r[3] + dy)

    for p in b.parts:
        p.x, p.y = p.x + dx, p.y + dy
        for q in list(p.pads) + list(p.holes):
            q.x, q.y = q.x + dx, q.y + dy
        p.silk = [(x1 + dx, y1 + dy, x2 + dx, y2 + dy) for x1, y1, x2, y2 in p.silk]
        p.texts = [(x + dx, y + dy) + tuple(r) for x, y, *r in p.texts]
        p.body, p.outline = rect(p.body), rect(p.outline)
        if p.body_label:
            x, y, *r = p.body_label
            p.body_label = (x + dx, y + dy) + tuple(r)
    for t in b.tracks:
        t.pts = [(x + dx, y + dy) for x, y in t.pts]
    for h in b.holes:
        h.x, h.y = h.x + dx, h.y + dy
    b.silk = [(x1 + dx, y1 + dy, x2 + dx, y2 + dy) for x1, y1, x2, y2 in b.silk]
    b.texts = [(x + dx, y + dy) + tuple(r) for x, y, *r in b.texts]
    b.keepouts = [rect(k[:4]) + tuple(k[4:]) for k in b.keepouts]


# --------------------------------------------------------------------------
# footprints
# --------------------------------------------------------------------------
P = 2.54


def header(ref, value, x0, y0, pins, dx=P, dy=0.0, label=None, label_pos=None,
           d=1.9, desc="", label_size=1.0, label_rot=0, box=True):
    """Straight 2.54 mm header. pins = [(name, net), ...] starting at (x0, y0)."""
    p = Part(ref, value, f"HDR1x{len(pins)}", x0, y0, desc=desc)
    for i, (name, net) in enumerate(pins):
        p.add_pad(i + 1, name, x0 + i * dx, y0 + i * dy, net, d=d)
    if box:
        xs = [q.x for q in p.pads]
        ys = [q.y for q in p.pads]
        x_a, x_b = min(xs) - 1.27, max(xs) + 1.27
        y_a, y_b = min(ys) - 1.27, max(ys) + 1.27
        p.silk += [(x_a, y_a, x_b, y_a), (x_b, y_a, x_b, y_b),
                   (x_b, y_b, x_a, y_b), (x_a, y_b, x_a, y_a)]
        p.outline = (x_a, y_a, x_b, y_b)
    if label:
        lx, ly = label_pos if label_pos else (x0, y0 - 2.2)
        p.texts.append((lx, ly, label, label_size, label_rot))
    return p


def pin_names_text(part, offset=(0, 0), size=0.7, rot=0, names=None):
    names = names or [q.name for q in part.pads]
    for q, n in zip(part.pads, names):
        part.texts.append((q.x + offset[0], q.y + offset[1], n, size, rot))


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


def segs_intersect(a, b, c, d):
    d1, d2 = _ccw(c, d, a), _ccw(c, d, b)
    d3, d4 = _ccw(a, b, c), _ccw(a, b, d)
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0))


def d_seg_seg(a, b, c, d):
    if segs_intersect(a, b, c, d):
        return 0.0
    return min(d_pt_seg(*a, *c, *d), d_pt_seg(*b, *c, *d),
               d_pt_seg(*c, *a, *b), d_pt_seg(*d, *a, *b))


# --------------------------------------------------------------------------
# DRC
# --------------------------------------------------------------------------
def rect_gap(a, b):
    """Edge-to-edge distance between two axis-aligned rectangles (0 if they overlap)."""
    dx = max(0.0, b[0] - a[2], a[0] - b[2])
    dy = max(0.0, b[1] - a[3], a[1] - b[3])
    return math.hypot(dx, dy)


def spacing_check(b, min_gap=5.0, verbose=True):
    """Outline of every top-side part (module body or header box) must keep
    min_gap from every other one. SMD parts on the copper side are exempt."""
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
        print("spacing: smallest gaps " + ", ".join(f"{r[1]}-{r[2]} {r[0]:.2f}" for r in rows[:4]))
    return errs


def copper_items(b):
    """Return list of (kind, net, geom, radius, label)."""
    items = []
    for q in b.all_pads():
        items.append(("pad", q.net or f"NC:{q.id}", (q.x, q.y), q.d / 2, q.id))
    for i, t in enumerate(b.tracks):
        for a, c in t.segs():
            items.append(("seg", t.net, (a, c), t.w / 2, f"trk{i}:{t.net}"))
    return items


def _turn_deg(a, v, c):
    """Direction change at vertex v, in degrees (0 = straight on)."""
    ux, uy = v[0] - a[0], v[1] - a[1]
    wx, wy = c[0] - v[0], c[1] - v[1]
    nu, nw = math.hypot(ux, uy), math.hypot(wx, wy)
    if nu < 1e-9 or nw < 1e-9:
        return 0.0
    cos = max(-1.0, min(1.0, (ux * wx + uy * wy) / (nu * nw)))
    return math.degrees(math.acos(cos))


def _chamfer_pts(pts, L, joins, end_r=(0.0, 0.0)):
    """Cut every corner that turns more than 45 degrees with a 45-degree chamfer
    of leg length L. `joins` are points where another copper item of the same net
    connects; a corner on such a point stays, and a chamfer never cuts one off.
    `end_r` are the pad radii at the first and last point: a chamfer starts at
    least 0.25 mm outside that pad, so the track leaves every pad straight."""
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


def chamfer_tracks(b, L=1.5, steps=(1.5, 1.0, 0.7, 0.5, 0.0)):
    """Replace 90-degree corners with two 135-degree bends. Each track starts with
    the longest chamfer leg and steps down only while DRC reports a problem on it."""
    orig = [list(t.pts) for t in b.tracks]
    joins = []
    for i, t in enumerate(b.tracks):
        others = [p for j, u in enumerate(b.tracks) if j != i and u.net == t.net
                  for p in (u.pts[0], u.pts[-1])]
        others += [(q.x, q.y) for q in b.all_pads() if q.net == t.net]
        joins.append(others)
    def pad_r(p, net):
        return max([q.d / 2 for q in b.all_pads() if q.net == net
                    and math.hypot(q.x - p[0], q.y - p[1]) < 0.01] or [0.0])

    ends = [(pad_r(t.pts[0], t.net), pad_r(t.pts[-1], t.net)) for t in b.tracks]
    level = [0] * len(b.tracks)
    for _ in range(len(steps) * len(b.tracks)):
        for i, t in enumerate(b.tracks):
            Li = steps[level[i]]
            t.pts = _chamfer_pts(orig[i], Li, joins[i], ends[i]) if Li > 0 else list(orig[i])
        bad = set()
        for e in drc(b, verbose=False):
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
          f"{left} corner(s) over 45 degrees left (junctions)")
    return left


def angle_check(b, verbose=True):
    """Copper angle rules, checked at every point where tracks meet outside a pad:
    - a plain bend (2 directions) turns at most 45 degrees (no right-angle bend),
    - a junction (3 or more directions) has no angle under 90 degrees (no acid trap)."""
    errs = []
    pads = list(b.all_pads())
    segs = [(t.net, a, c) for t in b.tracks for a, c in t.segs()]
    pts = defaultdict(set)
    for net, a, c in segs:
        pts[(net, round(a[0], 2), round(a[1], 2))]
        pts[(net, round(c[0], 2), round(c[1], 2))]
    for (net, x, y) in pts:
        if any(q.net == net and math.hypot(q.x - x, q.y - y) < q.d / 2 for q in pads):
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
            errs.append(f"{kind} {min(gaps):.0f} deg {net} at ({x:.2f},{y:.2f})")
    if verbose:
        for e in errs:
            print("  " + e)
        print(f"angles: {len(errs)} problem(s)")
    return errs


POWER_NETS = ("GND", "+5V", "5V_IN", "+3V3", "3V3_IN")


def width_check(b, sig, pwr, verbose=True):
    """Every track of a net has the same width: `pwr` for POWER_NETS, `sig` otherwise."""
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


def drc(b, clr=0.35, hole_clr=0.3, edge=0.5, verbose=True):
    errs = []
    items = copper_items(b)

    def dist(i, j):
        ki, gi, ri = i[0], i[2], i[3]
        kj, gj, rj = j[0], j[2], j[3]
        if ki == "pad" and kj == "pad":
            dd = math.hypot(gi[0] - gj[0], gi[1] - gj[1])
        elif ki == "pad":
            dd = d_pt_seg(*gi, *gj[0], *gj[1])
        elif kj == "pad":
            dd = d_pt_seg(*gj, *gi[0], *gi[1])
        else:
            dd = d_seg_seg(gi[0], gi[1], gj[0], gj[1])
        return dd - ri - rj

    # clearance between different nets
    for a in range(len(items)):
        for c in range(a + 1, len(items)):
            i, j = items[a], items[c]
            if i[1] == j[1]:
                continue
            g = dist(i, j)
            if g < clr - 1e-6:
                errs.append(f"CLR {g:.3f} {i[4]} <-> {j[4]}")
    # holes (unused pins, mounting)
    for h in b.all_holes():
        for i in items:
            if i[0] == "pad":
                g = math.hypot(h.x - i[2][0], h.y - i[2][1]) - h.drill / 2 - i[3]
            else:
                g = d_pt_seg(h.x, h.y, *i[2][0], *i[2][1]) - h.drill / 2 - i[3]
            lim = hole_clr if h.kind == "pin" else 1.6
            if g < lim - 1e-6:
                errs.append(f"HOLE {g:.3f} hole({h.x:.2f},{h.y:.2f},{h.kind}) <-> {i[4]}")
    # board edge
    for i in items:
        if i[0] == "pad":
            xs, ys = [i[2][0]], [i[2][1]]
        else:
            xs, ys = [i[2][0][0], i[2][1][0]], [i[2][0][1], i[2][1][1]]
        m = min(min(xs), min(ys), b.w - max(xs), b.h - max(ys)) - i[3]
        if m < edge - 1e-6:
            errs.append(f"EDGE {m:.3f} {i[4]}")
    # keepouts
    for (x0, y0, x1, y1, lab) in b.keepouts:
        for i in items:
            pts = [i[2]] if i[0] == "pad" else list(i[2])
            for (x, y) in pts:
                if x0 <= x <= x1 and y0 <= y <= y1:
                    errs.append(f"KEEPOUT {lab} {i[4]}")
    # connectivity
    parent = list(range(len(items)))

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def union(x, y):
        parent[find(x)] = find(y)

    by_net = defaultdict(list)
    for k, i in enumerate(items):
        by_net[i[1]].append(k)
    for net, ks in by_net.items():
        for a in range(len(ks)):
            for c in range(a + 1, len(ks)):
                if dist(items[ks[a]], items[ks[c]]) <= 0.01:
                    union(ks[a], ks[c])
    idx = {i[4]: k for k, i in enumerate(items) if i[0] == "pad"}
    for w in b.wires:
        union(idx[w.p1], idx[w.p2])
    for net, pads in b.nets().items():
        groups = defaultdict(list)
        for q in pads:
            groups[find(idx[q.id])].append(q.id)
        if len(groups) > 1:
            errs.append(f"OPEN {net}: " + " | ".join(",".join(g) for g in groups.values()))
    # dangling track ends (end point not on a pad and not on another segment)
    if verbose:
        for e in errs:
            print("  " + e)
        print(f"DRC: {len(errs)} problem(s)")
    return errs


# --------------------------------------------------------------------------
# render (matplotlib)
# --------------------------------------------------------------------------
NET_COLORS = {}


def net_color(net):
    import colorsys
    if net in ("GND",):
        return "#3c8dbc"
    if net in ("+5V",):
        return "#d9534f"
    if net in ("+3V3",):
        return "#f0ad4e"
    if net not in NET_COLORS:
        h = (len(NET_COLORS) * 0.137 + 0.3) % 1.0
        r, g, bb = colorsys.hsv_to_rgb(h, 0.65, 0.85)
        NET_COLORS[net] = (r, g, bb)
    return NET_COLORS[net]


def render(b, path, mode="assembly", dpi=600, show_netnames=False, body_labels=False):
    """mode: assembly | debug | copper (black copper, for toner transfer) | bottom"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle

    scale = 1 / 25.4
    margin = 6.0 if mode == "copper" else 2.0
    fig = plt.figure(figsize=((b.w + 2 * margin) * scale * 3,
                              (b.h + 2 * margin) * scale * 3))
    if mode == "copper":
        fig = plt.figure(figsize=((b.w + 2 * margin) * scale,
                                  (b.h + 2 * margin) * scale))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-margin, b.w + margin)
    ax.set_ylim(b.h + margin, -margin)
    ax.set_aspect("equal")
    ax.axis("off")
    mirror = mode == "bottom"

    def X(x):
        return b.w - x if mirror else x

    if mode == "copper":
        fig.patch.set_facecolor("white")
        ax.add_patch(Rectangle((0, 0), b.w, b.h, fill=False, lw=0.3, ec="black"))
        for t in b.tracks:
            xs = [X(p[0]) for p in t.pts]
            ys = [p[1] for p in t.pts]
            ax.plot(xs, ys, color="black", lw=t.w / 25.4 * 72, solid_capstyle="round",
                    solid_joinstyle="round")
        for q in b.all_pads():
            ax.add_patch(Circle((X(q.x), q.y), q.d / 2, color="black"))
            if q.drill:
                ax.add_patch(Circle((X(q.x), q.y), 0.35, color="white"))
        for h in b.all_holes():
            ax.add_patch(Circle((X(h.x), h.y), 0.35, fill=False, lw=0.2, ec="black"))
        ax.plot([0, 10], [b.h + 3.0, b.h + 3.0], color="black", lw=1.0)
        ax.text(5, b.h + 4.6, "10 mm (do lai sau khi in)", fontsize=6, ha="center", va="center")
        ax.text(b.w / 2, -3.0, f"{b.name} - lop dong mat duoi, nhin tu mat linh kien, ti le 1:1",
                fontsize=6, ha="center", va="center")
        fig.savefig(path, dpi=dpi, facecolor="white")
        plt.close(fig)
        return

    board_c = "#1f5f3a" if mode != "debug" else "#203828"
    fig.patch.set_facecolor("#ffffff")
    ax.add_patch(Rectangle((0, 0), b.w, b.h, color=board_c, zorder=0))

    lw_mm = 72 / 25.4 * 3  # points per mm at this figure scale
    for t in b.tracks:
        c = net_color(t.net) if mode == "debug" else "#c98a3a"
        ax.plot([X(p[0]) for p in t.pts], [p[1] for p in t.pts], color=c,
                lw=t.w * lw_mm, solid_capstyle="round", solid_joinstyle="round",
                alpha=0.95 if mode == "debug" else 0.55, zorder=2)
    for q in b.all_pads():
        c = net_color(q.net) if (mode == "debug" and q.net) else "#d8a24a"
        if mode == "debug" and not q.net:
            c = "#888888"
        ax.add_patch(Circle((X(q.x), q.y), q.d / 2, color=c, zorder=3))
        if q.drill:
            ax.add_patch(Circle((X(q.x), q.y), q.drill / 2, color="#111111", zorder=4))
        if show_netnames and q.net:
            ax.text(X(q.x), q.y + 0.15, q.net.replace("+", ""), fontsize=2.2,
                    ha="center", va="center", color="white", zorder=9)
    for h in b.all_holes():
        ax.add_patch(Circle((X(h.x), h.y), h.drill / 2, color="#f4f4f4", zorder=4))
        if h.kind == "mount":
            ax.add_patch(Circle((X(h.x), h.y), h.drill / 2 + 1.0, fill=False,
                                ec="#dddddd", lw=0.5, ls=":", zorder=4))
    if mode != "bottom":
        for p in b.parts:
            for (x1, y1, x2, y2) in p.silk:
                ax.plot([x1, x2], [y1, y2], color="white", lw=0.18 * lw_mm, zorder=5)
            for (x, y, s, size, rot) in p.texts:
                ax.text(x, y, s, fontsize=size * 7.2, ha="center", va="center",
                        rotation=rot, color="white", zorder=6, family="DejaVu Sans")
            if p.body:
                x0, y0, x1, y1 = p.body
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                                       ec="#9fd3ff", lw=0.25 * lw_mm, ls="--", zorder=7))
                if p.body_label and body_labels:
                    bx, by, s = p.body_label
                    ax.text(bx, by, s, fontsize=6.5, color="#9fd3ff", ha="center",
                            va="center", zorder=7)
        for (x1, y1, x2, y2) in b.silk:
            ax.plot([x1, x2], [y1, y2], color="white", lw=0.18 * lw_mm, zorder=5)
        for (x, y, s, size, rot) in b.texts:
            ax.text(x, y, s, fontsize=size * 7.2, ha="center", va="center",
                    rotation=rot, color="white", zorder=6)
        for w in b.wires:
            a, c = b.pad(w.p1), b.pad(w.p2)
            ax.plot([a.x, c.x], [a.y, c.y], color="#ff4040", lw=0.5 * lw_mm,
                    ls="-", zorder=8, alpha=0.9)
    for (x0, y0, x1, y1, lab) in b.keepouts:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#ff9999",
                               lw=0.2 * lw_mm, ls=":", zorder=7))
    fig.savefig(path, dpi=dpi // 3 if mode != "copper" else dpi,
                facecolor=fig.get_facecolor())
    plt.close(fig)
