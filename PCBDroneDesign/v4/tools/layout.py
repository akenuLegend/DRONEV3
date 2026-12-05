"""Placement and routing of the drone carrier board v4 (1 layer, 80 x 80 mm).

Pin map: main/PIN_MAPPING.md v3.0 and drone_alt_hold_1m.ino (config 0xA41F1208).
All coordinates in mm, top view, origin top-left, y downwards. The drone nose
is the top edge (y = 0). All copper is on the bottom (copper side).

Pins changed from v3 so that every line fits on one layer without a jumper:
- MPU6050 SCL GPIO41 (J3-7), SDA GPIO40 (J3-8), INT GPIO39 (J3-9). Same top to
  bottom order as the SCL, SDA, INT pins of the GY-521, so the three lines run
  straight into the left side of its header.
- I2C1 (BMP388, OLED) SCL GPIO1 (J3-4), SDA GPIO2 (J3-5): the two top signal
  pins, so the bus runs east along the nose side above everything else.
- MTF-01P UART1 RX GPIO21 (J3-18), TX GPIO47 (J3-17): the two bottom signal
  pins, so the MTF pads sit next to the 5 V line.
- ESC pins unchanged (GPIO11..14 on J1-17..20).
- OLED plugged rotated 180 degrees (header at the bottom of the module), the
  firmware turns the picture with setRotation(2).

Power topology:
- GND: one line from ESP32 J1-22 along the rear edge (feeds the ESC G pins from
  below), up the right edge and along the nose edge. Every GND load branches
  off it. J3-1, J3-21 and J3-22 are GND inside the DevKitC-1 and stay without
  board copper.
- +5V: from ESP32 J1-21 inside the GND line along the rear edge, under the ESC
  signal pins, then north between the S and G terminal blocks to the power
  terminal, the AMS1117, the LED and the MTF-01P.
- +3V3: AMS1117 tab to the OLED, the BMP388 and the GY-521.

Rules:
- Every top-side part with a body keeps 5 mm from every other one.
- Track width: SIG for signals, PWR for POWER_NETS, the same along the whole track.
- Horizontal, vertical and 45-degree segments; make_all.py cuts 90-degree bends.
- Copper keeps HOLE_KEEP from each M3 frame hole and STANDOFF_KEEP from each
  GY-521 standoff hole.
"""
from pcbgen import Board, Part, Hole, P, POWER_NETS

W, H = 80.0, 80.0
SIG, PWR = 0.8, 1.2
NAME = "DroneFC S3 v4.0"

# ---------------------------------------------------------------- frame holes
DIAG = 65.0
CX, CY = W / 2, H / 2
MOUNT = [(CX, CY - DIAG / 2), (CX - DIAG / 2, CY), (CX + DIAG / 2, CY), (CX, CY + DIAG / 2)]
MOUNT_DRILL = 3.2
HOLE_KEEP = 3.6

# ---------------------------------------------------------------- ESP32-S3
ROW = 22.86
ESP_X0, ESP_Y0 = 1.0, 3.0
XL = ESP_X0 + 1.27                   # J1 row 2.27
XR = XL + ROW                        # J3 row 25.13
ESP_BODY = (ESP_X0, ESP_Y0, ESP_X0 + 25.40, ESP_Y0 + 62.74)


def YP(i):
    return ESP_Y0 + 1.40 + (i - 1) * P


J1 = {1: ("3V3", None), 2: ("3V3", None), 3: ("RST", None), 4: ("4", None),
      5: ("5", None), 6: ("6", None), 7: ("7", None), 8: ("15", None),
      9: ("16", None), 10: ("17", None), 11: ("18", None), 12: ("8", None),
      13: ("3", None), 14: ("46", None), 15: ("9", None), 16: ("10", None),
      17: ("11", "ESC_M1"), 18: ("12", "ESC_M4"), 19: ("13", "ESC_M2"),
      20: ("14", "ESC_M3"), 21: ("5V", "+5V"), 22: ("G", "GND")}
J3 = {1: ("G", "GND"), 2: ("TX", None), 3: ("RX", None), 4: ("1", "I2C1_SCL"),
      5: ("2", "I2C1_SDA"), 6: ("42", None), 7: ("41", "IMU_SCL"),
      8: ("40", "IMU_SDA"), 9: ("39", "IMU_INT"), 10: ("38", None), 11: ("37", None),
      12: ("36", None), 13: ("35", None), 14: ("0", None), 15: ("45", None),
      16: ("48", None), 17: ("47", "MTF_RX"), 18: ("21", "MTF_TX"),
      19: ("20", None), 20: ("19", None), 21: ("G", "GND"), 22: ("G", "GND")}

# ---------------------------------------------------------------- GY-521 (MPU6050)
# Same place and orientation as v3: centred on the board, chip up, header on the
# LEFT edge, VCC at the top. +Y arrow to the nose (MPU_MOUNT_Y_FORWARD 1).
GY_W, GY_H = 15.56, 20.26
GY_PIN_IN = 1.27
GY_X0 = CX - GY_W / 2                  # 32.22
GY_Y0 = CY - GY_H / 2                  # 29.87
XM = GY_X0 + GY_PIN_IN                 # 33.49
GY_NAMES = [("VCC", "+3V3"), ("GND", "GND"), ("SCL", "IMU_SCL"), ("SDA", "IMU_SDA"),
            ("XDA", None), ("XCL", None), ("AD0", None), ("INT", "IMU_INT")]


def YM(k):
    return CY + (k - 3.5) * P


GY_HOLE_DX, GY_HOLE_DY = 12.42, 8.18
STANDOFF = [(XM + GY_HOLE_DX, CY - GY_HOLE_DY), (XM + GY_HOLE_DX, CY + GY_HOLE_DY)]
STANDOFF_DRILL = 2.7
STANDOFF_KEEP = 3.4

# ---------------------------------------------------------------- OLED 0.96 inch
# Same body as v3 but plugged rotated 180 degrees: header on the BOTTOM edge of
# the module, 1.45 mm inside, pins left to right SDA SCL GND VCC.
OLED = (52.6, 0.4, 52.6 + 27.3, 0.4 + 27.8)
Y_OLED = OLED[3] - 1.45                                   # 26.75
X_OLED = [(OLED[0] + OLED[2]) / 2 + (k - 1.5) * P for k in range(4)]   # 62.44 .. 70.06
OLED_PINS = [("SDA", "I2C1_SDA"), ("SCL", "I2C1_SCL"), ("GND", "GND"), ("VCC", "+3V3")]

# ---------------------------------------------------------------- wire pads
# MTF-01P: row south of the GY-521, left to right TXD RXD 5V GND (cable wires 4 3 2 1).
Y_MTF = 56.0
X_MTF = [30.0, 30.0 + P, 30.0 + 2 * P, 30.0 + 3 * P]     # 30.00 32.54 35.08 37.62
# BMP388: column on the I2C1 lines, top to bottom GND SCL SDA 3V3.
X_BMP = 48.0
Y_BMP = [YP(4) - P, YP(4), YP(5), YP(5) + P]             # 9.48 12.02 14.56 17.10

# ---------------------------------------------------------------- 3.5 mm terminal blocks
DOM_P = 3.5
DOM_D, DOM_DRILL = 2.4, 1.3
# ESC: four signal pins (blocks of 2) then a 1 mm gap for the +5V line, then four
# ground pins. Wire entry to the rear edge.
Y_ESC = 74.6
ESC_ORDER = [("M3", "ESC_M3"), ("M2", "ESC_M2"), ("M4", "ESC_M4"), ("M1", "ESC_M1")]
X_ESC_S = [46.0, 49.5, 53.0, 56.5]
X_ESC_G = [61.0, 64.5, 68.0, 71.5]
# Power: one 2-pin block on the right edge, wire entry to the right.
X_PWR = 76.4
Y_PWR = [58.6, 62.1]        # +5V, GND

# ---------------------------------------------------------------- routing levels
X_GND_L = 4.4               # GND down the channel, left of everything
X_5V_L = 6.0                # +5V down the channel
Y_GND_R = 78.4              # GND along the rear edge
Y_5V_R = 76.8               # +5V along the rear edge, under the ESC signal pins
X_GND_E = 78.6              # GND up the right edge
Y_GND_T = 1.2               # GND along the nose edge
X_5V_UP = 58.75             # +5V north between the S and G blocks
Y_5V = 58.6                 # +5V line to the MTF pad, power terminal and AMS1117
ESC_DROP = [11.0, 9.8, 8.6, 7.4]         # M1 M4 M2 M3 columns in the channel
ESC_LEVEL = [60.0, 61.2, 62.4, 63.6]     # M1 M4 M2 M3 eastbound rows
AMS_X, AMS_PIN_Y = 66.0, 56.4
AMS_TAB_Y = AMS_PIN_Y - 6.3              # 50.1
Y_GND_AMS = AMS_PIN_Y - 3.15             # 53.25, GND line under the AMS1117 body
X_GND_GY = X_MTF[3]                      # 37.62, GND riser right of the GY-521 header
Y_3V3_N = 27.3              # +3V3 west to the GY-521 and BMP388
Y_3V3_E = 29.3              # +3V3 east to the OLED VCC
IMU_COL = {"IMU_SCL": 31.63, "IMU_SDA": 30.43, "IMU_INT": 29.23}
X_MTF_TX, X_MTF_RX = 26.83, 28.03
Y_MTF_RX = 53.0


def build():
    b = Board(W, H, NAME)
    top_parts(b)
    bottom_parts(b)
    for k, (x, y) in enumerate(MOUNT):
        b.holes.append(Hole(x, y, MOUNT_DRILL, "mount", f"H{k + 1}", HOLE_KEEP))
    for k, (x, y) in enumerate(STANDOFF):
        b.holes.append(Hole(x, y, STANDOFF_DRILL, "standoff", f"H{k + 5}", STANDOFF_KEEP))
    b.keepouts.append((0.0, 0.0, ESP_BODY[2] + 1.0, ESP_Y0 + 0.4, "antenna"))
    # joined inside the parts, not by board copper
    for pin in ("J3-1", "J3-21", "J3-22"):
        b.internal.append(("U1.J1-22", f"U1.{pin}", "DevKitC-1 GND plane"))
    b.internal.append(("U4.2", "U4.4", "AMS1117 tab is VOUT"))
    route(b)
    silkscreen(b)
    return b


def _rect(x0, y0, x1, y1):
    return [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]


def top_parts(b):
    # ---------------- U1 ESP32-S3-DevKitC-1, two full 1x22 sockets ----------------
    u1 = Part("U1", "ESP32-S3-DevKitC-1", "ESP32S3_DEVKITC1_2x22", XL, YP(1),
              desc="ESP32-S3-DevKitC-1 44 chan, 2 rao cai 1x22, anten huong mui drone")
    for tag, tab, x in (("J1-", J1, XL), ("J3-", J3, XR)):
        for i in range(1, 23):
            name, net = tab[i]
            u1.add_pad(f"{tag}{i}", name if not name.isdigit() else f"IO{name}", x, YP(i),
                       net, d=1.8)
        y0, y1 = YP(1) - 1.27, YP(22) + 1.27
        u1.silk += _rect(x - 1.27, y0, x + 1.27, y1)
    u1.body = ESP_BODY
    b.part(u1)

    # ---------------- U2 GY-521 ----------------
    u2 = Part("U2", "GY-521 MPU6050", "GY521_1x8", XM, YM(0),
              desc="GY-521 cam rao cai 1x8, hang chan ben trai, chip huong len, VCC o tren")
    for k, (name, net) in enumerate(GY_NAMES):
        u2.add_pad(k + 1, name, XM, YM(k), net)
    u2.body = (GY_X0, GY_Y0, GY_X0 + GY_W, GY_Y0 + GY_H)
    b.part(u2)

    # ---------------- U3 OLED, rotated 180 degrees ----------------
    u3 = Part("U3", "OLED SSD1306 0.96", "OLED_1x4", X_OLED[0], Y_OLED,
              desc="OLED 0.96 inch I2C, rao cai 1x4, cam xoay 180 do: hang chan o mep duoi")
    for k, (name, net) in enumerate(OLED_PINS):
        u3.add_pad(k + 1, name, X_OLED[k], Y_OLED, net)
    u3.body = OLED
    b.part(u3)

    # ---------------- J3 MTF-01P wire pads ----------------
    j3 = Part("J3", "MTF-01P", "WIRE_1x4", X_MTF[0], Y_MTF,
              desc="Lo han day toi MicoAir MTF-01P (UART1)")
    for k, (name, net) in enumerate([("TXD", "MTF_TX"), ("RXD", "MTF_RX"),
                                     ("5V", "+5V"), ("GND", "GND")]):
        j3.add_pad(k + 1, name, X_MTF[k], Y_MTF, net, d=2.0)
    b.part(j3)

    # ---------------- J4 BMP388 wire pads ----------------
    j4 = Part("J4", "BMP388", "WIRE_1x4", X_BMP, Y_BMP[0],
              desc="Lo han day toi BMP388/BMP390 (I2C1)")
    for k, (name, net) in enumerate([("GND", "GND"), ("SCL", "I2C1_SCL"),
                                     ("SDA", "I2C1_SDA"), ("3V3", "+3V3")]):
        j4.add_pad(k + 1, name, X_BMP, Y_BMP[k], net, d=2.0)
    b.part(j4)

    # ---------------- J2 ESC terminal blocks: 4 signal pins, 4 ground pins ----------------
    j2 = Part("J2", "Domino 3.5 mm 4 x 2P", "TB350_8", X_ESC_S[0], Y_ESC,
              desc="2 domino 2 chan cho tin hieu M3 M2 M4 M1, 2 domino 2 chan cho GND")
    for k, (lab, net) in enumerate(ESC_ORDER):
        j2.add_pad(k + 1, f"{lab}_S", X_ESC_S[k], Y_ESC, net, d=DOM_D, drill=DOM_DRILL)
    for k, (lab, _) in enumerate(ESC_ORDER):
        j2.add_pad(k + 5, f"G{k + 1}", X_ESC_G[k], Y_ESC, "GND", d=DOM_D, drill=DOM_DRILL)
    y0, y1 = Y_ESC - 3.6, Y_ESC + 4.0
    x0, x1 = X_ESC_S[0] - DOM_P / 2, X_ESC_G[3] + DOM_P / 2
    j2.outline = (x0, y0, x1, y1)
    xs1, xg0 = X_ESC_S[3] + DOM_P / 2, X_ESC_G[0] - DOM_P / 2
    j2.silk += _rect(x0, y0, xs1, y1) + _rect(xg0, y0, x1, y1)
    j2.silk += [(X_ESC_S[1] + DOM_P / 2, y0, X_ESC_S[1] + DOM_P / 2, y1),
                (X_ESC_G[1] + DOM_P / 2, y0, X_ESC_G[1] + DOM_P / 2, y1)]
    b.part(j2)

    # ---------------- J1 power terminal block (2 pin, 3.5 mm) ----------------
    j1 = Part("J1", "Domino 3.5 mm 2P", "TB350_2", X_PWR, Y_PWR[0],
              desc="Nguon 5 V vao (tu mach ha ap / UBEC)")
    j1.add_pad(1, "+5V", X_PWR, Y_PWR[0], "+5V", d=DOM_D, drill=DOM_DRILL)
    j1.add_pad(2, "GND", X_PWR, Y_PWR[1], "GND", d=DOM_D, drill=DOM_DRILL)
    x0, x1 = X_PWR - 3.8, W
    y0, y1 = Y_PWR[0] - DOM_P / 2, Y_PWR[1] + DOM_P / 2
    j1.outline = (x0, y0, x1, y1)
    j1.silk += _rect(x0, y0, x1 - 0.2, y1)
    b.part(j1)

    # ---------------- D1 power LED, 3 mm through hole ----------------
    lx, ly = 63.2, 64.2
    d1 = Part("D1", "LED 3 mm", "LED3MM", lx, ly, desc="LED bao nguon 5 V")
    d1.add_pad(1, "A", lx, ly, "LED_A", d=1.8, drill=0.9)
    d1.add_pad(2, "K", lx + P, ly, "GND", d=1.8, drill=0.9)
    cx = lx + P / 2
    d1.outline = (cx - 1.8, ly - 1.8, cx + 1.8, ly + 1.8)
    d1.circles.append((cx, ly, 1.7))
    b.part(d1)


def _smd2(ref, value, x, y, nets, vertical, desc, sep=3.0, w=1.4, h=1.8):
    """1206 part on the bottom. nets = (pad1, pad2); pad 1 is at (x, y)."""
    p = Part(ref, value, "R1206" if ref.startswith("R") else "C1206", x, y, desc=desc,
             side="bottom")
    if vertical:
        p.add_pad(1, "1", x, y, nets[0], d=0, drill=0, w=h, h=w)
        p.add_pad(2, "2", x, y + sep, nets[1], d=0, drill=0, w=h, h=w)
    else:
        p.add_pad(1, "1", x, y, nets[0], d=0, drill=0, w=w, h=h)
        p.add_pad(2, "2", x + sep, y, nets[1], d=0, drill=0, w=w, h=h)
    return p


def bottom_parts(b):
    # AMS1117-3.3 SOT-223 on the bottom, tab towards the nose. Seen from the top
    # the pins read 3 (VIN), 2 (VOUT), 1 (GND) left to right. Pin 2 has no board
    # copper: the tab is VOUT inside the package, and the GND line passes
    # between the pins and the tab.
    ax, ay = AMS_X, AMS_PIN_Y - 3.15
    u4 = Part("U4", "AMS1117-3.3", "SOT223", ax, ay, desc="On ap 3.3 V cho OLED, BMP388, GY-521",
              side="bottom")
    u4.add_pad(3, "VIN", ax - 2.3, AMS_PIN_Y, "+5V", d=0, drill=0, w=1.5, h=2.0)
    u4.add_pad(2, "VOUT", ax, AMS_PIN_Y, "+3V3", d=0, drill=0, w=1.5, h=2.0)
    u4.add_pad(1, "GND", ax + 2.3, AMS_PIN_Y, "GND", d=0, drill=0, w=1.5, h=2.0)
    u4.add_pad(4, "TAB", ax, AMS_TAB_Y, "+3V3", d=0, drill=0, w=3.8, h=2.0)
    u4.silk += _rect(ax - 3.3, ay - 1.8, ax + 3.3, ay + 1.8)
    b.part(u4)
    # C1 22 uF at the 5 V input (also the AMS1117 input capacitor)
    b.part(_smd2("C1", "22uF 10V 1206", 72.0, Y_5V, ("+5V", "GND"), True,
                 "Tu loc nguon 5 V vao, cung la tu vao AMS1117", sep=Y_PWR[1] - Y_5V))
    # C2 22 uF at the AMS1117 output (AMS1117 needs >= 22 uF out for stability)
    b.part(_smd2("C2", "22uF 10V 1206", 61.0, AMS_TAB_Y, ("+3V3", "GND"), True,
                 "Tu ra AMS1117", sep=Y_GND_AMS - AMS_TAB_Y))
    # R1 LED resistor
    b.part(_smd2("R1", "1k 1206", 60.0, 61.4, ("+5V", "LED_A"), False,
                 "Dien tro LED bao nguon", sep=3.2))


def route(b):
    def t(net, *pts):
        b.t(net, PWR if net in POWER_NETS else SIG, "B", *pts)

    # ===== GND: J1-22, rear edge, right edge, nose edge =====
    t("GND", (XL, YP(22)), (X_GND_L, YP(22)), (X_GND_L, Y_GND_R), (X_GND_E, Y_GND_R),
      (X_GND_E, Y_GND_T), (X_BMP, Y_GND_T), (X_BMP, Y_BMP[0]))
    for x in X_ESC_G:                                           # ESC ground pins from below
        t("GND", (x, Y_GND_R), (x, Y_ESC))
    t("GND", (X_OLED[2], Y_GND_T), (X_OLED[2], Y_OLED))          # OLED GND from above
    t("GND", (X_PWR, Y_PWR[1]), (X_GND_E, Y_PWR[1]))            # power terminal GND
    # AMS1117 GND to the edge line, and west under the AMS1117 body to the
    # MTF-01P GND pad and the GY-521 GND pin (entered from the right)
    t("GND", (AMS_X + 2.3, AMS_PIN_Y), (X_GND_E, AMS_PIN_Y))
    t("GND", (AMS_X + 2.3, AMS_PIN_Y), (AMS_X + 2.3, Y_GND_AMS), (X_GND_GY, Y_GND_AMS),
      (X_GND_GY, YM(1)), (XM, YM(1)))
    t("GND", (X_GND_GY, Y_GND_AMS), (X_GND_GY, Y_MTF))

    # ===== +5V: J1-21, rear edge inside GND, north between the terminal blocks =====
    t("+5V", (XL, YP(21)), (X_5V_L, YP(21)), (X_5V_L, Y_5V_R), (X_5V_UP, Y_5V_R),
      (X_5V_UP, Y_5V))
    t("+5V", (X_MTF[2], Y_MTF), (X_MTF[2], Y_5V), (X_PWR, Y_5V))
    t("+5V", (AMS_X - 2.3, Y_5V), (AMS_X - 2.3, AMS_PIN_Y))     # AMS1117 VIN
    t("+5V", (X_5V_UP, 61.4), (60.0, 61.4))                     # R1

    # ===== ESC lines: into the channel, down past the header rows, east =====
    for k, pin in enumerate((17, 18, 19, 20)):
        net = J1[pin][1]
        xs = X_ESC_S[[n for _, n in ESC_ORDER].index(net)]
        t(net, (XL, YP(pin)), (ESC_DROP[k], YP(pin)), (ESC_DROP[k], ESC_LEVEL[k]),
          (xs, ESC_LEVEL[k]), (xs, Y_ESC))

    # ===== LED, C1 =====
    t("LED_A", (63.2, 61.4), (63.2, 64.2))
    t("GND", (63.2 + P, 64.2), (72.0, 64.2), (72.0, Y_PWR[1]))
    t("GND", (72.0, Y_PWR[1]), (X_PWR, Y_PWR[1]))

    # ===== +3V3: AMS1117 tab north, east to OLED VCC, west to GY-521 and BMP388 =====
    t("+3V3", (61.0, AMS_TAB_Y), (AMS_X, AMS_TAB_Y))           # C2
    t("+3V3", (AMS_X, AMS_TAB_Y), (AMS_X, Y_3V3_E), (X_OLED[3], Y_3V3_E), (X_OLED[3], Y_OLED))
    t("+3V3", (AMS_X, Y_3V3_E), (59.5, Y_3V3_E), (57.5, Y_3V3_N), (XM, Y_3V3_N), (XM, YM(0)))
    t("+3V3", (X_BMP, Y_3V3_N), (X_BMP, Y_BMP[3]))

    # ===== I2C1: J3-4 / J3-5 east through the BMP388 pads to the OLED (from above) =====
    t("I2C1_SCL", (XR, YP(4)), (X_BMP, Y_BMP[1]))
    t("I2C1_SCL", (X_BMP, Y_BMP[1]), (X_OLED[1], Y_BMP[1]), (X_OLED[1], Y_OLED))
    t("I2C1_SDA", (XR, YP(5)), (X_BMP, Y_BMP[2]))
    t("I2C1_SDA", (X_BMP, Y_BMP[2]), (X_OLED[0], Y_BMP[2]), (X_OLED[0], Y_OLED))

    # ===== MPU6050: J3-7..9 straight into the left side of the GY-521 header =====
    for pin, net, k in ((7, "IMU_SCL", 2), (8, "IMU_SDA", 3), (9, "IMU_INT", 7)):
        x = IMU_COL[net]
        t(net, (XR, YP(pin)), (x, YP(pin)), (x, YM(k)), (XM, YM(k)))

    # ===== MTF-01P UART: J3-18 / J3-17 down the left of the GY-521 =====
    t("MTF_TX", (XR, YP(18)), (X_MTF_TX, YP(18)), (X_MTF_TX, Y_MTF), (X_MTF[0], Y_MTF))
    t("MTF_RX", (XR, YP(17)), (X_MTF_RX, YP(17)), (X_MTF_RX, Y_MTF_RX), (X_MTF[1], Y_MTF_RX),
      (X_MTF[1], Y_MTF))


def silkscreen(b):
    def T(x, y, s, size=0.8, rot=0):
        b.texts.append((x, y, s, size, rot))

    def BT(x, y, s, size=0.8, rot=0):
        b.btexts.append((x, y, s, size, rot))

    T(40.0, 1.6, "MUI DRONE", 1.0)
    b.silk += [(34.6, 2.8, 34.6, 0.7), (34.6, 0.7, 34.0, 1.4), (34.6, 0.7, 35.2, 1.4),
               (45.4, 2.8, 45.4, 0.7), (45.4, 0.7, 44.8, 1.4), (45.4, 0.7, 46.0, 1.4)]
    T(40.0, 19.5, NAME, 0.8)
    T(40.0, 21.0, "1 lop, firmware cfg A41F1208", 0.55)
    T(13.7, 1.2, "anten ESP32 nho ra ngoai", 0.55)
    for i in range(1, 23):
        for tab, x, dx in ((J1, XL, 2.0), (J3, XR, -2.0)):
            T(x + dx, YP(i), tab[i][0], 0.5)
    T(13.7, 30.0, "U1 ESP32-S3-DevKitC-1", 0.8, 90)
    T(13.7, 67.5, "USB", 0.8)
    # GY-521
    x0, y0, x1, y1 = b.parts[1].body
    b.silk += _rect(x0, y0, x1, y1)
    for k, (name, _) in enumerate(GY_NAMES):
        T(XM + 1.9, YM(k), name, 0.5)
    T(40.6, 51.3, "U2 GY-521, chip len", 0.6)
    ax_, ay_ = CX + 2.2, CY
    b.silk += [(ax_, ay_, ax_ + 5.0, ay_), (ax_ + 5.0, ay_, ax_ + 4.0, ay_ - 0.6),
               (ax_ + 5.0, ay_, ax_ + 4.0, ay_ + 0.6),
               (ax_, ay_, ax_, ay_ - 5.0), (ax_, ay_ - 5.0, ax_ - 0.6, ay_ - 4.0),
               (ax_, ay_ - 5.0, ax_ + 0.6, ay_ - 4.0)]
    T(ax_ + 5.9, ay_, "+X", 0.6)
    T(ax_, ay_ - 5.9, "+Y", 0.6)
    T(CX, CY + 3.2, "tam board", 0.45)
    b.silk += [(CX - 0.8, CY, CX + 0.8, CY), (CX, CY - 0.8, CX, CY + 0.8)]
    for (x, y) in STANDOFF:
        b.circles.append((x, y, 2.9))
    # OLED
    b.silk += _rect(*OLED)
    for k, (n, _) in enumerate(OLED_PINS):
        T(X_OLED[k], Y_OLED - 1.8, n, 0.5)
    T(66.25, 8.0, "U3 OLED 0.96", 0.9)
    T(66.25, 9.6, "cam xoay 180: chan o mep duoi", 0.55)
    # MTF and BMP pads
    for k, n in enumerate(("TXD", "RXD", "5V", "GND")):
        T(X_MTF[k], Y_MTF + 1.9, n, 0.5)
    T(X_MTF[0] + 3.8, Y_MTF - 2.1, "MTF-01P", 0.6)
    for k, n in enumerate(("GND", "SCL", "SDA", "3V3")):
        T(X_BMP - 2.6, Y_BMP[k], n, 0.5)
    T(X_BMP + 0.4, Y_BMP[3] + 2.1, "BMP388", 0.6)
    # ESC block
    for k, (lab, _) in enumerate(ESC_ORDER):
        T(X_ESC_S[k], Y_ESC - 4.6, lab, 0.7)
        T(X_ESC_G[k], Y_ESC - 4.6, "G", 0.7)
    T(51.25, Y_ESC - 2.4, "tin hieu ESC", 0.5)
    T(66.25, Y_ESC - 2.4, "GND ESC", 0.5)
    T(58.75, 69.2, "ESC (day vao tu mep sau)", 0.55)
    # power block, LED
    T(X_PWR - 5.3, Y_PWR[0], "+", 1.0)
    T(X_PWR - 5.3, Y_PWR[1], "-", 1.0)
    T(X_PWR - 0.6, Y_PWR[0] - 3.0, "5V IN", 0.6)
    T(63.2, 61.9, "+", 0.8)
    T(63.2 + P, 61.9, "-", 0.8)
    T(64.47, 66.6, "LED", 0.5)
    for (x, y) in MOUNT:
        b.circles.append((x, y, 2.9))
    # bottom silk
    BT(AMS_X, AMS_PIN_Y - 3.15, "AMS1117", 0.6)
    for p in b.parts:
        if p.side == "bottom" and p.ref != "U4":
            q = p.pads[0]
            BT(q.x - 2.0, q.y, p.ref, 0.55)


if __name__ == "__main__":
    from pcbgen import render, drc, spacing_check
    b = build()
    render(b, "../preview/_debug.png", mode="debug", show_netnames=True)
    drc(b)
    spacing_check(b)
