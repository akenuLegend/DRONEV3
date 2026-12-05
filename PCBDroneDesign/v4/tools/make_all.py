"""Regenerate every output of the drone carrier board v4 (single layer).

    cd PCBDroneDesign/v4/tools
    python make_all.py

Needs Python 3, matplotlib and shapely. Stops before writing outputs if DRC,
the 5 mm spacing check, the angle check or the width check finds a problem.
"""
import os
import sys

from layout import PWR, SIG, build
from pcbgen import (angle_check, chamfer_tracks, drc, min_clearances, render, render_toner,
                    spacing_check, width_check)
import export

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
STEM = "DroneFC_v4"

BOM = [
    # ref, qty, value, note (no diacritics in CSV for Excel safety)
    ("U1", 1, "ESP32-S3-DevKitC-1 44 chan", "Dung doc, anten huong mui drone, USB o phia sau"),
    ("U1 socket", 2, "Rao cai (female) 1x22, 2.54 mm", "Han du 44 chan"),
    ("U2", 1, "GY-521 (MPU6050)", "Chip huong len, hang chan ben trai, VCC o tren"),
    ("U2 socket", 1, "Rao cai 1x8, 2.54 mm", ""),
    ("U2 standoff", 2, "Tru M2.5 cai-cai cao khoang 11 mm + 4 vit M2.5", "Lo H5 H6, do chieu cao rao that"),
    ("U3", 1, "OLED 0.96 SSD1306 I2C 4 chan (VCC GND SCL SDA)", "Cam xoay 180 do: hang chan o mep duoi"),
    ("U3 socket", 1, "Rao cai 1x4, 2.54 mm", ""),
    ("U4", 1, "AMS1117-3.3 SOT-223", "Mat dong, cap 3.3 V cho OLED, BMP388, GY-521"),
    ("J1", 1, "Domino 3.5 mm 2 chan (KF350-2P)", "Nguon 5 V vao, day vao tu mep phai"),
    ("J2", 4, "Domino 3.5 mm 2 chan (KF350-2P)", "2 khoi cho tin hieu M3 M2 M4 M1, 2 khoi cho GND, cach nhau 1 mm"),
    ("J3", 1, "Han day truc tiep (4 lo 1.0 mm)", "MTF-01P: TXD RXD 5V GND"),
    ("J4", 1, "Han day truc tiep (4 lo 1.0 mm)", "BMP388/390: GND SCL SDA 3V3"),
    ("D1", 1, "LED 3 mm", "Bao nguon 5 V, chan dai (+) vao lo co dau +"),
    ("R1", 1, "1 kohm 1206", "Mat dong, LED khoang 3 mA"),
    ("C1", 1, "22 uF 10 V X5R 1206", "Mat dong, loc 5 V canh domino nguon, cung la tu vao AMS1117"),
    ("C2", 1, "22 uF 10 V X5R 1206", "Mat dong, tu ra AMS1117"),
    ("H1-H4", 4, "Vit M3 + tru (spacer) nhua", "Bat board vao tam tren khung F450"),
]

# Markings for the preview images only. The toner PDF never gets them.
# (ref, label, label x, label y) in board mm, label position seen from the top.
SMD_NOTES = [
    ("U4", "U4 AMS1117", 66.0, 42.5),
    ("C2", "C2 22uF", 52.5, 50.1),
    ("C1", "C1 22uF", 72.0, 68.0),
    ("R1", "R1 1k", 55.0, 66.5),
]
LEGEND = [
    "Khung đỏ: linh kiện dán (SMD) hàn thẳng lên pad ở mặt đồng. KHÔNG khoan các pad này.",
    "Pad có lỗ đen ở giữa: khoan lỗ, linh kiện cắm từ mặt trên, hàn ở mặt đồng.",
]


def main():
    b = build()
    chamfer_tracks(b)
    errs = drc(b) + spacing_check(b) + angle_check(b) + width_check(b, SIG, PWR)
    if errs:
        sys.exit("DRC, spacing, angle or width check failed, outputs not written")
    clr, holes = min_clearances(b)
    for L, (g, a, c) in clr.items():
        if g > 1e6:
            continue
        print(f"min clearance {L}: {g:.3f} mm ({a} <-> {c})")
    print("copper to hole edge: " + ", ".join(f"{k} {v:.2f}" for k, v in holes.items()))
    pv = os.path.join(ROOT, "preview")
    os.makedirs(pv, exist_ok=True)
    render(b, os.path.join(pv, "assembly_top.png"), mode="assembly", notes=SMD_NOTES,
           legend=LEGEND + ["Hình nhìn từ mặt trên (mặt linh kiện cắm), xuyên qua bo."])
    render(b, os.path.join(pv, "nets_debug.png"), mode="debug", show_netnames=True)
    render(b, os.path.join(pv, "copper_bottom_view.png"), mode="bottom", notes=SMD_NOTES,
           legend=LEGEND + ["Hình nhìn từ mặt đồng (mặt dưới), đã lật trái phải."])
    p = os.path.join(pv, "_debug.png")
    if os.path.exists(p):
        os.remove(p)
    pr = os.path.join(ROOT, "print")
    os.makedirs(pr, exist_ok=True)
    render_toner(b, os.path.join(pr, f"{STEM}_toner_1to1_A4.pdf"),
                 title=f"{b.name} - mach 1 lop, ban in ui muc (toner transfer)")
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
    nseg = sum(len(t.pts) - 1 for t in b.tracks)
    print(f"board {b.w} x {b.h} mm, 1 layer, {len(list(b.all_pads()))} pads, "
          f"{nholes} drill hits, {nseg} track segments, {len(b.nets())} nets, 0 jumpers")


if __name__ == "__main__":
    main()
