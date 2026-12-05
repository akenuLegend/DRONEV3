# Sơ đồ chân ESP32-S3 của flight controller

**Board:** ESP32-S3-DevKitC-1, 44 chân (hai hàng J1 và J3, mỗi hàng 22 chân)
**Firmware:** `drone_alt_hold_1m`, cấu hình `0xA41F1208` trở đi
**Mạch in:** `PCBDroneDesign/v4` (một lớp)
**Phiên bản:** 3.0
**Cập nhật:** 2026-12-06

Tài liệu này là sơ đồ chân của flight controller `drone_alt_hold_1m`, gồm
MPU6050 (GY-521), OLED, bốn ESC, BMP388 và cảm biến quang/đo cao MicoAir
MTF01P. GPS đã bỏ khỏi sơ đồ và mạch in. ESP-NOW dùng radio tích hợp nên không
chiếm chân.

Bản cho ESP32 DevKit V1 (classic) dùng tới cấu hình `0xA41F1206`. Firmware cũ
nằm ở `drone_alt_hold_1m/backup/drone_alt_hold_1m_cfgA41F1206_esp32classic.ino.orig`,
sơ đồ chân cũ nằm trong lịch sử git của file này. Bộ chân 2.0 (cấu hình
`0xA41F1207`, mạch v2 và v3) cũng nằm trong lịch sử git.

Chiều quay motor và cánh quạt trong bảng dưới đã được xác nhận đúng với drone
thật. Giá trị tham số của firmware nằm trong
[drone_alt_hold_1m/docs/PARAMETERS.md](../drone_alt_hold_1m/docs/PARAMETERS.md).

## 1. Bảng phân bổ GPIO

Cột "Chân" là vị trí trên header của DevKitC-1. Chân 1 nằm ở đầu anten, chân 22
ở đầu cổng USB. J1 là hàng có chân 3V3 và 5V, J3 là hàng có TX/RX.

| Nhóm | Thiết bị/tín hiệu | GPIO | Chân | Ghi chú |
|---|---|---:|---|---|
| I2C-0 | MPU6050 SCL | **41** | J3-7 | 400 kHz, địa chỉ `0x68` |
| I2C-0 | MPU6050 SDA | **40** | J3-8 | |
| Input | MPU6050 INT | **39** | J3-9 | Xung data-ready 1 kHz |
| I2C-1 | BMP388 và OLED SCL | **1** | J3-4 | |
| I2C-1 | BMP388 và OLED SDA | **2** | J3-5 | |
| PWM | ESC M1, trước trái (FL), CW | **11** | J1-17 | LEDC kênh 0 |
| PWM | ESC M4, sau trái (BL), CCW | **12** | J1-18 | LEDC kênh 3 |
| PWM | ESC M2, trước phải (FR), CCW | **13** | J1-19 | LEDC kênh 1, giữ số chân cũ |
| PWM | ESC M3, sau phải (BR), CW | **14** | J1-20 | LEDC kênh 2, giữ số chân cũ |
| UART1 | MTF01P TX, vào ESP32 RX | **21** | J3-18 | 115200, Micolink |
| UART1 | MTF01P RX, từ ESP32 TX | **47** | J3-17 | |
| UART0 | Serial log và nạp code | **43 / 44** | J3-2 / J3-3 | Nối sẵn với cổng USB ghi "UART" |
| Nguồn | 5 V vào board | 5V | J1-21 | Từ domino nguồn trên mạch in |
| Nguồn | GND | G | J1-22 | Mạch v4 chỉ nối GND qua chân này. J3-1, J3-21, J3-22 nối GND bên trong DevKitC-1 |

## 2. Vì sao chọn các chân này

Bộ chân 3.0 được chọn cùng mạch in một lớp `PCBDroneDesign/v4`. Mục tiêu là đi
hết dây trên một lớp đồng mà không cần dây nối hay cầu 0 Ω, khi vẫn hàn đủ 44
chân của DevKitC-1. Hàng J1 nằm sát mép trái board, nên tín hiệu ở J1 chỉ ra
được giữa hai hàng chân rồi xuống đầu USB. Hàng J3 quay vào giữa board, nơi đặt
cảm biến. Cách chọn:

- ESC giữ J1-17 đến J1-20 (GPIO11 đến 14). Bốn đường này cùng 5V (J1-21) và GND
  (J1-22) đi xuống đầu USB rồi ra mép sau, nơi đặt domino ESC.
- MPU6050 dùng J3-7, J3-8, J3-9 theo thứ tự SCL, SDA, INT từ trên xuống. Header
  GY-521 cũng có SCL, SDA rồi INT từ trên xuống, nên ba đường đi thẳng vào cạnh
  trái header mà không cắt nhau. Bộ chân 2.0 có thứ tự ngược lại (INT, SDA, SCL).
- I2C-1 dùng hai chân tín hiệu trên cùng J3-4, J3-5. Bus đi dọc phía mũi drone,
  phía trên mọi đường khác, tới BMP388 và OLED.
- MTF01P dùng hai chân tín hiệu dưới cùng J3-17, J3-18. Lỗ hàn MTF01P nằm ngay
  dưới GY-521, cạnh đường 5V mà cảm biến này cần.

Các chân mới đều nằm trong danh sách dự phòng của bộ chân 2.0 hoặc đã dùng ở bộ
2.0. Không chân nào là strapping, USB, UART0, flash, PSRAM hay LED RGB (mục 6).

Cả ba bus (I2C-0, I2C-1, UART1) đi qua ma trận GPIO của S3, nên chân nào cũng
dùng được cho ngoại vi nào. Chỉ ADC là gắn cố định với chân.

## 3. I2C

MPU6050 dùng I2C-0 riêng. BMP388 và OLED dùng chung I2C-1, firmware bảo vệ bus
này bằng mutex.

```cpp
Wire.begin(40, 41, 400000);          // MPU6050 (SDA, SCL)
TwoWire I2C_AUX(1);
I2C_AUX.begin(2, 1, 400000);         // BMP388 + OLED (SDA, SCL)
```

### MPU6050 (GY-521)

```text
GY-521 VCC → 3V3 từ AMS1117 trên mạch v4 (module có LDO riêng, chạy được từ 3,3 V)
GY-521 GND → GND
GY-521 SCL → GPIO41
GY-521 SDA → GPIO40
GY-521 INT → GPIO39
GY-521 XDA, XCL, AD0 → không nối (AD0 kéo xuống trên module, địa chỉ 0x68)
```

Firmware cấu hình chân INT của MPU6050 phát xung 50 us mỗi khi có mẫu mới, tức
1000 lần mỗi giây. Vòng lặp trên core 1 ngủ tới khi ngắt trên GPIO39 báo có mẫu
rồi mới đọc. Bản classic tự đếm 1000 us bằng `micros()`. Đồng hồ của MPU6050
và ESP32 lệch nhau một chút, nên cách cũ thỉnh thoảng đọc một mẫu hai lần hoặc
bỏ sót một mẫu. Lúc khởi động firmware đếm xung trong 50 ms. Nếu ít hơn 40 xung
(chân INT chưa nối), firmware in cảnh báo và quay về cách đếm `micros()`.

### BMP388

```text
BMP388 SDA → GPIO2
BMP388 SCL → GPIO1
BMP388 VCC → 3V3 từ AMS1117 trên mạch in
BMP388 GND → GND
```

- `CSB` phải ở mức cao để chọn I2C. Module đang có điện trở kéo lên.
- `SDO` chọn địa chỉ: kéo lên là `0x77`, kéo xuống là `0x76`. Firmware thử cả hai.
- `INT` của BMP388 không dùng.

### OLED SSD1306 0.96 inch

Mạch v4 cắm OLED xoay 180 độ: nhìn từ trên xuống, hàng chân ở mép dưới, thứ tự
từ trái sang phải là `SDA SCL GND VCC`. Firmware quay hình bằng
`setRotation(OLED_ROTATION)` với `OLED_ROTATION` 2, nên chữ vẫn đọc xuôi khi
nhìn từ đuôi drone. Mạch v2, v3 cắm OLED đúng chiều, cần `OLED_ROTATION` 0.

```text
OLED VCC → 3V3
OLED GND → GND
OLED SCL → GPIO1
OLED SDA → GPIO2
```

## 4. PWM cho ESC

| Tham số | Giá trị |
|---|---:|
| Tần số PWM | 200 Hz (`ESC_PWM_HZ`) |
| Độ phân giải | 14 bit (`ESC_PWM_BITS`), 0,31 us mỗi bước ở 200 Hz |
| Dải hiệu chuẩn ESC | 1000–2000 µs |
| Idle output | 1000 µs |
| Motor floor khi bay | `MOTOR_MIN_US` |
| Hover mặc định | `HOVER_DEFAULT` |
| Miền hover chỉnh từ sender | `HOVER_MIN_ALLOWED` đến `HOVER_MAX_ALLOWED` |

LEDC của ESP32-S3 chỉ có chế độ low-speed và tối đa 14 bit. Bản classic dùng
16 bit. Ở 200 Hz, 14 bit cho khoảng 3277 bước trong dải 1000–2000 us, mịn hơn
nhiều so với độ phân giải của ESC. `static_assert` trong firmware chặn biên dịch
nếu `ESC_PWM_HZ` cao tới mức chu kỳ PWM ngắn hơn `ESC_MAX_US` cộng 500 us.

`main/cali/cali.ino` dùng cùng bốn chân, và OLED ở SDA 2, SCL 1, xoay 180 độ như mạch v4. Từ bản S3, `escPin1..4` trùng thứ tự
M1–M4: 11, 13, 14, 12.

## 5. MTF01P trên UART1

```text
ESP32 GPIO21 (RX1) ←  MTF01P TX
ESP32 GPIO47 (TX1) →  MTF01P RX
5V                 →  MTF01P 5V/VCC
GND                ↔  MTF01P GND
```

- UART `115200 baud, 8N1`, dữ liệu khoảng 100 Hz.
- Logic UART 3,3 V, nối trực tiếp với ESP32-S3.
- Cảm biến phải được cấp **5 V**, công suất khoảng 500 mW.
- Cảm biến phải đặt ở giao thức **Micolink**. Firmware parse tin nhắn 0x51 trong task độ cao trên core 0.
- Nếu UART không có byte nào trong `MTF_UART_RECOVERY_MS`, firmware tự mở lại UART1.
- GPIO21 và GPIO47 không phải chân strapping trên S3, nên mức idle của UART không ảnh hưởng lúc boot.

## 6. GPIO dự phòng và chân cần tránh

### Dự phòng

- **GPIO4 đến GPIO10** (J1-4 đến J1-7, J1-12, J1-15, J1-16): ADC1, đọc được khi
  WiFi chạy. Đề xuất GPIO4 cho cầu chia áp đo pin. Phần cứng chưa có. Mạch v4
  hàn rào cái ở các vị trí này nhưng không có đường mạch tới chúng.
- **GPIO15 đến GPIO18** (J1-8 đến J1-11): GPIO thường, không phải strapping.
- **GPIO42** (J3-6): GPIO thường. Đây cũng là chân JTAG MTMS, chỉ có tác dụng JTAG khi bật bằng eFuse.
- GPIO39, 40, 41 (MPU6050) cũng là chân JTAG MTCK, MTDO, MTDI. Chúng chỉ là JTAG khi bật bằng eFuse, mặc định là GPIO thường.

### Hạn chế phần cứng

| GPIO | Hạn chế |
|---|---|
| **0, 3, 45, 46** | Chân strapping; thiết bị ngoài có thể làm sai chế độ boot |
| **19, 20** | USB D- / D+ của cổng USB native |
| **43, 44** | UART0, nối với chip USB-UART của cổng "UART" |
| **26 đến 32** | Nối flash trong module, không ra header |
| **35, 36, 37** | Nối PSRAM octal trên các bản N8R8, N16R8. Tránh dùng để firmware chạy trên mọi bản |
| **38** | LED RGB trên DevKitC-1 v1.1 |
| **48** | LED RGB trên DevKitC-1 v1.0 |

## 7. Sơ đồ kết nối nhanh

```text
ESP32-S3-DevKitC-1
├─ MPU6050 : SCL 41, SDA 40, INT 39, VCC 3V3
├─ OLED    : SCL 1, SDA 2, VCC 3V3, cắm xoay 180 độ
├─ BMP388  : SCL 1, SDA 2, VCC 3V3
├─ ESC M1  : GPIO11 (FL, CW)      ─┐
├─ ESC M2  : GPIO13 (FR, CCW)      ├─ PWM 200 Hz, 14 bit
├─ ESC M3  : GPIO14 (BR, CW)       │
├─ ESC M4  : GPIO12 (BL, CCW)     ─┘
└─ MTF01P  : RX1 = GPIO21, TX1 = GPIO47, 5V, GND
```

## 8. Checklist trước khi cấp nguồn

1. Xác nhận đúng chân VCC/GND/TX/RX trên MTF01P; không chỉ dựa vào màu dây.
2. Đảm bảo MTF01P nhận **5 V**; BMP388 và OLED nhận 3,3 V.
3. Nối chung GND giữa ESP32-S3, cảm biến và nguồn.
4. Kiểm tra TX/RX đấu chéo.
5. Tháo cánh quạt khi thử UART và kiểm tra frame ở 115200 baud.
6. Khi khởi động, Serial phải có dòng `[IMU] Doc theo xung INT GPIO39`. Nếu thấy `CANH BAO: chi thay ... xung INT`, kiểm tra dây INT.
7. Kiểm tra telemetry: số overrun của vòng điều khiển không tăng khi MTF01P đang gửi dữ liệu.
8. Quét I2C xác nhận BMP388 ở `0x76` hoặc `0x77` và OLED ở `0x3C`.

## Tài liệu tham khảo

- [ESP32-S3-DevKitC-1 v1.1, header và kích thước](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)
- [ESP32-S3 GPIO và chân strapping](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/gpio.html)
- [Bosch BMP388 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf)
- [MicoAir MTF01P](https://micoair.com/optical_range_sensor_mtf-01p/)
- [Giải mã bản tin Micolink](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/)
- [Arduino ESP32 HardwareSerial](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/serial.html)
