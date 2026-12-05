"""Placement and routing of the drone carrier board v2 (single layer, bottom copper).

Main board: ESP32-S3-DevKitC-1, 44 pins. Pin map source: main/PIN_MAPPING.md and
drone_alt_hold_1m/drone_alt_hold_1m.ino (config 0xA41F1207).
All coordinates in mm, top view, origin top-left, y downwards.

Rules used here:
- Every top-side part (module body or header box) keeps 5 mm from every other
  one (pcbgen.spacing_check). SMD parts sit on the copper side and are exempt.
- The ESP32-S3 sockets are cut into segments. Header positions without a socket
  get no hole, so bottom copper runs freely under them.
- No wire links. Every net is routed on the bottom copper.
- One width per net class, the same along the whole track: SIG for signals, PWR
  for POWER_NETS. Where two lines do not fit, the route moves; it never narrows.
- Routes are drawn with horizontal, vertical and 45-degree segments. make_all.py
  cuts every 90-degree bend into two 135-degree bends (chamfer_tracks). Branches
  are plain T junctions, so no copper angle is under 90 degrees.

Everything below is placed in a layout frame of W x H. build() then moves the
whole board down by SHIFT_Y, so the GND line over the 5 V switch keeps 0.6 mm to
the top edge. The finished board is W x BOARD_H.
"""
from pcbgen import Board, Part, Hole, header, P, POWER_NETS, translate

W, H = 60.0, 70.5
SHIFT_Y = 0.7
BOARD_H = H + SHIFT_Y
SIG, PWR = 0.8, 1.2
NAME = "DroneFC S3 carrier v2.0"

# ---------------------------------------------------------------- ESP32-S3
# DevKitC-1 v1.1 drawing (Espressif DXF_ESP32-S3-DevKitC-1_V1.1_20220429):
# board 62.74 x 25.40 mm, header rows 22.86 mm apart (1.27 mm from each long
# edge), pin 22 is 8.00 mm from the USB edge, pin 1 is 1.40 mm from the other
# edge, the module antenna sticks out about 6.3 mm past that edge.
# The board is turned so the USB end points left and the antenna right.
# J1 (3V3/5V row) becomes the top row, J3 (TX/RX row) the bottom row.
ROW = 22.86
YT = 12.88            # J1 row
YB = YT + ROW         # J3 row = 35.74
X_PIN1 = 58.54


def XI(i):
    return X_PIN1 - (i - 1) * P


J1 = {1: ("3V3", None), 2: ("3V3", None), 3: ("RST", None), 4: ("4", None),
      5: ("5", None), 6: ("6", None), 7: ("7", None), 8: ("15", None),
      9: ("16", None), 10: ("17", None), 11: ("18", None), 12: ("8", None),
      13: ("3", None), 14: ("46", None), 15: ("9", None), 16: ("10", None),
      17: ("11", "ESC_M1"), 18: ("12", "ESC_M4"), 19: ("13", "ESC_M2"),
      20: ("14", "ESC_M3"), 21: ("5V", "+5V"), 22: ("G", "GND")}
J3 = {1: ("G", None), 2: ("TX", None), 3: ("RX", None), 4: ("1", "MTF_TX"),
      5: ("2", "MTF_RX"), 6: ("42", "IMU_INT"), 7: ("41", "IMU_SDA"),
      8: ("40", "IMU_SCL"), 9: ("39", None), 10: ("38", None), 11: ("37", None),
      12: ("36", None), 13: ("35", None), 14: ("0", None), 15: ("45", None),
      16: ("48", None), 17: ("47", "I2C1_SCL"), 18: ("21", "I2C1_SDA"),
      19: ("20", None), 20: ("19", None), 21: ("G", None), 22: ("G", None)}
# Socket segments (female header pieces). Positions outside them get no hole.
J1_SOCKETS = [(1, 3), (17, 22)]
J3_SOCKETS = [(4, 8), (17, 18)]
ESP_BODY = (XI(22) - 8.00, YT - 1.27, XI(1) + 1.40, YB + 1.27)

# ---------------------------------------------------------------- top strip
TA, TB = 2.8, 5.34    # upper and lower header row
X_SW3V3, X_3V3IN = 2.77, 10.31
X_ESC = [17.85, 20.39, 22.93, 25.47]          # signal pins M3 M2 M4 M1
X_SW5V, X_5VIN, X_LED = 33.01, 40.55, 48.09
Y_BUS = 0.5           # GND line over the 5 V switch J2 (1.2 mm after SHIFT_Y)
X_GND_DOWN = 51.5     # GND drops into the channel here
X_LEFT = 1.2          # +3V3 down the left edge
X_RIGHT = 58.5        # GND down the right edge

# ---------------------------------------------------------------- bottom region
MOD_TOP = ESP_BODY[3] + 5.0                   # 42.01
PIN_IN = 1.45                                 # header pin row inside the module edge
Y_MOD = MOD_TOP + PIN_IN                      # 43.46, OLED and GY-521 pin row
# OLED 0.96 inch: 27.3 x 27.8 mm, header on the top edge, VCC GND SCL SDA
OLED_X0 = 1.0
OLED_W, OLED_H = 27.3, 27.8
OLED_PINS = [OLED_X0 + OLED_W / 2 + (k - 1.5) * P for k in range(4)]   # 10.84 .. 18.46
# GY-521: 21.2 x 16.4 mm. Fritzing part MPU6050_GY521 (main/drone.fzz), chip side
# up, header on the left edge: VCC at the top, INT at the bottom, +X arrow right,
# +Y arrow up. Turned 90 degrees counter-clockwise the header lies on the BOTTOM
# edge reading VCC GND SCL SDA XDA XCL AD0 INT left to right, chip +X points to
# the board top and chip +Y to the board left (USB end).
GY_PINS = [XI(10 - k) for k in range(8)]      # 35.68 (VCC) .. 53.46 (INT)
GY_W, GY_H = 21.2, 16.4
GY_X0 = (GY_PINS[0] + GY_PINS[7]) / 2 - GY_W / 2
Y_GY = MOD_TOP + GY_H - PIN_IN                # 56.96, GY-521 pin row
# Cable headers under the GY-521. 1.5 mm more than the 5 mm minimum, so the +5V
# line and three OLED-BARO lines fit between the GY-521 pins and this row.
Y_LOW = MOD_TOP + GY_H + 5.0 + 1.27 + 1.5     # 66.18
Y_5V = 59.06                                  # +5V from GY-521 VCC to MTF 5V
X_BARO = [34.57, 37.11, 39.65, 42.19]         # 3V3 GND SCL SDA
X_MTF = [49.73, 52.27, 54.81, 57.35]          # 5V TX RX GND (MTF01P pin names)

MOUNT = [(22.2, 23.0), (47.2, 23.0), (22.2, 48.0), (47.2, 48.0)]


def build():
    b = Board(W, BOARD_H, NAME)

    # ---------------- U1 ESP32-S3-DevKitC-1 ----------------
    u1 = Part("U1", "ESP32-S3-DevKitC-1", "ESP32S3_DEVKITC1_SEG", 0, 0,
              desc="ESP32-S3-DevKitC-1 44 chan, cam vao 4 doan rao cai")
    for tag, tab, y, segs in (("J1-", J1, YT, J1_SOCKETS), ("J3-", J3, YB, J3_SOCKETS)):
        for a, c in segs:
            for i in range(a, c + 1):
                name, net = tab[i]
                u1.add_pad(f"{tag}{i}", name if not name.isdigit() else f"IO{name}",
                           XI(i), y, net, d=1.8)
        for a, c in segs:   # socket outlines
            x0, x1 = XI(c) - 1.27, XI(a) + 1.27
            u1.silk += [(x0, y - 1.27, x1, y - 1.27), (x1, y - 1.27, x1, y + 1.27),
                        (x1, y + 1.27, x0, y + 1.27), (x0, y + 1.27, x0, y - 1.27)]
    u1.body = ESP_BODY
    u1.body_label = (30.0, 24.0, "U1 ESP32-S3-DevKitC-1 (USB ben trai)")
    # pin names of the used socket positions
    for tab, y, segs, dy in ((J1, YT, J1_SOCKETS, 2.45), (J3, YB, J3_SOCKETS, -2.45)):
        for a, c in segs:
            for i in range(a, c + 1):
                u1.texts.append((XI(i), y + dy, tab[i][0], 0.7, 90))
    # module outline on the board (USB end overhangs the left edge)
    x0, y0, x1, y1 = ESP_BODY
    u1.silk += [(0.3, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, 0.3, y1)]
    b.part(u1)

    # ---------------- top strip: 3.3 V input and switch ----------------
    j6 = header("J6", "SW 3V3", X_SW3V3, TA, [("3V3_IN", "3V3_IN"), ("+3V3", "+3V3")],
                dx=0, dy=P, desc="Cong tac cuc 2: 3V3_IN -> +3V3")
    j5 = header("J5", "3V3 IN", X_3V3IN, TA, [("GND", "GND"), ("3V3_IN", "3V3_IN")],
                dx=0, dy=P, desc="Nguon 3.3 V vao")
    b.part(j6)
    b.part(j5)

    # ---------------- top strip: ESC 2x4 ----------------
    esc = Part("J8", "ESC 2x4", "HDR2x4", X_ESC[0], TB, desc="Day tin hieu ESC M1..M4")
    for k, (x, net, lab) in enumerate(zip(X_ESC, ("ESC_M3", "ESC_M2", "ESC_M4", "ESC_M1"),
                                          ("M3", "M2", "M4", "M1"))):
        esc.add_pad(2 * k + 1, f"{lab}_SIG", x, TB, net)
        esc.add_pad(2 * k + 2, f"{lab}_GND", x, TA, "GND")
    xa, xb, ya, yb = X_ESC[0] - 1.27, X_ESC[3] + 1.27, TA - 1.27, TB + 1.27
    esc.silk += [(xa, ya, xb, ya), (xb, ya, xb, yb), (xb, yb, xa, yb), (xa, yb, xa, ya)]
    esc.outline = (xa, ya, xb, yb)
    b.part(esc)

    # ---------------- top strip: 5 V input, switch, LED ----------------
    j2 = header("J2", "SW 5V", X_SW5V, TA, [("5V_IN", "5V_IN"), ("+5V", "+5V")],
                dx=0, dy=P, desc="Cong tac cuc 1: 5V_IN -> +5V")
    j1 = header("J1", "5V IN", X_5VIN, TA, [("GND", "GND"), ("5V_IN", "5V_IN")],
                dx=0, dy=P, desc="Nguon 5 V vao (tu mach ha ap)")
    j7 = header("J7", "LED", X_LED, TA, [("K", "GND"), ("A", "LED_A")],
                dx=0, dy=P, desc="Den LED bao nguon 5 V")
    b.part(j2)
    b.part(j1)
    b.part(j7)
    r2 = Part("R2", "1k 1206", "R1206", 46.75, 8.6, desc="Dien tro han che dong LED")
    r2.add_pad(1, "1", 45.4, 8.6, "+5V", d=1.4, drill=0)
    r2.add_pad(2, "2", X_LED, 8.6, "LED_A", d=1.4, drill=0)
    r2.side = "bottom"
    b.part(r2)

    # ---------------- bottom region: OLED ----------------
    oled = Part("U3", "OLED SSD1306 0.96", "HDR1x4_OLED", OLED_PINS[0], Y_MOD,
                desc="OLED 0.96 inch I2C, cam truc tiep, hang chan o mep tren")
    for k, (name, net) in enumerate([("VCC", "+3V3"), ("GND", "GND"),
                                     ("SCL", "I2C1_SCL"), ("SDA", "I2C1_SDA")]):
        oled.add_pad(k + 1, name, OLED_PINS[k], Y_MOD, net)
    oled.body = (OLED_X0, MOD_TOP, OLED_X0 + OLED_W, MOD_TOP + OLED_H)
    oled.body_label = (OLED_X0 + OLED_W / 2, 56.0, "U3 OLED 0.96")
    b.part(oled)

    # ---------------- bottom region: GY-521 ----------------
    imu = Part("U2", "GY-521 MPU6050", "HDR1x8_GY521", GY_PINS[0], Y_GY,
               desc="GY-521 cam truc tiep, hang chan o mep duoi, chip huong len")
    for k, (name, net) in enumerate([("VCC", "+5V"), ("GND", "GND"), ("SCL", "IMU_SCL"),
                                     ("SDA", "IMU_SDA"), ("XDA", None), ("XCL", None),
                                     ("AD0", None), ("INT", "IMU_INT")]):
        imu.add_pad(k + 1, name, GY_PINS[k], Y_GY, net)
    imu.body = (GY_X0, MOD_TOP, GY_X0 + GY_W, MOD_TOP + GY_H)
    imu.body_label = (GY_X0 + GY_W / 2, 52.0, "U2 GY-521")
    b.part(imu)

    # ---------------- cable headers ----------------
    baro = header("J10", "BARO", X_BARO[0], Y_LOW,
                  [("3V3", "+3V3"), ("GND", "GND"), ("SCL", "I2C1_SCL"), ("SDA", "I2C1_SDA")],
                  desc="Cap toi BMP388 dat tren xop")
    mtf = header("J9", "MTF-01P", X_MTF[0], Y_LOW,
                 [("5V", "+5V"), ("TX", "MTF_TX"), ("RX", "MTF_RX"), ("GND", "GND")],
                 desc="Cap toi MicoAir MTF-01P (UART1)")
    b.part(baro)
    b.part(mtf)

    # ---------------- SMD bulk capacitors (copper side) ----------------
    c1 = Part("C1", "22uF 10V 1206", "C1206", (XI(21) + XI(22)) / 2, 18.0,
              desc="Tu loc 5 V canh chan 5V cua ESP32")
    c1.add_pad(1, "+", XI(21), 18.0, "+5V", d=1.4, drill=0)
    c1.add_pad(2, "-", XI(22), 18.0, "GND", d=1.4, drill=0)
    c1.side = "bottom"
    b.part(c1)
    c2 = Part("C2", "22uF 10V 1206", "C1206", 12.11, 52.0, desc="Tu loc 3.3 V duoi OLED")
    c2.add_pad(1, "+", OLED_PINS[0], 52.0, "+3V3", d=1.4, drill=0)
    c2.add_pad(2, "-", OLED_PINS[1], 52.0, "GND", d=1.4, drill=0)
    c2.side = "bottom"
    b.part(c2)

    # ---------------- mounting holes ----------------
    for k, (x, y) in enumerate(MOUNT):
        b.holes.append(Hole(x, y, 3.2, "mount", ref=f"H{k + 1}"))

    route(b)
    silkscreen(b)
    translate(b, 0.0, SHIFT_Y)
    return b


def route(b):
    def t(net, *pts):
        b.t(net, PWR if net in POWER_NETS else SIG, *pts)

    # ---- GND along the top strip ----
    # J5 GND, straight through the G row of the ESC header, up over the 5 V switch
    # J2, down to J1 GND, through J7 K, then down into the channel.
    t("GND", (X_3V3IN, TA), (X_ESC[3], TA), (X_ESC[3] + 2.3, Y_BUS),
      (X_5VIN - 2.3, Y_BUS), (X_5VIN, TA), (X_LED, TA), (X_GND_DOWN, TA),
      (X_GND_DOWN, 27.0))
    # J1-22 (ESP GND) up between J5 and the ESC lines, T onto the G row
    t("GND", (XI(22), YT), (XI(22), 7.5), (13.0, 7.5), (13.0, TA))
    # ---- 3.3 V input: J5 -> switch J6 -> +3V3 down the left edge ----
    t("3V3_IN", (X_SW3V3, TA), (5.31, TA), (7.85, TB), (X_3V3IN, TB))
    t("+3V3", (X_SW3V3, TB), (X_LEFT, TB + X_SW3V3 - X_LEFT), (X_LEFT, 38.5),
      (OLED_PINS[0], 38.5), (OLED_PINS[0], Y_MOD))
    # ---- ESC signals: J1-17..20 up to the 2x4 header, 45 degrees ----
    for i, x in zip((20, 19, 18, 17), X_ESC):
        t(J1[i][1], (XI(i), YT), (x, TB))
    # ---- 5 V input: J1 -> switch J2 -> +5V ----
    t("5V_IN", (X_SW5V, TA), (35.0, TA), (37.54, TB), (X_5VIN, TB))
    # +5V spine runs straight down from the switch to the GY-521. The branch to
    # J1-21 and C1 leaves it as a plain T and ends as a T on the line J1-21 -> C1.
    t("+5V", (X_SW5V, TB), (X_SW5V, 30.0), (GY_PINS[0], 32.67), (GY_PINS[0], Y_GY))
    t("+5V", (X_SW5V, 15.0), (XI(21), 15.0))
    t("+5V", (XI(21), YT), (XI(21), 18.0))                        # J1-21 -> C1 +
    t("+5V", (X_SW5V, 8.6), (45.4, 8.6))                          # LED resistor R2
    t("LED_A", (X_LED, 8.6), (X_LED, TB))
    # ---- +5V under the GY-521 pins to MTF 5V ----
    t("+5V", (GY_PINS[0], Y_GY), (GY_PINS[0], Y_5V), (46.0, Y_5V), (46.0, Y_LOW - 1.68),
      (47.68, Y_LOW), (X_MTF[0], Y_LOW))
    # ---- GND in the channel: GY-521, right edge, MTF (the top GND ends on it as a T) ----
    t("GND", (GY_PINS[1], Y_GY), (GY_PINS[1], 27.0), (X_RIGHT, 27.0),
      (X_RIGHT, Y_LOW - 1.15), (X_MTF[3], Y_LOW))
    # ---- GND from J1-22 through the channel to the OLED ----
    t("GND", (XI(22), YT), (XI(22), 32.4), (OLED_PINS[1], 32.4), (OLED_PINS[1], Y_MOD))
    # ---- IMU ----
    t("IMU_SCL", (XI(8), YB), (GY_PINS[2], Y_GY))
    t("IMU_SDA", (XI(7), YB), (GY_PINS[3], Y_GY))
    t("IMU_INT", (XI(6), YB), (XI(6), 38.4), (GY_PINS[7], 38.4), (GY_PINS[7], Y_GY))
    # ---- MTF-01P: up into the channel, right, down the right side ----
    t("MTF_TX", (XI(4), YB), (XI(4), 32.5), (55.3, 32.5), (55.3, 61.2),
      (X_MTF[1], 61.2), (X_MTF[1], Y_LOW))
    t("MTF_RX", (XI(5), YB), (XI(5), 31.0), (56.6, 31.0), (56.6, 62.8),
      (X_MTF[2], 62.8), (X_MTF[2], Y_LOW))
    # ---- I2C1 to the OLED: SDA hooks through the channel to cross SCL ----
    t("I2C1_SCL", (XI(17), YB), (XI(17), 37.2), (OLED_PINS[2], 39.18),
      (OLED_PINS[2], Y_MOD))
    t("I2C1_SDA", (XI(18), YB), (XI(18), 33.6), (XI(16), 33.6), (XI(16), 38.2),
      (OLED_PINS[3], 40.18), (OLED_PINS[3], Y_MOD))
    # ---- OLED pins on to the barometer header, under the OLED body ----
    # +3V3 passes below the BARO row and enters its pad from underneath. The
    # other three lines nest above the row, the line to the rightmost pin highest.
    for k, ylev in enumerate((68.3, 63.66, 62.06, 60.66)):
        net = ("+3V3", "GND", "I2C1_SCL", "I2C1_SDA")[k]
        t(net, (OLED_PINS[k], Y_MOD), (OLED_PINS[k], ylev), (X_BARO[k], ylev),
          (X_BARO[k], Y_LOW))


def silkscreen(b):
    def T(x, y, s, size=0.8, rot=0):
        b.texts.append((x, y, s, size, rot))

    def box(x0, y0, x1, y1):
        b.silk.extend([(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)])

    # top strip
    T(X_SW3V3, 7.4, "SW", 0.7)
    T(X_3V3IN, 7.4, "3V3", 0.7)
    T(X_3V3IN + 1.75, TA, "-", 1.0)
    T(X_3V3IN + 1.75, TB, "+", 1.0)
    T(15.6, TA, "G", 0.7)
    T(15.6, TB, "S", 0.7)
    for x, m in zip(X_ESC, ("M3", "M2", "M4", "M1")):
        T(x, 7.4, m, 0.7)
    T(28.3, 4.07, "ESC", 0.7, 90)
    T(X_SW5V, 7.4, "SW", 0.7)
    T(X_5VIN, 7.4, "5V", 0.7)
    T(X_5VIN + 1.75, TA, "-", 1.0)
    T(X_5VIN + 1.75, TB, "+", 1.0)
    T(X_LED, 10.4, "LED", 0.7)
    T(X_LED + 1.75, TA, "-", 1.0)
    T(X_LED + 1.75, TB, "+", 1.0)
    T(55.6, 4.0, "R2, C1, C2", 0.55)
    T(55.6, 5.2, "mat duoi", 0.55)
    # module area
    T(30.0, 19.0, "DRONE FC S3 v2.0", 1.0)
    T(30.0, 20.8, f"ESP32-S3-DevKitC-1, 1 lop, {W:g} x {BOARD_H:g} mm", 0.65)
    T(2.4, 24.0, "<- USB (cong UART) = MUI DRONE", 0.7, 90)
    # module labels
    for q in [p for p in b.parts if p.ref == "U3"][0].pads:
        T(q.x, Y_MOD + 1.75, q.name, 0.6)
    T(14.65, 47.5, "OLED 0.96 I2C", 1.0)
    T(14.65, 49.2, "chan o mep tren", 0.6)
    for q in [p for p in b.parts if p.ref == "U2"][0].pads:
        T(q.x, Y_GY - 1.75, q.name, 0.55)
    T(40.0, 44.2, "GY-521", 1.0)
    T(40.0, 45.6, "chip huong len, chan o mep duoi", 0.55)
    T(39.0, 51.5, "<- +Y chip = mui", 0.6)
    for x, n in zip(X_BARO, ("3V3", "GND", "SCL", "SDA")):
        T(x, Y_LOW + 2.1, n, 0.6)
    T(38.38, Y_LOW - 2.1, "BARO (cap)", 0.7)
    for x, n in zip(X_MTF, ("5V", "TX", "RX", "GND")):
        T(x, Y_LOW + 2.1, n, 0.6)
    T(53.54, Y_LOW - 2.1, "MTF-01P (cap)", 0.7)
    # module outlines as silk (OLED, GY-521)
    for ref in ("U3", "U2"):
        p = [q for q in b.parts if q.ref == ref][0]
        x0, y0, x1, y1 = p.body
        box(x0, y0, x1, min(y1, H - 0.3))


if __name__ == "__main__":
    from pcbgen import render, drc, spacing_check
    b = build()
    render(b, "../preview/_debug.png", mode="debug", show_netnames=True)
    render(b, "../preview/_assembly.png", mode="assembly")
    drc(b)
    spacing_check(b)
