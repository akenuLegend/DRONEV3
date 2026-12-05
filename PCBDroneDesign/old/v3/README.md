# Mạch drone ESP32-S3 v3: 2 lớp, 80 x 80 mm

**Lưu ý:** firmware từ cấu hình `0xA41F1208` dùng chân của mạch một lớp
[v4](../../v4/README.md). Mạch v3 cần firmware `0xA41F1207`.

Bản v3 thay bản v2 một lớp, nay nằm ở
`PCBDroneDesign/old/v2/`. Chân nối lấy từ [main/PIN_MAPPING.md](../../../main/PIN_MAPPING.md)
và firmware `drone_alt_hold_1m` cấu hình `0xA41F1207`. Firmware không phải đổi chân
nào, kể cả hướng gắn MPU6050.

![Mặt linh kiện](preview/assembly_top.png)

## Tệp trong thư mục

| Tệp | Nội dung |
|---|---|
| `gerber/DroneFC_v3-gerber.zip` | Gửi xưởng: `F_Cu`, `B_Cu`, `F_Mask`, `B_Mask`, `F_SilkS`, `B_SilkS`, `Edge_Cuts`, `PTH.drl` (lỗ mạ), `NPTH.drl` (lỗ vít không mạ) |
| `eagle/DroneFC_v3.brd`, `.sch` | EAGLE 9 XML để import vào Altium AD21 |
| `preview/assembly_top.png` | Mặt trên: silkscreen, đồng hai lớp (lớp dưới mờ hơn), khung module nét đứt |
| `preview/copper_top.png` | Đồng mặt trên: vùng GND và các đường bus cảm biến |
| `preview/copper_bottom_view.png` | Đồng mặt dưới nhìn từ dưới lên, dùng khi hàn linh kiện dán |
| `preview/nets_debug.png` | Mỗi net một màu. Đường mặt trên nét liền, mặt dưới nét đứt |
| `bom/BOM.csv`, `bom/netlist.csv` | Danh sách linh kiện và danh sách net theo chân |
| `tools/` | Script Python sinh mọi tệp trên. Bố cục và đường mạch nằm trong `tools/layout.py` |

## Kích thước và lỗ vít

- Board 80 x 80 mm, FR-4 1.6 mm, 2 lớp, đồng 1 oz.
- Bốn lỗ M3 (khoan 3.2 mm) xếp thành hình thoi, mỗi lỗ nằm giữa một cạnh board.
  Hai lỗ đối diện cách nhau 65 mm, cạnh hình thoi 46.0 mm. Tọa độ tâm, gốc ở góc
  trên trái, trục y hướng xuống:

  | Lỗ | x | y | Vị trí |
  |---|---:|---:|---|
  | H1 | 40.0 | 7.5 | giữa cạnh trước (mũi) |
  | H2 | 7.5 | 40.0 | giữa cạnh trái, nằm dưới ESP32 |
  | H3 | 72.5 | 40.0 | giữa cạnh phải |
  | H4 | 40.0 | 72.5 | giữa cạnh sau |

- Đồng trên cả hai lớp cách tâm lỗ M3 ít nhất 3.6 mm, tức cách mép lỗ 2.0 mm. Đầu
  vít M3 rộng 5.5 mm nên không chạm đồng. Khoảng cách thực tế từ mép lỗ tới đồng gần
  nhất: H1 6.9 mm, H2 2.7 mm (chân rào J1 của ESP32), H3 3.5 mm, H4 5.5 mm.
- **H2 nằm dưới ESP32.** Bắt vít H2 trước rồi mới cắm ESP32. Dưới đáy ESP32 còn
  khoảng 8 mm, đầu vít cao khoảng 3 mm.
- Silkscreen vẽ vòng tròn 5.8 mm quanh mỗi lỗ để thấy chỗ đầu vít.

## Bố cục và hướng drone

Cạnh trên của board là mũi drone. Silkscreen có chữ `MUI DRONE` và hai mũi tên.

- **GY-521 (MPU6050) nằm đúng tâm board,** tức đúng tâm hình thoi lỗ vít và tâm
  khung F450. Chip hướng lên, hàng chân ở mép trái, VCC ở trên cùng, INT ở dưới cùng.
  Khi đó mũi tên +Y in trên GY-521 chỉ về mũi drone và +X chỉ sang phải drone,
  đúng với `MPU_MOUNT_Y_FORWARD 1` trong firmware. Silkscreen vẽ lại hai mũi tên
  +X, +Y và dấu chữ thập ở tâm board để so với module khi lắp.
- Hai lỗ trụ H5, H6 (khoan 2.7 mm, vít M2.5) giữ GY-521. Vị trí lấy từ part Fritzing
  `MPU6050_GY521` trong `main/drone.fzz`: module 15.56 x 20.26 mm, lỗ 3.0 mm, tâm lỗ
  cách hàng chân 12.42 mm, cách điểm giữa hàng chân 8.18 mm về hai phía. Tâm H5
  (45.91, 31.82), H6 (45.91, 48.18). Đồng cách tâm H5, H6 ít nhất 3.4 mm cho lục
  giác trụ M2.5 và đai ốc.
- ESP32-S3-DevKitC-1 đứng dọc sát mép trái. Anten hướng về mũi và nhô ra ngoài
  mép board 3.3 mm, phần board dưới anten không có đồng. Đầu USB ở phía sau, tại
  y = 65.7 mm. Vùng sau đầu USB không có linh kiện cao, nên cắm cáp USB được khi
  board đã lắp đủ.
- OLED ở góc trên phải. Domino nguồn ở mép phải, dây vào từ mép phải. Bốn domino
  ESC ở mép sau, dây vào từ mép sau.
- Mọi linh kiện có thân ở mặt trên cách nhau ít nhất 5 mm. Cặp sát nhất là GY-521
  với OLED, 5.10 mm.

## Lớp đồng

**Mặt dưới** chứa đường nguồn +5V và +3V3, bốn đường ESC, UART của MTF-01P, LED và
mọi linh kiện dán: AMS1117, C1 đến C4, R1.

**Mặt trên** là vùng đồng GND phủ gần kín board. Mọi chân GND xuyên lỗ nối vào
vùng này qua 4 nan tản nhiệt. Linh kiện dán dùng via để xuống GND. Mặt trên chỉ có
6 đường, mỗi đường có lý do:

| Đường | Vì sao không đi mặt dưới |
|---|---|
| +5V từ chân 5V của ESP32 (J1-21) tới via V1 | J1-21 nằm giữa 4 chân ESC (J1-17..20) và chân G. Ở mặt dưới nó phải cắt ngang 4 đường ESC |
| IMU_SCL, IMU_SDA, IMU_INT | ESP32 cho thứ tự INT, SDA, SCL từ trên xuống, GY-521 cho SCL, SDA, INT. Thứ tự ngược nhau nên ba đường vòng qua đầu hàng chân GY-521 và vào chân từ bên phải. Ở mặt dưới chúng cắt đường +5V cấp cho GY-521 và MTF-01P |
| I2C1_SCL, I2C1_SDA (tới BMP388 và OLED) | Ở mặt dưới bus này cắt đường +5V đi lên GY-521 và đường +5V chính |

Bus I2C1 đi qua thẳng lỗ hàn SCL và SDA của BMP388 rồi lên OLED.

## Sơ đồ nguồn

```text
Domino J1 (+) ── +5V ──┬─ chân 5V ESP32 (J1-21), C4 22 uF ngay cạnh chân
                       ├─ VCC GY-521 (GY-521 có ổn áp 3.3 V riêng)
                       ├─ 5V MTF-01P
                       ├─ R1 1 kΩ ── LED D1 ── GND
                       ├─ C1 22 uF cạnh domino
                       └─ C2 10 uF ── AMS1117-3.3 ── +3V3 ──┬─ C3 22 uF
                                                           ├─ VCC OLED
                                                           └─ 3V3 BMP388
Domino J1 (-), J2 hàng G, mọi chân GND: vùng đồng GND mặt trên
```

Không có công tắc. Nguồn 5 V vào domino là mạch chạy. Chân 3V3 của DevKitC-1
(J1-1, J1-2) không nối, ESP32 dùng ổn áp riêng của nó.

AMS1117 chỉ cấp OLED và BMP388, khoảng 25 mA, nên tỏa khoảng 0.04 W. C3 là 22 uF vì
datasheet AMS1117 yêu cầu tụ ra từ 22 uF để ổn định.

## Bảng đấu nối

Thứ tự đọc khi nhìn mặt trên, mũi drone ở trên.

| Ref | Loại | Thứ tự chân | Nối với |
|---|---|---|---|
| J1 | Domino 3.5 mm 2 chân | trên `-` (GND), dưới `+` (5V) | Ngõ ra 5 V của UBEC hoặc mạch hạ áp |
| J2 | 4 domino 3.5 mm 2 chân ghép liền | trái sang phải: M3 S G, M2 S G, M4 S G, M1 S G | S: M3 GPIO14 (BR), M2 GPIO13 (FR), M4 GPIO12 (BL), M1 GPIO11 (FL). G: dây đất của ESC |
| J3 | 4 lỗ hàn dây | trên xuống: TXD, RXD, 5V, GND | MTF-01P. Thứ tự này là dây 4, 3, 2, 1 của cáp MTF-01P. TXD của MTF vào GPIO1, RXD của MTF nhận từ GPIO2 |
| J4 | 4 lỗ hàn dây | trái sang phải: SCL, SDA, 3V3, GND | BMP388/BMP390. Thứ tự này là dây 4, 3, 2, 1 trong ảnh `main/BMP388.png` |
| U1 | 2 rào cái 1x22 | J1 hàng trái, J3 hàng phải, chân 1 ở phía anten | ESP32-S3-DevKitC-1, hàn đủ 44 chân |
| U2 | Rào cái 1x8 | trên xuống: VCC GND SCL SDA XDA XCL AD0 INT | VCC +5V, SCL GPIO40, SDA GPIO41, INT GPIO42 |
| U3 | Rào cái 1x4 | trái sang phải: VCC GND SCL SDA | VCC +3V3, SCL GPIO47, SDA GPIO21 |
| D1 | LED 3 mm | trái `+`, phải `-` | LED báo nguồn 5 V |

## Thông số đi dây

- Đường tín hiệu 0.8 mm, đường nguồn (`+5V`, `+3V3`, `GND`) 1.2 mm. Mỗi đường giữ
  một độ rộng từ đầu đến cuối.
- Khoảng hở giữa hai net khác nhau ít nhất 0.35 mm. Nhỏ nhất đo được: 0.40 mm ở cả
  hai lớp. Vùng đồng GND cách net khác 0.5 mm. Đồng cách mép board ít nhất 0.5 mm.
- Không có góc 90°. Mỗi góc vuông được vát thành hai góc 135°, cạnh vát 1.5 mm.
  Chỗ rẽ nhánh là ngã ba chữ T.
- Via: khoan 0.6 mm, đường kính 1.2 mm, phủ mặt nạ. Có 8 via.
- Lỗ chân rào 1.0 mm (pad 1.8 đến 2.0 mm), lỗ LED 0.9 mm, lỗ domino 1.3 mm (pad
  2.4 mm), lỗ hàn dây cảm biến 1.0 mm (pad 2.0 mm).
- `make_all.py` dừng và không ghi file nếu DRC, kiểm tra khoảng cách 5 mm, kiểm tra
  góc hoặc kiểm tra độ rộng báo lỗi. Lần chạy cuối: DRC 0 lỗi, 15 net liền, vùng
  GND là một khối.
- Gerber đồng đã được đọc ngược bằng một script riêng và so với mô hình: diện tích
  đồng khớp, sai khác 0.00 mm² ở cả hai lớp.

## Lắp ráp

1. Hàn mặt dưới trước: U4 AMS1117, C1, C2, C3, C4, R1. Tên in ở silkscreen mặt dưới.
2. Hàn hai rào cái 1x22 cho ESP32. Cắm ESP32 vào trước khi hàn để hai hàng song song.
3. Hàn rào cái 1x8 cho GY-521, 1x4 cho OLED, LED, domino J1 và J2 (miệng domino
   quay ra mép board).
4. Hàn dây MTF-01P vào J3 và dây BMP388 vào J4.
5. Bắt trụ M2.5 vào H5, H6. Chiều cao trụ bằng chiều cao rào cái cộng phần nhựa
   của rào đực trên GY-521, thường khoảng 11 mm. Đo trên module thật.
6. Bắt board vào khung bằng 4 vít M3, bắt vít H2 trước khi cắm ESP32.

## Kiểm tra trước khi cấp nguồn

1. Chưa cắm module. Đo thông mạch GND giữa domino J1 `-`, chân G của J2, chân GND
   của J3, J4, rào GY-521, rào OLED và chân G của ESP32 (J1-22, J3-1, J3-21, J3-22).
2. Đo điện trở +5V với GND và +3V3 với GND: số đo phải tăng dần khi tụ nạp và không
   được gần 0 Ω.
3. Cấp 5 V vào J1. LED phải sáng. Đo 5 V ở J1-21 của rào ESP32, chân VCC rào GY-521,
   chân 5V của J3. Đo 3.3 V ở chân VCC rào OLED và chân 3V3 của J4.
4. Chỉ cắm GY-521, cấp nguồn. Đo SDA và SCL của GY-521 so với GND: phải khoảng 3.3 V.
   Nếu đo được gần 5 V thì đừng cắm ESP32.
5. Cắm đủ module, nạp firmware. Serial phải có dòng `[IMU] Doc theo xung INT GPIO42`
   với khoảng 50 xung/50 ms, `[MPU] WHO=0x68`, `[BMP388] OK`, và OLED hiện chữ.
6. Tháo cánh quạt. Chạy bước B2 trong TEST_PLAN để kiểm tra dấu pitch, roll, yaw.

## Đặt mạch

Tải `gerber/DroneFC_v3-gerber.zip` lên xưởng (ví dụ JLCPCB): 2 lớp, FR-4 1.6 mm,
1 oz. Lỗ chân và via là lỗ mạ (`PTH.drl`), lỗ vít M3 và lỗ trụ GY-521 là lỗ không mạ
(`NPTH.drl`). Mạch này cần lỗ mạ và via nên không làm được bằng ủi mực một mặt.

## Mở trong Altium Designer 21

1. File, Import Wizard, chọn "EAGLE Projects and Design Files", thêm
   `eagle/DroneFC_v3.sch` và `eagle/DroneFC_v3.brd`.
2. Mở PCB, chọn 4 cạnh viền rồi Design, Board Shape, Define Board Shape from
   Selected Objects.
3. Vùng GND là một polygon trên lớp Top. Altium cần đổ lại: Tools, Polygon Pours,
   Repour All. Vùng chặn đồng quanh lỗ vít và dưới anten nằm trên lớp tRestrict và
   bRestrict của EAGLE.
4. Đặt luật trong Design, Rules trước khi chạy DRC:

| Luật | Phạm vi | Giá trị |
|---|---|---|
| Electrical, Clearance | All, All | 0.35 mm |
| Electrical, Clearance (polygon) | InPolygon, All | 0.5 mm |
| Routing, Width | All | 0.8 mm |
| Routing, Width (ưu tiên cao hơn) | `InNet('GND') Or InNet('+5V') Or InNet('+3V3')` | 1.2 mm |
| Routing, Routing Via Style | All | khoan 0.6 mm, đường kính 1.2 mm |
| Routing, Routing Corners | All | 45 Degrees, setback 0.5 đến 1.5 mm |
| Manufacturing, Hole Size | All | min 0.6, max 3.5 mm |
| Plane, Polygon Connect Style | GND | Relief Connect, 4 nan, rộng 0.6 mm, khe 0.5 mm |

## Sinh lại file

```text
cd PCBDroneDesign/old/v3/tools
python make_all.py
```

Cần Python 3, matplotlib và shapely (`pip install shapely`). Sửa vị trí và đường
mạch trong `tools/layout.py`. Đơn vị mm, gốc ở góc trên trái, trục y hướng xuống,
nhìn từ mặt trên. Đường mạch ghi bằng đoạn ngang, dọc, 45°, kèm lớp `"F"` hoặc `"B"`.
`make_all.py` tự vát góc, đổ vùng GND, chạy các bước kiểm tra rồi mới ghi file.

## Chưa kiểm chứng

- Vị trí lỗ GY-521 lấy từ part Fritzing, chưa đo trên module thật. Các bản GY-521
  khác nhau vài phần mười mm. Đo tâm hai lỗ và hàng chân bằng thước kẹp trước khi đặt
  mạch. Nếu khác, sửa `GY_HOLE_DX`, `GY_HOLE_DY`, `GY_W`, `GY_H` trong `layout.py`.
- Khoảng cách 65 mm giữa hai lỗ đối diện theo số bạn đưa. Đo lại trên tấm F450.
- Khoảng cách hai hàng chân 22.86 mm là của DevKitC-1 chính hãng. Board clone có thể
  khác. Sửa `ROW` nếu cần.
- Kích thước OLED 27.3 x 27.8 mm và hàng chân cách mép 1.45 mm là thông số phổ biến.
- Footprint domino theo loại KF350 3.5 mm: lỗ 1.3 mm, thân sâu 7.6 mm. Đo chân domino
  thật.
- GY-521 vẫn lấy nguồn 5 V như v2. Muốn cấp từ AMS1117 thì đổi net chân VCC của U2
  sang `+3V3` và đi lại dây.
- Chưa import vào Altium, chưa lắp thử.
