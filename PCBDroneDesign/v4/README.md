# Mạch drone ESP32-S3 v4: 1 lớp, 80 x 80 mm

Bản v4 là mạch một lớp đồng, làm được ở nhà bằng cách ủi mực. Mọi đường mạch nằm
ở mặt dưới. Mạch không có dây nối, không có cầu 0 Ω, và vẫn hàn đủ 44 chân
ESP32-S3. Bố cục, lỗ vít, vị trí và hướng GY-521 giữ như bản v3 hai lớp
(`../v3/`).

Để đi hết dây trên một lớp, v4 đổi chân cảm biến. Firmware cần cấu hình
`0xA41F1208` trở đi. Bảng chân đầy đủ nằm trong
[main/PIN_MAPPING.md](../../main/PIN_MAPPING.md) bản 3.0.

![Mặt linh kiện](preview/assembly_top.png)

## Tệp trong thư mục

| Tệp | Nội dung |
|---|---|
| `print/DroneFC_v4_toner_1to1_A4.pdf` | Bản in ủi mực: trang A4 chia hai nửa theo đường cắt nét đứt, mỗi nửa một bản mạch, tỉ lệ 1:1, đồng màu đen, không có khung đánh dấu |
| `gerber/DroneFC_v4-gerber.zip` | Gửi xưởng nếu không tự làm: `B_Cu`, `B_Mask`, `F_SilkS`, `B_SilkS`, `Edge_Cuts`, một file khoan |
| `eagle/DroneFC_v4.brd`, `.sch` | EAGLE 9 XML để import vào Altium AD21 |
| `preview/assembly_top.png` | Nhìn từ mặt linh kiện: silkscreen, đường đồng mờ, khung module nét đứt, khung đỏ quanh linh kiện dán |
| `preview/copper_bottom_view.png` | Mặt đồng nhìn từ dưới lên, khung đỏ quanh linh kiện dán, dùng khi hàn |
| `preview/nets_debug.png` | Mỗi net một màu, có tên net trên pad |
| `bom/BOM.csv`, `bom/netlist.csv` | Danh sách linh kiện và danh sách net theo chân |
| `tools/` | Script Python sinh mọi tệp trên. Bố cục và đường mạch nằm trong `tools/layout.py` |

## Chân đổi so với v3

| Tín hiệu | v3 (`0xA41F1207`) | v4 (`0xA41F1208`) | Chân header |
|---|---:|---:|---|
| MPU6050 SCL | GPIO40 | GPIO41 | J3-7 |
| MPU6050 SDA | GPIO41 | GPIO40 | J3-8 |
| MPU6050 INT | GPIO42 | GPIO39 | J3-9 |
| BMP388, OLED SCL | GPIO47 | GPIO1 | J3-4 |
| BMP388, OLED SDA | GPIO21 | GPIO2 | J3-5 |
| MTF01P TX, vào ESP32 RX | GPIO1 | GPIO21 | J3-18 |
| MTF01P RX, từ ESP32 TX | GPIO2 | GPIO47 | J3-17 |
| ESC M1, M4, M2, M3 | GPIO11, 12, 13, 14 | không đổi | J1-17 đến J1-20 |

Lý do chọn:

- ESP32-S3 vẫn cần đủ 44 chân hàn. Giữa hai chân cạnh nhau chỉ hở 0.74 mm, không
  lọt đường mạch nào. Hàng J1 nằm sát mép trái nên mọi đường từ J1 phải đi vào
  khoảng giữa hai hàng chân rồi ra ở đầu USB.
- Ở v3, thứ tự chân IMU trên ESP32 là INT, SDA, SCL từ trên xuống, ngược với
  SCL, SDA, INT của GY-521. v4 dùng J3-7, J3-8, J3-9 theo đúng thứ tự của GY-521,
  nên ba đường đi thẳng vào cạnh trái header.
- I2C-1 dùng hai chân tín hiệu trên cùng của J3, nên bus đi dọc phía mũi drone,
  phía trên mọi đường khác.
- MTF01P dùng hai chân tín hiệu dưới cùng của J3. Lỗ hàn MTF01P nằm ngay dưới
  GY-521, cạnh đường 5V mà cảm biến này cần.
- Không chân mới nào là chân strapping (0, 3, 45, 46), chân USB (19, 20), UART0
  (43, 44), PSRAM (35, 36, 37) hay LED RGB (38, 48).

Firmware `drone_alt_hold_1m` đã đổi theo, kèm `OLED_ROTATION` 2 vì OLED cắm xoay
180 độ (mục OLED bên dưới). Bản build mới chỉ chạy đúng trên mạch v4. Muốn dùng
lại mạch v2 hoặc v3 thì nạp firmware `0xA41F1207`.

## Kích thước, lỗ vít và hướng drone

Giống v3:

- Board 80 x 80 mm. Bốn lỗ M3 (3.2 mm) ở giữa bốn cạnh, hai lỗ đối diện cách nhau
  65 mm: H1 (40, 7.5), H2 (7.5, 40), H3 (72.5, 40), H4 (40, 72.5). Tọa độ tính từ
  góc trên trái, trục y hướng xuống, cạnh trên là mũi drone.
- Đồng cách tâm lỗ M3 ít nhất 3.6 mm. H2 nằm dưới ESP32: bắt vít H2 trước rồi mới
  cắm ESP32.
- GY-521 nằm đúng tâm board. Chip hướng lên, hàng chân bên trái, chân VCC ở trên
  cùng. +Y của chip chỉ về mũi, khớp `MPU_MOUNT_Y_FORWARD 1`. Hai lỗ trụ M2.5
  H5 (45.91, 31.82) và H6 (45.91, 48.18), khoan 2.7 mm.
- ESP32-S3-DevKitC-1 đứng dọc sát mép trái, anten nhô ra ngoài mép trước 3.3 mm,
  đầu USB ở phía sau.

### OLED cắm xoay 180 độ

OLED vẫn nằm ở góc trên phải, nhưng hàng chân ở mép **dưới** của module. Thứ tự
chân từ trái sang phải là SDA, SCL, GND, VCC. Silkscreen ghi tên từng lỗ. Cắm
theo tên chân, không theo chiều chữ trên module. Firmware quay hình 180 độ nên
chữ vẫn đọc xuôi khi nhìn từ đuôi drone.

Khi hàng chân OLED nằm sát mép trên board, bus I2C-1 tới OLED tạo thành một vách
ngăn. Một bên vách là chân VCC của OLED, bên kia là nguồn 3.3 V, nên phải có một
đường cắt qua bus. Hàng chân ở mép dưới thì đường 3.3 V và GND vào được từ hai
phía.

## Đường mạch

Mọi đường đồng nằm ở mặt dưới. Linh kiện cắm (rào cái, domino, LED) ở mặt trên.
AMS1117, C1, C2 và R1 dán ở mặt đồng.

```text
GND : J1-22 của ESP32 → mép sau (lên chân G của domino ESC từ phía dưới)
      → mép phải (domino nguồn -, AMS1117) → mép trước (OLED GND, BMP388 GND)
      AMS1117 GND → dưới thân AMS1117 → MTF01P GND, GY-521 GND
+5V : J1-21 → đi trong đường GND dọc mép sau, dưới hàng chân tín hiệu ESC
      → lên giữa khối domino tín hiệu và khối domino GND
      → MTF01P 5V, AMS1117 VIN, domino nguồn +, C1, R1 + LED
+3V3: tab AMS1117 → OLED VCC, BMP388 3V3, GY-521 VCC, C2
```

- GND chỉ nối với ESP32 qua J1-22. J3-1, J3-21, J3-22 vẫn hàn vào rào cái nhưng
  không có đường mạch. Ba chân này nối GND bên trong DevKitC-1.
- Chân 2 (VOUT) của AMS1117 không có đường mạch. Tab tản nhiệt chính là VOUT bên
  trong IC, đường GND chạy giữa hàng chân và tab.
- GY-521 lấy 3.3 V từ AMS1117, không lấy 5 V như v3. LDO trên GY-521 cho ra
  khoảng 3.2 V, nằm trong dải 2.375 đến 3.46 V của MPU6050.
- Domino ESC chia hai khối: khối trái là tín hiệu M3, M2, M4, M1, khối phải là bốn
  chân GND. Hai khối cách nhau 1 mm để đường 5V đi lên giữa. Dây đất của mỗi ESC
  bắt vào một chân G bất kỳ.

| Thông số | Giá trị |
|---|---|
| Độ rộng đường tín hiệu | 0.8 mm |
| Độ rộng `+5V`, `+3V3`, `GND` | 1.2 mm, không đổi dọc đường |
| Khoảng hở nhỏ nhất giữa hai net | 0.40 mm |
| Đồng cách mép board | ít nhất 0.5 mm |
| Góc | không có góc 90°, chỗ rẽ nhánh là chữ T |
| Khoảng cách thân linh kiện mặt trên | ít nhất 5 mm, sát nhất 5.00 mm (domino ESC với LED) |

Lần chạy cuối của `make_all.py`: DRC 0 lỗi, 15 net liền, 0 dây nối, 82 lỗ khoan.

## Làm mạch bằng ủi mực

1. In `print/DroneFC_v4_toner_1to1_A4.pdf` bằng máy in laser, chọn **Actual size
   / 100 %**. Không chọn "Fit to page". Dùng giấy bóng hoặc giấy decal.
2. Đo bản in. Ô vuông cạnh bản mạch phải đúng 10 x 10 mm, viền board đúng 80 mm.
   Sai thì sửa cài đặt in, đừng ủi.
   Cắt tờ giấy theo đường nét đứt giữa trang thành hai nửa. Mỗi nửa có một bản mạch
   và ô vuông 10 mm riêng. Ủi một nửa, giữ nửa còn lại để làm lại nếu lần ủi đầu bị lỗi.
3. Bản in là hình nhìn từ mặt linh kiện. Úp mặt mực xuống lớp đồng rồi ủi, hình
   trên đồng sẽ tự lật thành hình nhìn từ mặt dưới. Không bật "mirror" khi in.
4. Ăn mòn, tẩy mực, rồi khoan theo chấm trắng giữa mỗi pad. Pad không có chấm trắng
   là pad dán của U4, C1, C2, R1 (khung đỏ trong hình preview). Không khoan các pad đó.


| Lỗ | Mũi khoan | Số lỗ |
|---|---:|---:|
| Rào cái ESP32, GY-521, OLED, lỗ hàn dây MTF01P và BMP388 | 1.0 mm | 64 |
| LED | 0.9 mm | 2 |
| Domino 3.5 mm | 1.3 mm | 10 |
| Lỗ trụ GY-521 H5, H6 | 2.7 mm | 2 |
| Lỗ vít khung H1 đến H4 | 3.2 mm | 4 |

5. Hàn mặt đồng trước: AMS1117 (tab hướng về mũi drone), C1, C2, R1. Vị trí xem
   `preview/copper_bottom_view.png`.
6. Hàn rào cái, domino (miệng quay ra mép board), LED (chân dài vào lỗ có dấu +).
7. Hàn dây MTF01P vào J3 (TXD, RXD, 5V, GND từ trái sang phải) và dây BMP388 vào
   J4 (GND, SCL, SDA, 3V3 từ trên xuống). Silkscreen không có trên mạch tự làm,
   nên đối chiếu với `preview/assembly_top.png`.

Pad rào cái rộng 1.8 mm, khoan 1.0 mm thì vành đồng còn 0.4 mm. Khoan lệch dễ đứt
vành. Đánh dấu tâm bằng mũi nhọn trước khi khoan.

## Kiểm tra trước khi cấp nguồn

1. Chưa cắm module. Đo thông mạch GND giữa domino nguồn `-`, bốn chân G của domino
   ESC, chân GND của J3, J4, rào GY-521, rào OLED và J1-22 của rào ESP32.
2. Đo điện trở +5V với GND và +3V3 với GND. Số đo phải tăng dần khi tụ nạp và không
   được gần 0 Ω.
3. Xem thứ tự chân in trên OLED. Mạch này cần OLED loại `VCC GND SCL SDA`. Có loại
   OLED 0.96 in `GND VCC SCL SDA`. Cắm loại đó vào mạch này thì 3.3 V vào chân GND
   của OLED, ngược cực. Với loại đó, đừng cắm thẳng, nối 4 dây chéo theo tên chân.
4. Xem chữ in trên vỏ module ESP32-S3. Bản WROOM-1 N8, N8R2, N8R8, N16R8 chạy GPIO47
   ở 3.3 V. Bản có chữ `V` cuối, ví dụ N32R8V, chạy GPIO47 ở 1.8 V. Firmware hiện
   chỉ nhận từ MTF01P qua GPIO21, không phát gì ra GPIO47, nên cả hai bản đều chạy được.
5. Cấp 5 V vào domino nguồn. LED phải sáng. Đo 5 V ở J1-21 và chân 5V của J3. Đo
   3.3 V ở chân VCC rào OLED, chân 3V3 của J4 và chân VCC rào GY-521.
6. Nạp firmware `0xA41F1208` trở đi, rồi cắm đủ module. Serial phải có
   `[IMU] Doc theo xung INT GPIO39` với khoảng 50 xung/50 ms, `[MPU] WHO=0x68`,
   `[BMP388] OK`. OLED phải hiện chữ xuôi khi nhìn từ đuôi drone.
7. Tháo cánh quạt. Chạy bước B2 trong
   [TEST_PLAN](../../drone_alt_hold_1m/docs/TEST_PLAN.md) để kiểm tra dấu pitch,
   roll, yaw.

## Sinh lại file

```text
cd PCBDroneDesign/v4/tools
python make_all.py
```

Cần Python 3, matplotlib và shapely. `make_all.py` tự vát góc, chạy DRC, kiểm tra
khoảng cách 5 mm, góc và độ rộng, rồi mới ghi file.

## Chưa kiểm chứng

- Chưa in thử, chưa ủi, chưa lắp. Firmware `0xA41F1208` mới chỉ biên dịch, chưa
  chạy trên phần cứng.
- Vị trí lỗ GY-521 lấy từ part Fritzing, kích thước OLED, domino KF350 và khoảng
  cách hai hàng chân DevKitC-1 là số phổ biến. Đo module thật trước khi làm mạch,
  như ghi trong `../v3/README.md`.
- GY-521 chạy từ 3.3 V chưa thử trên drone này. Nếu `[MPU] WHO` không đọc được,
  đo điện áp chân VCC của MPU6050 trên module.
- Chân G của bốn ESC gom chung một khối domino. Mỗi dây đất ESC bắt vào một chân G.
