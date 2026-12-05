"""Regenerate every output of the drone carrier board.

    cd PCBDroneDesign/old/v2/tools
    python make_all.py

Stops before writing outputs if DRC finds a problem.
"""
import os
import sys

from layout import PWR, SIG, build
from pcbgen import angle_check, chamfer_tracks, drc, render, spacing_check, width_check
import export

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
STEM = "DroneFC"

BOM = [
    # ref, qty, value, note (no diacritics in CSV for Excel safety)
    ("U1", 1, "ESP32-S3-DevKitC-1 44 chan (N8, N8R2, N8R8 hoac N16R8)", "USB quay ra mep trai, nap qua cong ghi UART"),
    ("U1 socket", 4, "Rao cai (female) 1x6, 1x3, 1x5, 1x2, 2.54 mm", "J1-17..22, J1-1..3, J3-4..8, J3-17..18. Vi tri khac khong khoan lo"),
    ("U2", 1, "GY-521 (MPU6050)", "Cam truc tiep, chip huong len, hang chan o mep duoi"),
    ("U2 socket", 1, "Rao cai 1x8, 2.54 mm", ""),
    ("U3", 1, "OLED 0.96 SSD1306 I2C 4 chan (VCC GND SCL SDA)", "Cam truc tiep, hang chan o mep tren, chu hien xuoi"),
    ("U3 socket", 1, "Rao cai 1x4, 2.54 mm", ""),
    ("J1 J2", 2, "Rao duc (male) 1x2 dung", "5V IN, SW 5V"),
    ("J5 J6", 2, "Rao duc 1x2 dung", "3V3 IN, SW 3V3"),
    ("J7", 1, "Rao cai 1x2", "Cam chan LED"),
    ("J8", 1, "Rao duc 2x4 dung (hoac 4 x 1x2)", "ESC M3 M2 M4 M1, hang tren GND, hang duoi tin hieu"),
    ("J9", 1, "Rao duc 1x4 dung", "MTF-01P: 5V TX RX GND"),
    ("J10", 1, "Rao duc 1x4 dung", "BARO: 3V3 GND SCL SDA"),
    ("R2", 1, "1 kohm 1206 (SMD, mat dong)", "Han che dong LED tren nguon 5 V, khoang 3 mA"),
    ("C1", 1, "22 uF 10 V X5R 1206 (SMD, mat dong)", "Loc 5 V canh chan 5V cua ESP32-S3"),
    ("C2", 1, "22 uF 10 V X5R 1206 (SMD, mat dong)", "Loc 3.3 V duoi OLED"),
    ("H1-H4", 4, "Oc nhua M3 + tru dong (spacer) nhua", "Lo 3.2 mm, luoi 25 x 25 mm, vat truoc khi cam module"),
    ("LED", 1, "LED 3 mm hoac 5 mm", "Cam vao J7, chan dai (+) vao lo co dau +"),
    ("SW", 1, "Cong tac 2 cuc (DPDT/2P2T)", "Cuc 1 noi J2, cuc 2 noi J6"),
]


def main():
    b = build()
    chamfer_tracks(b)      # no 90-degree corners: each becomes two 135-degree bends
    errs = drc(b) + spacing_check(b) + angle_check(b) + width_check(b, SIG, PWR)
    if errs:
        sys.exit("DRC, spacing, angle or width check failed, outputs not written")
    pv = os.path.join(ROOT, "preview")
    os.makedirs(pv, exist_ok=True)
    render(b, os.path.join(pv, "assembly_top.png"), mode="assembly")
    render(b, os.path.join(pv, "nets_debug.png"), mode="debug", show_netnames=True)
    render(b, os.path.join(pv, "copper_bottom_view.png"), mode="bottom")
    render(b, os.path.join(pv, "copper_toner_1to1.pdf"), mode="copper")
    for f in ("_debug.png", "_assembly.png"):
        p = os.path.join(pv, f)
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
    ntr = sum(len(t.pts) - 1 for t in b.tracks)
    print(f"board {b.w} x {b.h} mm, {len(list(b.all_pads()))} pads, {nholes} holes, "
          f"{ntr} track segments, {len(b.nets())} nets, {len(b.wires)} wire links")


if __name__ == "__main__":
    main()
