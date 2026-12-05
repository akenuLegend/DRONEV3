"""Regenerate every output of the drone carrier board v3.

    cd PCBDroneDesign/old/v3/tools
    python make_all.py

Needs Python 3, matplotlib and shapely. Stops before writing outputs if DRC,
the 5 mm spacing check, the angle check or the width check finds a problem.
"""
import os
import sys

from layout import PWR, SIG, build, HOLE_KEEP
from pcbgen import (angle_check, chamfer_tracks, drc, make_pour, min_clearances, render,
                    spacing_check, width_check)
import export

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
STEM = "DroneFC_v3"

BOM = [
    # ref, qty, value, note (no diacritics in CSV for Excel safety)
    ("U1", 1, "ESP32-S3-DevKitC-1 44 chan", "Dung doc, anten huong mui drone, USB o phia sau"),
    ("U1 socket", 2, "Rao cai (female) 1x22, 2.54 mm", "Han du 44 chan"),
    ("U2", 1, "GY-521 (MPU6050)", "Chip huong len, hang chan ben trai, VCC o tren"),
    ("U2 socket", 1, "Rao cai 1x8, 2.54 mm", ""),
    ("U2 standoff", 2, "Tru dong/nhua M2.5 cai-cai cao khoang 11 mm + 4 vit M2.5", "Lo H5 H6, do chieu cao rao that"),
    ("U3", 1, "OLED 0.96 SSD1306 I2C 4 chan (VCC GND SCL SDA)", "Hang chan o mep tren"),
    ("U3 socket", 1, "Rao cai 1x4, 2.54 mm", ""),
    ("U4", 1, "AMS1117-3.3 SOT-223", "Mat duoi, gan nguon 5 V"),
    ("J1", 1, "Domino 3.5 mm 2 chan (KF350-2P)", "Nguon 5 V vao, day vao tu mep phai"),
    ("J2", 4, "Domino 3.5 mm 2 chan (KF350-2P), ghep lien", "ESC M3 M2 M4 M1, moi khoi S va G, day vao tu mep sau"),
    ("J3", 1, "Han day truc tiep (4 lo 1.0 mm)", "MTF-01P: TXD RXD 5V GND"),
    ("J4", 1, "Han day truc tiep (4 lo 1.0 mm)", "BMP388/390: SCL SDA 3V3 GND"),
    ("D1", 1, "LED 3 mm", "Bao nguon 5 V, chan dai (+) vao lo co dau +"),
    ("R1", 1, "1 kohm 1206", "Mat duoi, LED khoang 3 mA"),
    ("C1", 1, "22 uF 10 V X5R 1206", "Mat duoi, loc 5 V canh domino nguon"),
    ("C2", 1, "10 uF 16 V X5R 1206", "Mat duoi, tu vao AMS1117"),
    ("C3", 1, "22 uF 10 V X5R 1206", "Mat duoi, tu ra AMS1117"),
    ("C4", 1, "22 uF 10 V X5R 1206", "Mat duoi, canh chan 5V cua ESP32"),
    ("H1-H4", 4, "Vit M3 + tru (spacer) nhua", "Bat board vao tam tren khung F450"),
]


def main():
    b = build()
    chamfer_tracks(b)
    make_pour(b)
    errs = drc(b) + spacing_check(b) + angle_check(b) + width_check(b, SIG, PWR)
    if errs:
        sys.exit("DRC, spacing, angle or width check failed, outputs not written")
    clr, holes = min_clearances(b)
    for L, (g, a, c) in clr.items():
        print(f"min clearance {L}: {g:.3f} mm ({a} <-> {c})")
    print("copper to hole edge: " + ", ".join(f"{k} {v:.2f}" for k, v in holes.items()))
    pv = os.path.join(ROOT, "preview")
    os.makedirs(pv, exist_ok=True)
    render(b, os.path.join(pv, "assembly_top.png"), mode="assembly")
    render(b, os.path.join(pv, "nets_debug.png"), mode="debug", show_netnames=True)
    render(b, os.path.join(pv, "copper_top.png"), mode="top")
    render(b, os.path.join(pv, "copper_bottom_view.png"), mode="bottom")
    p = os.path.join(pv, "_debug.png")
    if os.path.exists(p):
        os.remove(p)
    files, nholes = export.gerbers(b, os.path.join(ROOT, "gerber"), STEM)
    ed = os.path.join(ROOT, "eagle")
    os.makedirs(ed, exist_ok=True)
    export.eagle_brd(b, os.path.join(ed, f"{STEM}.brd"))
    export.eagle_sch(b, os.path.join(ed, f"{STEM}.sch"))
    bd = os.path.join(ROOT, "bom")
    os.makedirs(bd, exist_ok=True)
    export.netlist_csv(b, os.path.join(bd, "netlist.csv"))
    with open(os.path.join(bd, "BOM.csv"), "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("ref,qty,value,note\n")
        for r, q, v, d in BOM:
            f.write(f'"{r}",{q},"{v}","{d}"\n')
    ntr = {L: sum(len(t.pts) - 1 for t in b.tracks if t.layer == L) for L in ("F", "B")}
    print(f"board {b.w} x {b.h} mm, {len(list(b.all_pads()))} pads, {len(b.vias)} vias, "
          f"{nholes} drill hits, track segments top {ntr['F']} bottom {ntr['B']}, "
          f"{len(b.nets())} nets, {len(b.pour)} pour island(s)")


if __name__ == "__main__":
    main()
