"""Placement and routing of the drone carrier board v3 (2 layers, 80 x 80 mm).

Pin map: main/PIN_MAPPING.md v2.0 and drone_alt_hold_1m.ino (config 0xA41F1207).
No firmware pin changes. All coordinates in mm, top view, origin top-left,
y downwards. The drone nose is the top edge (y = 0).

Layer use:
- Bottom (B): every power line (+5V, +3V3), the four ESC lines, the MTF-01P
  UART, the LED and the SMD parts (AMS1117, capacitors, resistor).
- Top (F): ground pour, the sensor bus lines that cannot stay on the bottom
  (MPU6050 SCL, SDA, INT and the I2C1 bus to the OLED and BMP388), and one
  +5V jumper from ESP32 pin 5V (J1-21) out of the space between the header rows.
  Why each of these is on top is written next to its route below.

Rules:
- Every top-side part with a body keeps 5 mm from every other one
  (pcbgen.spacing_check). Wire solder pads and bottom SMD parts are exempt.
- Track width: SIG for signals, PWR for POWER_NETS, the same along the whole track.
- Routes use horizontal, vertical and 45-degree segments. make_all.py cuts
  every 90-degree bend into two 135-degree bends. Branches are T junctions.
- Copper keeps HOLE_KEEP from the centre of each M3 frame hole and
  STANDOFF_KEEP from the centre of each GY-521 standoff hole, on both layers.
"""
from pcbgen import Board, Part, Hole, Via, P, POWER_NETS

W, H = 80.0, 80.0
SIG, PWR = 0.8, 1.2
NAME = "DroneFC S3 v3.0"

# ---------------------------------------------------------------- frame holes
# Diamond: opposite holes 65 mm apart, centred on the board, one hole in the
# middle of each edge (F450 top plate pattern given by the user).
DIAG = 65.0
CX, CY = W / 2, H / 2
MOUNT = [(CX, CY - DIAG / 2), (CX - DIAG / 2, CY), (CX + DIAG / 2, CY), (CX, CY + DIAG / 2)]
MOUNT_DRILL = 3.2          # M3
HOLE_KEEP = 3.6            # copper >= 2.0 mm from the hole edge (M3 head is 5.5 mm)

# ---------------------------------------------------------------- ESP32-S3
# DevKitC-1 v1.1 (Espressif DXF): board 62.74 x 25.40 mm, header rows 22.86 mm
# apart and 1.27 mm inside the long edges, pin 1 is 1.40 mm from the antenna
# edge, pin 22 is 8.00 mm from the USB edge, the module antenna sticks out
# about 6.3 mm past the antenna edge. Standing upright, antenna to the nose:
# J1 (3V3/5V row) is the left row, J3 (TX/RX row) the right row.
ROW = 22.86
ESP_X0, ESP_Y0 = 1.0, 3.0            # devkit board corner (antenna end at the top)
XL = ESP_X0 + 1.27                   # J1 row  = 2.27
XR = XL + ROW                        # J3 row  = 25.13
ESP_BODY = (ESP_X0, ESP_Y0, ESP_X0 + 25.40, ESP_Y0 + 62.74)


def YP(i):
    return ESP_Y0 + 1.40 + (i - 1) * P


J1 = {1: ("3V3", None), 2: ("3V3", None), 3: ("RST", None), 4: ("4", None),
      5: ("5", None), 6: ("6", None), 7: ("7", None), 8: ("15", None),
      9: ("16", None), 10: ("17", None), 11: ("18", None), 12: ("8", None),
      13: ("3", None), 14: ("46", None), 15: ("9", None), 16: ("10", None),
      17: ("11", "ESC_M1"), 18: ("12", "ESC_M4"), 19: ("13", "ESC_M2"),
      20: ("14", "ESC_M3"), 21: ("5V", "+5V"), 22: ("G", "GND")}
J3 = {1: ("G", "GND"), 2: ("TX", None), 3: ("RX", None), 4: ("1", "MTF_TX"),
      5: ("2", "MTF_RX"), 6: ("42", "IMU_INT"), 7: ("41", "IMU_SDA"),
      8: ("40", "IMU_SCL"), 9: ("39", None), 10: ("38", None), 11: ("37", None),
      12: ("36", None), 13: ("35", None), 14: ("0", None), 15: ("45", None),
      16: ("48", None), 17: ("47", "I2C1_SCL"), 18: ("21", "I2C1_SDA"),
      19: ("20", None), 20: ("19", None), 21: ("G", "GND"), 22: ("G", "GND")}

# ---------------------------------------------------------------- GY-521 (MPU6050)
# Size and holes from the Fritzing part MPU6050_GY521 in main/drone.fzz:
# board 15.56 x 20.26 mm, 8 pins 1.27 mm inside one long edge, two 3.0 mm holes
# 12.42 mm from the pin row and 8.18 mm either side of the middle of the row.
# Chip side up, header on the LEFT edge: VCC at the top, INT at the bottom, +X
# arrow to the right, +Y arrow to the top = drone nose (MPU_MOUNT_Y_FORWARD 1).
# The module is centred on the board, so the MPU6050 sits on the frame centre.
GY_W, GY_H = 15.56, 20.26
GY_PIN_IN = 1.27
GY_X0 = CX - GY_W / 2                  # 32.22
GY_Y0 = CY - GY_H / 2                  # 29.87
XM = GY_X0 + GY_PIN_IN                 # 33.49, pin column
GY_NAMES = [("VCC", "+5V"), ("GND", "GND"), ("SCL", "IMU_SCL"), ("SDA", "IMU_SDA"),
            ("XDA", None), ("XCL", None), ("AD0", None), ("INT", "IMU_INT")]


def YM(k):
    return CY + (k - 3.5) * P


GY_HOLE_DX, GY_HOLE_DY = 12.42, 8.18
STANDOFF = [(XM + GY_HOLE_DX, CY - GY_HOLE_DY), (XM + GY_HOLE_DX, CY + GY_HOLE_DY)]
STANDOFF_DRILL = 2.7       # M2.5 screw through the 3.0 mm module hole
STANDOFF_KEEP = 3.4        # M2.5 hex spacer 5 mm across flats, nut on the bottom

# ---------------------------------------------------------------- OLED 0.96 inch
# 27.3 x 27.8 mm, header on the top edge, 1.45 mm inside, VCC GND SCL SDA.
OLED = (52.6, 0.4, 52.6 + 27.3, 0.4 + 27.8)
Y_OLED = OLED[1] + 1.45
X_OLED = [(OLED[0] + OLED[2]) / 2 + (k - 1.5) * P for k in range(4)]

# ---------------------------------------------------------------- wire pads
# MTF-01P: column right of J3, top to bottom TXD RXD VCC GND (cable wires 4 3 2 1).
X_MTF = 31.6
Y_MTF = [YP(4), YP(5), YP(6), YP(7)]
# BMP388: row on the I2C1 lines, left to right SCL SDA VCC GND (cable wires 4 3 2 1).
Y_BMP = 31.0
X_BMP = [64.5, 64.5 + P, 64.5 + 2 * P, 64.5 + 3 * P]

# ---------------------------------------------------------------- 3.5 mm terminal blocks
DOM_P = 3.5
DOM_D, DOM_DRILL = 2.4, 1.3
# ESC: four 2-pin blocks side by side, S and G per motor, wire entry to the rear edge.
Y_ESC = 75.4
X_ESC0 = 47.75
ESC_ORDER = [("M3", "ESC_M3"), ("M2", "ESC_M2"), ("M4", "ESC_M4"), ("M1", "ESC_M1")]
X_ESC_S = [X_ESC0 + 2 * k * DOM_P for k in range(4)]      # 47.75 54.75 61.75 68.75
# Power: one 2-pin block on the right edge, wire entry to the right.
X_PWR = 76.4
Y_PWR = [54.75, 58.25]      # GND, +5V

# ---------------------------------------------------------------- routing levels
Y_5V = 59.8                 # +5V main line, bottom
X_5V = 28.8                 # +5V riser between J3 and the GY-521, bottom
ESC_LEVEL = [61.3, 62.5, 63.7, 64.9]     # M1 M4 M2 M3 eastbound, bottom
ESC_DROP = [11.0, 9.8, 8.6, 7.4]         # M1 M4 M2 M3 leave the header rows here
Y_3V3 = 51.45


def build():
    b = Board(W, H, NAME)
    top_parts(b)
    bottom_parts(b)
    for k, (x, y) in enumerate(MOUNT):
        b.holes.append(Hole(x, y, MOUNT_DRILL, "mount", f"H{k + 1}", HOLE_KEEP))
    for k, (x, y) in enumerate(STANDOFF):
        b.holes.append(Hole(x, y, STANDOFF_DRILL, "standoff", f"H{k + 5}", STANDOFF_KEEP))
    # antenna: no copper on either layer, no pour near it
    b.keepouts.append((0.0, 0.0, ESP_BODY[2] + 1.0, ESP_Y0 + 0.4, "antenna"))
    b.pour_keepouts.append((0.0, 0.0, ESP_BODY[2] + 0.6, ESP_Y0 + 0.6, "antenna"))
    route(b)
    silkscreen(b)
    return b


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
        u1.silk += [(x - 1.27, y0, x + 1.27, y0), (x + 1.27, y0, x + 1.27, y1),
                    (x + 1.27, y1, x - 1.27, y1), (x - 1.27, y1, x - 1.27, y0)]
    u1.body = ESP_BODY
    b.part(u1)

    # ---------------- U2 GY-521 ----------------
    u2 = Part("U2", "GY-521 MPU6050", "GY521_1x8", XM, YM(0),
              desc="GY-521 cam rao cai 1x8, hang chan ben trai, chip huong len, VCC o tren")
    for k, (name, net) in enumerate(GY_NAMES):
        u2.add_pad(k + 1, name, XM, YM(k), net)
    u2.body = (GY_X0, GY_Y0, GY_X0 + GY_W, GY_Y0 + GY_H)
    b.part(u2)

    # ---------------- U3 OLED ----------------
    u3 = Part("U3", "OLED SSD1306 0.96", "OLED_1x4", X_OLED[0], Y_OLED,
              desc="OLED 0.96 inch I2C, rao cai 1x4, hang chan o mep tren")
    for k, (name, net) in enumerate([("VCC", "+3V3"), ("GND", "GND"),
                                     ("SCL", "I2C1_SCL"), ("SDA", "I2C1_SDA")]):
        u3.add_pad(k + 1, name, X_OLED[k], Y_OLED, net)
    u3.body = OLED
    b.part(u3)

    # ---------------- J3 MTF-01P wire pads ----------------
    j3 = Part("J3", "MTF-01P", "WIRE_1x4", X_MTF, Y_MTF[0],
              desc="Lo han day toi MicoAir MTF-01P (UART1)")
    for k, (name, net) in enumerate([("TXD", "MTF_TX"), ("RXD", "MTF_RX"),
                                     ("5V", "+5V"), ("GND", "GND")]):
        j3.add_pad(k + 1, name, X_MTF, Y_MTF[k], net, d=2.0)
    b.part(j3)

    # ---------------- J4 BMP388 wire pads ----------------
    j4 = Part("J4", "BMP388", "WIRE_1x4", X_BMP[0], Y_BMP,
              desc="Lo han day toi BMP388/BMP390 (I2C1)")
    for k, (name, net) in enumerate([("SCL", "I2C1_SCL"), ("SDA", "I2C1_SDA"),
                                     ("3V3", "+3V3"), ("GND", "GND")]):
        j4.add_pad(k + 1, name, X_BMP[k], Y_BMP, net, d=2.0)
    b.part(j4)

    # ---------------- J2 ESC terminal blocks (4 x 2 pin, 3.5 mm) ----------------
    j2 = Part("J2", "Domino 3.5 mm 4 x 2P", "TB350_8", X_ESC_S[0], Y_ESC,
              desc="4 domino 2 chan 3.5 mm ghep lien: S va G cho M3 M2 M4 M1")
    for k, (lab, net) in enumerate(ESC_ORDER):
        x = X_ESC_S[k]
        j2.add_pad(2 * k + 1, f"{lab}_S", x, Y_ESC, net, d=DOM_D, drill=DOM_DRILL)
        j2.add_pad(2 * k + 2, f"{lab}_G", x + DOM_P, Y_ESC, "GND", d=DOM_D, drill=DOM_DRILL)
    x0, x1 = X_ESC_S[0] - DOM_P / 2, X_ESC_S[3] + DOM_P * 1.5
    y0, y1 = Y_ESC - 3.6, Y_ESC + 4.0
    j2.outline = (x0, y0, x1, y1)
    j2.silk += _rect(x0, y0, x1, y1)
    for k in range(1, 4):
        xs = x0 + 2 * k * DOM_P
        j2.silk.append((xs, y0, xs, y1))
    b.part(j2)

    # ---------------- J1 power terminal block (2 pin, 3.5 mm) ----------------
    j1 = Part("J1", "Domino 3.5 mm 2P", "TB350_2", X_PWR, Y_PWR[0],
              desc="Nguon 5 V vao (tu mach ha ap / UBEC)")
    j1.add_pad(1, "GND", X_PWR, Y_PWR[0], "GND", d=DOM_D, drill=DOM_DRILL)
    j1.add_pad(2, "+5V", X_PWR, Y_PWR[1], "+5V", d=DOM_D, drill=DOM_DRILL)
    x0, x1 = X_PWR - 3.8, W
    y0, y1 = Y_PWR[0] - DOM_P / 2, Y_PWR[1] + DOM_P / 2
    j1.outline = (x0, y0, x1, y1)
    j1.silk += _rect(x0, y0, x1 - 0.2, y1)
    b.part(j1)

    # ---------------- D1 power LED, 3 mm through hole ----------------
    d1 = Part("D1", "LED 3 mm", "LED3MM", 62.5, 55.5, desc="LED bao nguon 5 V")
    d1.add_pad(1, "A", 62.5, 55.5, "LED_A", d=1.8, drill=0.9)
    d1.add_pad(2, "K", 62.5 + P, 55.5, "GND", d=1.8, drill=0.9)
    cx = 62.5 + P / 2
    d1.outline = (cx - 1.8, 55.5 - 1.8, cx + 1.8, 55.5 + 1.8)
    d1.circles.append((cx, 55.5, 1.7))
    b.part(d1)


def _rect(x0, y0, x1, y1):
    return [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]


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
    # AMS1117-3.3 in SOT-223 on the bottom, tab towards the nose. Seen from the
    # top the pins read 3 (VIN), 2 (VOUT), 1 (GND) left to right.
    ax, ay = 50.0, 54.6
    u4 = Part("U4", "AMS1117-3.3", "SOT223", ax, ay, desc="On ap 3.3 V cho OLED va BMP388",
              side="bottom")
    u4.add_pad(3, "VIN", ax - 2.3, ay + 3.15, "+5V", d=0, drill=0, w=1.5, h=2.0)
    u4.add_pad(2, "VOUT", ax, ay + 3.15, "+3V3", d=0, drill=0, w=1.5, h=2.0)
    u4.add_pad(1, "GND", ax + 2.3, ay + 3.15, "GND", d=0, drill=0, w=1.5, h=2.0)
    u4.add_pad(4, "TAB", ax, ay - 3.15, "+3V3", d=0, drill=0, w=3.8, h=2.0)
    u4.silk += _rect(ax - 3.3, ay - 1.8, ax + 3.3, ay + 1.8)
    b.part(u4)
    # C2 input 10 uF, C3 output 22 uF (AMS1117 needs >= 22 uF out for stability)
    b.part(_smd2("C2", "10uF 16V 1206", 45.0, Y_5V, ("+5V", "GND"), True,
                 "Tu vao AMS1117", sep=-3.0))
    b.part(_smd2("C3", "22uF 10V 1206", 54.0, Y_3V3, ("+3V3", "GND"), True,
                 "Tu ra AMS1117", sep=-3.0))
    # C1 bulk at the 5 V input, C4 at the ESP32 5V pin
    b.part(_smd2("C1", "22uF 10V 1206", 70.5, Y_5V, ("+5V", "GND"), True,
                 "Tu loc nguon 5 V vao", sep=-3.0))
    b.part(_smd2("C4", "22uF 10V 1206", 5.5, YP(21), ("+5V", "GND"), True,
                 "Tu loc canh chan 5V cua ESP32", sep=P, w=1.3, h=1.8))
    # R1 LED resistor
    b.part(_smd2("R1", "1k 1206", 56.3, 55.5, ("+5V", "LED_A"), False,
                 "Dien tro LED bao nguon", sep=3.2))


def route(b):
    def t(net, layer, *pts):
        b.t(net, PWR if net in POWER_NETS else SIG, layer, *pts)

    def via(x, y, net):
        b.vias.append(Via(x, y, net))

    # ===== ESC lines, bottom =====
    # J1-17..20 leave the left header row into the space between the rows, run
    # down past pin 22 and then east above the rear hole to the S pins.
    for k, pin in enumerate((17, 18, 19, 20)):
        net = J1[pin][1]
        xs = X_ESC_S[[n for _, n in ESC_ORDER].index(net)]
        t(net, "B", (XL, YP(pin)), (ESC_DROP[k], YP(pin)), (ESC_DROP[k], ESC_LEVEL[k]),
          (xs, ESC_LEVEL[k]), (xs, Y_ESC))

    # ===== +5V =====
    # J1-21 sits inside the ESC bundle (pins 17..20 above it, 22 below), so it
    # cannot reach the rest of +5V on the bottom without crossing the ESC lines.
    # It leaves on the TOP layer, runs under the devkit and drops through via V1.
    t("+5V", "F", (XL, YP(21)), (4.4, YP(21)), (4.4, Y_5V), (X_5V, Y_5V))
    via(X_5V, Y_5V, "+5V")
    # bottom: riser between J3 and the GY-521 to GY-521 VCC and MTF 5V
    t("+5V", "B", (X_5V, Y_5V), (X_5V, Y_MTF[2]), (X_MTF, Y_MTF[2]))
    t("+5V", "B", (X_5V, YM(0)), (XM, YM(0)))
    # main line east to the power block, with T branches to C2, AMS1117, R1, C1
    t("+5V", "B", (X_5V, Y_5V), (X_PWR - 1.55, Y_5V), (X_PWR, Y_PWR[1]))
    t("+5V", "B", (47.7, Y_5V), (47.7, 57.75))                  # AMS1117 VIN
    t("+5V", "B", (56.3, Y_5V), (56.3, 55.5))                    # R1
    # C4 at ESP32 5V, bottom
    t("+5V", "B", (XL, YP(21)), (5.5, YP(21)))
    t("GND", "B", (XL, YP(22)), (5.5, YP(22)))

    # ===== AMS1117 and +3V3, bottom =====
    t("+3V3", "B", (50.0, 57.75), (50.0, 51.45))                 # VOUT pin to tab
    t("GND", "B", (52.3, 57.75), (53.85, 56.2))
    via(53.85, 56.2, "GND")
    t("GND", "B", (45.0, Y_5V - 3.0), (45.0, 55.0))              # C2 -
    via(45.0, 55.0, "GND")
    t("GND", "B", (54.0, Y_3V3 - 3.0), (54.0, 46.4))             # C3 -
    via(54.0, 46.4, "GND")
    t("GND", "B", (70.5, Y_5V - 3.0), (70.5, 54.7))              # C1 -
    via(70.5, 54.7, "GND")
    # 3V3: tab east, up left of the right frame hole, to BMP 3V3, on to OLED VCC
    t("+3V3", "B", (50.0, Y_3V3), (65.8, Y_3V3), (65.8, 36.5), (X_BMP[2], 32.72),
      (X_BMP[2], Y_BMP))
    t("+3V3", "B", (X_BMP[2], Y_BMP), (X_BMP[2], 5.6), (X_OLED[0], 5.6), (X_OLED[0], Y_OLED))
    # LED
    t("LED_A", "B", (59.5, 55.5), (62.5, 55.5))

    # ===== MTF-01P UART, bottom, straight across =====
    t("MTF_TX", "B", (XR, YP(4)), (X_MTF, Y_MTF[0]))
    t("MTF_RX", "B", (XR, YP(5)), (X_MTF, Y_MTF[1]))

    # ===== GY-521 GND: bottom stub to a via under the module =====
    # The pins of the GY-521 header leave no room for the top pour between them,
    # so GND reaches its pad from the bottom.
    t("GND", "B", (XM, YM(1)), (39.4, YM(1)))
    via(39.4, YM(1), "GND")

    # ===== MPU6050 bus, TOP =====
    # J3 gives INT, SDA, SCL top to bottom; the GY-521 header gives SCL, SDA, INT
    # top to bottom. The order is reversed, so the three lines go over the top
    # of the GY-521 header and enter the pins from the right. On the bottom they
    # would cross the +5V riser that feeds GY-521 VCC and MTF 5V.
    t("IMU_SCL", "F", (XR, YP(8)), (26.9, YP(8)), (26.9, 24.9), (35.3, 24.9), (35.3, YM(2)),
      (XM, YM(2)))
    t("IMU_SDA", "F", (XR, YP(7)), (28.15, YP(7)), (28.15, 23.65), (36.55, 23.65), (36.55, YM(3)),
      (XM, YM(3)))
    t("IMU_INT", "F", (XR, YP(6)), (29.4, YP(6)), (29.4, 22.4), (37.8, 22.4), (37.8, YM(7)),
      (XM, YM(7)))

    # ===== I2C1 to BMP388 and OLED, TOP =====
    # On the bottom this bus would cross the +5V riser and the +5V main line.
    t("I2C1_SCL", "F", (XR, YP(17)), (28.3, YP(17)), (28.3, 52.1), (X_BMP[0], 52.1),
      (X_BMP[0], Y_BMP))
    t("I2C1_SCL", "F", (X_BMP[0], Y_BMP), (X_BMP[0], 8.8), (X_OLED[2], 8.8 - (X_OLED[2] - X_BMP[0])),
      (X_OLED[2], Y_OLED))
    t("I2C1_SDA", "F", (XR, YP(18)), (27.1, YP(18)), (27.1, 53.3), (X_BMP[1], 53.3),
      (X_BMP[1], Y_BMP))
    t("I2C1_SDA", "F", (X_BMP[1], Y_BMP), (X_BMP[1], 10.0),
      (X_OLED[3], 10.0 - (X_OLED[3] - X_BMP[1])), (X_OLED[3], Y_OLED))

    # ===== ground bridge between the pour above and below the I2C1 lines =====
    via(41.6, 46.8, "GND")
    via(41.6, 56.0, "GND")
    t("GND", "B", (41.6, 46.8), (41.6, 56.0))


def silkscreen(b):
    def T(x, y, s, size=0.8, rot=0):
        b.texts.append((x, y, s, size, rot))

    def BT(x, y, s, size=0.8, rot=0):
        b.btexts.append((x, y, s, size, rot))

    # nose arrow and title
    T(40.0, 1.6, "MUI DRONE", 1.0)
    b.silk += [(34.6, 2.8, 34.6, 0.7), (34.6, 0.7, 34.0, 1.4), (34.6, 0.7, 35.2, 1.4),
               (45.4, 2.8, 45.4, 0.7), (45.4, 0.7, 44.8, 1.4), (45.4, 0.7, 46.0, 1.4)]
    T(40.0, 13.0, NAME, 0.9)
    T(40.0, 14.6, "80 x 80 mm, 2 lop", 0.6)
    # ESP32
    T(13.7, 1.2, "anten ESP32 nho ra ngoai", 0.55)
    for i in range(1, 23):
        for tab, x, dx in ((J1, XL, 2.0), (J3, XR, -2.0)):
            name = tab[i][0]
            T(x + dx, YP(i), name, 0.5)
    T(13.7, 30.0, "U1 ESP32-S3-DevKitC-1", 0.8, 90)
    T(13.7, 67.5, "USB", 0.8)
    T(13.7, 69.0, "(cam USB khong vuong domino)", 0.5)
    # GY-521
    x0, y0, x1, y1 = b.parts[1].body
    b.silk += _rect(x0, y0, x1, y1)
    for k, (name, _) in enumerate(GY_NAMES):
        T(XM + 1.9, YM(k), name, 0.5)
    T(40.6, 27.0, "U2 GY-521, chip len", 0.6)
    # axis arrows at the module centre
    ax, ay = CX + 2.2, CY
    b.silk += [(ax, ay, ax + 5.0, ay), (ax + 5.0, ay, ax + 4.0, ay - 0.6),
               (ax + 5.0, ay, ax + 4.0, ay + 0.6),
               (ax, ay, ax, ay - 5.0), (ax, ay - 5.0, ax - 0.6, ay - 4.0),
               (ax, ay - 5.0, ax + 0.6, ay - 4.0)]
    T(ax + 5.9, ay, "+X", 0.6)
    T(ax, ay - 5.9, "+Y", 0.6)
    T(CX, CY + 3.2, "tam board", 0.45)
    b.silk += [(CX - 0.8, CY, CX + 0.8, CY), (CX, CY - 0.8, CX, CY + 0.8)]
    for (x, y) in STANDOFF:
        b.circles.append((x, y, 2.9))
    # OLED
    b.silk += _rect(*OLED)
    for k, n in enumerate(("VCC", "GND", "SCL", "SDA")):
        T(X_OLED[k], Y_OLED + 1.8, n, 0.5)
    T(66.25, 14.0, "U3 OLED 0.96", 0.9)
    T(66.25, 15.6, "chan o mep tren", 0.55)
    # MTF and BMP pads
    for k, n in enumerate(("TXD", "RXD", "5V", "GND")):
        T(X_MTF + 2.6, Y_MTF[k], n, 0.5)
    T(X_MTF + 0.4, Y_MTF[0] - 2.2, "MTF-01P", 0.6)
    for k, n in enumerate(("SCL", "SDA", "3V3", "GND")):
        T(X_BMP[k], Y_BMP + 1.9, n, 0.5)
    T(X_BMP[0] + 3.8, Y_BMP - 1.9, "BMP388", 0.6)
    # ESC block
    for k, (lab, _) in enumerate(ESC_ORDER):
        T(X_ESC_S[k] + DOM_P / 2, Y_ESC - 4.6, lab, 0.7)
        T(X_ESC_S[k], Y_ESC - 2.4, "S", 0.5)
        T(X_ESC_S[k] + DOM_P, Y_ESC - 2.4, "G", 0.5)
    T(60.0, 69.4, "ESC (day vao tu mep sau)", 0.55)
    # power block, LED
    T(X_PWR - 5.3, Y_PWR[0], "-", 1.0)
    T(X_PWR - 5.3, Y_PWR[1], "+", 1.0)
    T(X_PWR - 0.6, Y_PWR[0] - 3.0, "5V IN", 0.6)
    T(62.5, 53.0, "+", 0.8)
    T(62.5 + P, 53.0, "-", 0.8)
    T(63.77, 58.6, "LED", 0.5)
    # frame holes: screw head outline
    for (x, y) in MOUNT:
        b.circles.append((x, y, 2.9))
    # bottom silk
    BT(50.0, 54.6, "AMS1117", 0.6)
    BT(50.0, 50.0, "U4", 0.6)
    for p in b.parts:
        if p.side == "bottom" and p.ref != "U4":
            q = p.pads[0]
            BT(q.x + (2.2 if p.ref != "R1" else 1.6), q.y + (-1.5 if p.ref != "R1" else -1.7),
               p.ref, 0.55)


if __name__ == "__main__":
    from pcbgen import render, drc, spacing_check, make_pour
    b = build()
    make_pour(b)
    render(b, "../preview/_debug.png", mode="debug", show_netnames=True)
    drc(b)
    spacing_check(b)
