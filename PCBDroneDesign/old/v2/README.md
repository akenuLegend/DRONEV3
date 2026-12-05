# Mạch carrier 1 lớp cho drone ESP32-S3

Board này thay cho dây cắm rời giữa ESP32-S3-DevKitC-1 (44 chân) và các module
của firmware `drone_alt_hold_1m` từ cấu hình `0xA41F1207`. Chân nối lấy từ
[main/PIN_MAPPING.md](../../../main/PIN_MAPPING.md) và từ `#define` trong
[drone_alt_hold_1m.ino](../../../drone_alt_hold_1m/drone_alt_hold_1m.ino). Bộ chân của
firmware được chọn cùng lúc với mạch này để mạch một lớp đi dây được mà không
cần dây nối.

![Mặt linh kiện](preview/assembly_top.png)

## Tệp trong thư mục

| Tệp | Nội dung |
|---|---|
| `gerber/DroneFC-gerber.zip` | Gerber và file khoan để gửi xưởng: `B_Cu` (đồng mặt dưới), `B_Mask`, `F_SilkS`, `Edge_Cuts`, `DroneFC.drl` |
| `eagle/DroneFC.sch`, `eagle/DroneFC.brd` | Sơ đồ nguyên lý và PCB dạng EAGLE 9 XML, dùng để import vào Altium AD21 |
| `preview/assembly_top.png` | Mặt linh kiện: silkscreen, đường đồng nhìn xuyên, khung module (nét đứt) |
| `preview/copper_bottom_view.png` | Mặt đồng nhìn từ dưới, dùng khi hàn |
| `preview/copper_toner_1to1.pdf` | Lớp đồng tỉ lệ 1:1 để tự làm mạch bằng ủi mực |
| `preview/nets_debug.png` | Mỗi net một màu, có tên net trên pad |
| `bom/BOM.csv`, `bom/netlist.csv` | Danh sách linh kiện và danh sách net theo từng chân |
| `tools/` | Script Python sinh ra mọi tệp trên. Bố cục và đường mạch nằm trong `tools/layout.py` |
| `PCB_Drone/` | Project Altium bạn tạo trước đó. Script không sửa thư mục này |

## Thông số board

- Kích thước 60 x 71.2 mm, tỉ lệ cạnh 1.19. Bản v1 cho ESP32 classic là
  56 x 64.5 mm. Phần tăng thêm đến từ khoảng cách 5 mm giữa các linh kiện và từ
  chỗ chừa cho đường rộng 1.2 mm.
- Một lớp đồng ở mặt dưới. Mọi linh kiện xuyên lỗ cắm ở mặt trên. R2, C1, C2 là
  linh kiện dán 1206 hàn ở mặt đồng.
- Mọi linh kiện ở mặt trên cách nhau ít nhất 5.0 mm, đo từ mép khung rào hoặc
  mép module. `make_all.py` kiểm tra điều này cùng với DRC và dừng nếu sai. Các
  cặp sát nhất đúng bằng 5.0 mm: BARO với MTF-01P, SW 5V với 5V IN, OLED với
  BARO, 5V IN với LED.
- Mỗi đường có một độ rộng từ đầu đến cuối. Đường tín hiệu 0.8 mm. Đường nguồn và
  GND (`GND`, `+5V`, `5V_IN`, `+3V3`, `3V3_IN`) 1.2 mm. Chỗ nào không đủ chỗ thì đi
  lại dây, không thu hẹp đường. `make_all.py` dừng nếu một đường lệch độ rộng.
- Khoảng hở nhỏ nhất giữa hai net đo được là 0.442 mm, ở chỗ đường ESC chéo đi qua
  pad tín hiệu ESC kế bên. Luật DRC là 0.35 mm. Đường mạch cách mép board ít nhất
  0.6 mm. DRC: 0 lỗi, 17 net đều liền mạch trên board,
  không có dây nối.
- Không có góc vuông. Mỗi góc 90° được vát thành hai góc 135°, cạnh vát dài 1.5 mm.
  Chỗ rẽ nhánh là ngã ba chữ T: đường chính đi thẳng, nhánh vuông góc, nên không có
  góc nhọn giữ dung dịch ăn mòn. `make_all.py` kiểm tra cả hai điều này.
- Lỗ chân rào 1.0 mm, pad 1.8 đến 1.9 mm. Bốn lỗ bắt vít 3.2 mm theo lưới vuông
  25 x 25 mm, tâm lưới ở (34.7, 36.2) mm tính từ góc trên trái.
- ESP32-S3 nằm ngang. Đầu USB quay ra mép trái và nhô khỏi board 2.8 mm. Anten
  nằm hẳn ngoài mép phải, không có đồng bên dưới. Hai hàng chân cách nhau
  22.86 mm, theo bản vẽ kích thước DevKitC-1 v1.1 của Espressif.

## Rào cái của ESP32-S3 được cắt thành đoạn

Chỉ các vị trí có tín hiệu hoặc cần giữ module mới có lỗ và rào cái:

| Đoạn | Chân DevKitC-1 | Tín hiệu |
|---|---|---|
| 1x6 | J1-17 đến J1-22 | GPIO11, 12, 13, 14 (ESC), 5V, GND |
| 1x3 | J1-1 đến J1-3 | 3V3, 3V3, RST. Không nối, chỉ giữ module ở đầu anten |
| 1x5 | J3-4 đến J3-8 | GPIO1, 2 (MTF-01P), GPIO42, 41, 40 (MPU6050) |
| 1x2 | J3-17, J3-18 | GPIO47, 21 (I2C của BMP388 và OLED) |

Các vị trí còn lại không khoan lỗ, nên đường đồng đi thẳng bên dưới. Chân đực của
DevKitC-1 ở các vị trí này treo cách mặt board khoảng 2.5 mm. Mặt trên không có
đồng nên chân có chạm cũng không chập. Mua rào cái 1x6, 1x3, 1x5, 1x2 có sẵn,
hoặc cắt từ thanh 1x40 (mỗi lần cắt mất một vị trí).

## Sơ đồ nguồn

```text
J1 5V IN  (+) ── J2 SW 5V ── +5V ── 5V ESP32-S3, VCC GY-521, 5V MTF-01P, LED (qua R2 1 kΩ), C1
J5 3V3 IN (+) ── J6 SW 3V3 ── +3V3 ── VCC OLED, 3V3 BARO, C2
J1 (-), J5 (-), GND ESP32-S3, GND ESC: chung một net GND
```

Công tắc là loại 2 cực (DPDT). Cực 1 nối vào hai chân J2, cực 2 nối vào hai chân
J6, nên một lần gạt cắt cả hai nguồn. Nếu chỉ cắt 5 V mà nguồn 3.3 V vẫn còn,
điện trở kéo lên I2C của OLED và BMP388 sẽ cấp ngược dòng nhỏ vào chân ESP32 đang
tắt.

Nếu không có nguồn 3.3 V riêng hoặc chỉ có công tắc 1 cực: cắm công tắc vào J2,
cắm jumper cap vào J6, rồi hàn một dây ở mặt đồng từ pad J1-1 của ESP32-S3 (pad
3V3, góc trên bên phải, sát mép anten) sang chân `+` của J5. Ổn áp trên DevKitC-1
cấp đủ cho OLED và BMP388, tổng khoảng 25 mA.

LED báo nguồn nằm trên nhánh 5 V. Với R2 1 kΩ, LED đỏ hoặc xanh lá chạy khoảng
3 mA, LED xanh dương hoặc trắng khoảng 2 mA.

## Bảng rào (header)

Thứ tự chân đọc khi nhìn mặt linh kiện, đầu USB của ESP32-S3 ở bên trái.

| Ref | Tên in trên board | Chân theo thứ tự | Nối với |
|---|---|---|---|
| J1 | 5V | trên `-`, dưới `+` | Ngõ ra 5 V của mạch hạ áp, cắm dây |
| J2 | SW (giữa dải trên) | 2 chân công tắc | Cực 1 của công tắc |
| J5 | 3V3 | trên `-`, dưới `+` | Nguồn 3.3 V ngoài, cắm dây |
| J6 | SW (góc trái) | 2 chân công tắc | Cực 2 của công tắc |
| J7 | LED | dưới `+` (anode), trên `-` | LED 3 mm hoặc 5 mm cắm thẳng vào rào cái |
| J8 | ESC | 4 cặp dọc: hàng dưới `S` tín hiệu, hàng trên `G` GND. Trái sang phải M3, M2, M4, M1 | M3 GPIO14 (BR), M2 GPIO13 (FR), M4 GPIO12 (BL), M1 GPIO11 (FL) |
| J9 | MTF-01P | trái sang phải: `5V`, `TX`, `RX`, `GND` | Tên theo chân của MTF-01P: `TX` của MTF vào GPIO1, `RX` của MTF nhận từ GPIO2 |
| J10 | BARO | trái sang phải: `3V3`, `GND`, `SCL`, `SDA` | BMP388 trên tấm xốp: SCL GPIO47, SDA GPIO21 |
| U1 | ESP32-S3 | 4 đoạn rào cái, xem mục trên | ESP32-S3-DevKitC-1 |
| U2 | GY-521 | rào cái 1x8 ở mép dưới module, trái sang phải: VCC, GND, SCL, SDA, XDA, XCL, AD0, INT | VCC +5V, SCL GPIO40, SDA GPIO41, INT GPIO42 |
| U3 | OLED | rào cái 1x4 ở mép trên module, trái sang phải: VCC, GND, SCL, SDA | VCC +3V3, SCL GPIO47, SDA GPIO21 |

Các module cắm thẳng vào rào: ESP32-S3, GY-521, OLED, LED. Các thứ cắm dây vào
rào: nguồn, công tắc, ESC, MTF-01P, BMP388. Rào cắm dây dùng rào đực cho dây
Dupont đầu cái. GPS đã bỏ khỏi mạch.

## Thay đổi so với v1 (ESP32 classic)

1. Chân INT của GY-521 nối vào GPIO42. Firmware `0xA41F1207` đọc MPU6050 ngay khi
   có xung data-ready thay vì tự đếm 1 ms. Nếu dây INT hở, firmware tự quay về
   cách đếm cũ và in cảnh báo.
2. Không còn dây nối W1, W2. Rào cái cắt thành đoạn nên đường đồng đi lọt dưới
   ESP32-S3.
3. OLED cắm xuôi, hàng chân ở mép trên module theo thứ tự `VCC GND SCL SDA` bạn
   đã xác nhận. Chữ hiện xuôi, firmware không cần `setRotation()`.
4. **Bản v1 đặt ngược thứ tự chân GY-521.** Part Fritzing `MPU6050_GY521` trong
   `main/drone.fzz` cho thấy: nhìn mặt có chip, hàng chân bên trái, VCC ở trên và
   INT ở dưới. Bản v1 đặt hàng chân bên trái nhưng INT ở trên, tức cắm vào sẽ đưa
   5 V vào chân INT. Bản v2 đặt theo đúng part Fritzing. Đừng làm mạch v1.
5. C1, C2 đổi từ tụ hóa 100 µF xuyên lỗ sang tụ gốm 22 µF 1206 ở mặt đồng, để
   không phải chừa 5 mm quanh tụ.
6. LED chuyển từ nhánh 3.3 V sang nhánh 5 V, R2 từ 470 Ω lên 1 kΩ.
7. Bỏ rào GPS.

GY-521 vẫn lấy nguồn từ +5V như v1. GY-521 có ổn áp 3.3 V riêng, và điện trở kéo
lên SDA/SCL trên phần lớn bản GY-521 nối vào đầu ra ổn áp này, nên mức I2C vẫn là
3.3 V. Nhánh 3.3 V của OLED có bơm điện tích gây nhiễu; GY-521 không dùng chung
nhánh đó. Bước 6 phần kiểm tra bên dưới đo lại mức I2C trên module của bạn.

## Lưu ý cơ khí

- **Hướng gắn board lên khung.** GY-521 cắm chip hướng lên, hàng chân ở mép dưới.
  Khi đó mũi tên +Y in trên GY-521 chỉ về đầu USB (bên trái board), mũi tên +X
  chỉ về dải rào ESC ở mép trên. Firmware dùng `MPU_MOUNT_Y_FORWARD 1`: +Y là mũi
  drone, +X là bên phải drone. Vì vậy gắn board với **đầu USB hướng về mũi drone
  và dải rào ESC hướng về bên phải drone**. Silkscreen có ghi "USB = MUI DRONE".
  Bước B2 trong TEST_PLAN kiểm tra dấu pitch, roll, yaw trước khi cho motor quay.
- Tâm GY-521 nằm ở khoảng (44.6, 50.9) mm, cách tâm lưới lỗ vít khoảng 18 mm.
  Khi bắt board lên khung, nên dịch board để GY-521 gần trọng tâm drone.
- Lỗ H1, H2 nằm dưới ESP32-S3, H3 dưới OLED, H4 dưới GY-521. Bắt vít nhựa trước
  rồi mới cắm module. Đầu vít M3 cao khoảng 2 mm, dưới module còn khoảng 8 mm.
- Kích thước GY-521 (21.2 x 16.4 mm) và OLED (27.3 x 27.8 mm) theo thông số phổ
  biến, hàng chân giả định cách mép module 1.45 mm. Đo module thật trước khi đặt
  mạch.

## Lắp ráp

1. Hàn R2, C1, C2 (1206) ở mặt đồng. C1 nằm ngay dưới chân 5V và G (J1-21, J1-22)
   của ESP32-S3, C2 nằm dưới OLED.
2. Hàn bốn đoạn rào cái của ESP32-S3, rào cái 1x8 của GY-521, rào cái 1x4 của OLED.
   Cắm ESP32-S3 vào bốn đoạn trước khi hàn để các đoạn thẳng hàng.
3. Hàn rào đực J1, J2, J5, J6, J8, J9, J10 và rào cái 1x2 cho LED ở J7.
4. Bắt vít nhựa M3 ở H1 đến H4, rồi mới cắm module.

## Kiểm tra trước khi cấp nguồn

1. Chưa cắm module. Đo thông mạch GND giữa J1 `-`, J5 `-`, hàng `G` của J8, chân
   GND của J9, J10, chân GND của rào GY-521, OLED và chân G (J1-22) của ESP32-S3.
2. Đo thông mạch: J3-6 của rào ESP32-S3 tới chân INT của rào GY-521 (ngoài cùng
   bên phải), J3-4 tới chân `TX` của J9, J3-5 tới chân `RX` của J9.
3. Đo điện trở giữa +5V và GND, giữa +3V3 và GND: số đo phải tăng dần khi tụ nạp
   và không được gần 0 Ω.
4. Cấp 5 V vào J1 và 3.3 V vào J5, bật công tắc. Đo 5 V ở chân `5V` của J9, chân
   5V (J1-21) của rào ESP32-S3 và chân VCC của rào GY-521. Đo 3.3 V ở chân `3V3`
   của J10 và chân VCC của rào OLED. LED phải sáng.
5. Tắt công tắc, đo lại: cả 5 V và 3.3 V phải mất.
6. Chỉ cắm GY-521, cấp nguồn. Đo SDA và SCL của GY-521 so với GND: phải khoảng
   3.3 V. Nếu đo được gần 5 V, module của bạn kéo lên bằng 5 V: đừng cắm ESP32-S3.
   Khi đó cắt đường đồng tới chân VCC của GY-521 và nối dây từ chân `3V3` của J10
   sang chân VCC đó.
7. Cắm đủ module, nạp firmware. Serial (cổng UART) phải có dòng
   `[IMU] Doc theo xung INT GPIO42: ... xung/50 ms` với khoảng 50 xung, `[MPU] WHO=0x68`,
   `[BMP388] OK` và OLED hiện chữ.
8. Tháo cánh quạt khi thử ESC và MTF-01P lần đầu.

## Đặt mạch và tự làm mạch

Đặt xưởng (ví dụ JLCPCB): tải lên `gerber/DroneFC-gerber.zip`, chọn 1 lớp, FR-4
1.6 mm. Ghi chú cho xưởng: "single layer, copper on bottom (B_Cu), silkscreen on
top". Mạch 1 lớp không mạ lỗ, file khoan gom mọi lỗ vào một file.

Tự làm bằng ủi mực: in `preview/copper_toner_1to1.pdf` ở 100%, không bật mirror.
Đo vạch 10 mm trên bản in trước khi ủi. File này là lớp đồng nhìn từ mặt linh
kiện, nên khi ủi úp lên mặt đồng thì hình trên đồng sẽ đúng. Mũi khoan: 1.0 mm
cho rào, 3.2 mm cho lỗ vít.

## Mở trong Altium Designer 21

1. File, Import Wizard, chọn "EAGLE Projects and Design Files".
2. Thêm `eagle/DroneFC.sch` và `eagle/DroneFC.brd`, import vào project mới hoặc
   vào `PCB_Drone/PCB_Drone.PrjPcb`.
3. Mở PCB, bấm Ctrl+PgDn để thấy toàn bộ mạch. Chọn 4 cạnh viền trên lớp
   Mechanical, rồi Design, Board Shape, Define Board Shape from Selected Objects.
4. Mọi đường mạch ở lớp Bottom. R2, C1, C2 là pad SMD ở lớp Bottom.

File `.brd` có khối `<designrules>`. Bản đầu thiếu khối này và Importer_EAGLE của
AD21 dừng với lỗi "Access violation", để lại PCB trống.

Altium không lấy hết luật từ file EAGLE. Đặt lại trong Design, Rules trước khi
chạy DRC:

| Luật | Phạm vi | Giá trị |
|---|---|---|
| Electrical, Clearance | All, All | 0.35 mm |
| Routing, Width | All | min 0.8, preferred 0.8, max 0.8 mm |
| Routing, Width (tên Width_Power, ưu tiên cao hơn) | `InNet('GND') Or InNet('+5V') Or InNet('5V_IN') Or InNet('+3V3') Or InNet('3V3_IN')` | min 1.2, preferred 1.2, max 1.2 mm |
| Routing, Routing Corners | All | 45 Degrees, setback 0.5 đến 1.5 mm |
| Manufacturing, Hole Size | All | min 0.8, max 3.5 mm |
| Manufacturing, Acute Angle (thêm mới) | All | 90° |

Sơ đồ nguyên lý nối dây bằng nhãn tên net ở đầu mỗi chân, không vẽ dây giữa các
linh kiện.

## Sinh lại file

```text
cd PCBDroneDesign/old/v2/tools
python make_all.py
```

Cần Python 3 và matplotlib. Sửa vị trí linh kiện hoặc đường mạch trong
`tools/layout.py` (đơn vị mm, gốc ở góc trên trái, trục y hướng xuống, nhìn từ mặt
linh kiện). Đi dây trong `layout.py` bằng đoạn ngang, dọc và 45°. Độ rộng lấy theo
net (`SIG`, `PWR`), không ghi ở từng đường. `make_all.py` tự vát góc vuông
(`chamfer_tracks`), rồi dừng và không ghi file nếu DRC, kiểm tra khoảng cách 5 mm,
kiểm tra góc hoặc kiểm tra độ rộng báo lỗi. Toàn bộ bố cục được dời xuống
`SHIFT_Y` = 0.7 mm ở cuối `build()`, nên tọa độ trong `layout.py` nhỏ hơn tọa độ
trên board 0.7 mm theo trục y. Nếu đổi chân trong firmware, sửa bảng `J1`, `J3` trong
`layout.py` và đi lại đường mạch.

## Chưa kiểm chứng

- Khoảng cách hàng chân 22.86 mm là của DevKitC-1 chính hãng Espressif. Một số
  board clone 44 chân có khoảng cách khác. Đo board của bạn trước khi đặt mạch;
  nếu khác, sửa `ROW` trong `layout.py`.
- Kích thước GY-521 và OLED, như mục lưu ý cơ khí.
- Đã import được vào Altium AD21. Chưa chạy DRC của Altium với bộ luật ở trên và
  chưa mở Gerber bằng phần mềm xem Gerber của xưởng.
  Mình đã đọc ngược Gerber bằng một script riêng và hình khớp với thiết kế.
- Chưa lắp thử trên drone.
