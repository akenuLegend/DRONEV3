# Sơ đồ chân ESP32 của flight controller

**Board:** ESP32 DevKit V1 (ESP32 Classic)
**Phiên bản:** 1.5
**Cập nhật:** 2026-11-29

Tài liệu này là sơ đồ chân của flight controller `drone_alt_hold_1m`, gồm
MPU6050, OLED, bốn ESC, BMP388 và cảm biến quang/đo cao MicoAir MTF01P. GPS có
trên sơ đồ nối dây nhưng firmware hiện tại không dùng. NRF24L01 đã được loại bỏ.
ESP-NOW dùng radio tích hợp nên không chiếm chân SPI.

Chiều quay motor và cánh quạt trong bảng dưới đã được xác nhận đúng với drone
thật. Giá trị tham số của firmware nằm trong
[drone_alt_hold_1m/docs/PARAMETERS.md](../drone_alt_hold_1m/docs/PARAMETERS.md).

## 1. Bảng phân bổ GPIO

| Nhóm | Thiết bị/tín hiệu | GPIO | Ghi chú |
|---|---|---:|---|
| I2C-0 | MPU6050 SDA / SCL | **32 / 33** | 400 kHz, địa chỉ `0x68` |
| I2C-1 | BMP388 SDA / SCL | **21 / 22** | Chung bus OLED; địa chỉ `0x76` hoặc `0x77` |
| I2C-1 | OLED SSD1306 SDA / SCL | **21 / 22** | 400 kHz, địa chỉ `0x3C` |
| PWM | ESC M1, trước trái (FL), CW | **26** | LEDC channel 0 |
| PWM | ESC M2, trước phải (FR), CCW | **13** | LEDC channel 1 |
| PWM | ESC M3, sau phải (BR), CW | **14** | LEDC channel 2 |
| PWM | ESC M4, sau trái (BL), CCW | **27** | LEDC channel 3 |
| UART2 | GPS RX / TX | **16 / 17** | GPS TX vào ESP32 RX, ESP32 TX ra GPS RX |
| Input | GPS PPS | **4** | GPS PPS vào ESP32 |
| UART1 | MTF01P RX / TX | **19 / 23** | MTF TX vào ESP32 RX, ESP32 TX ra MTF RX |
| UART0 | USB/Serial RX0 / TX0 | **3 / 1** | Nạp code và Serial Monitor |

## 2. I2C

MPU6050 dùng I2C-0 riêng; BMP388 dùng chung I2C-1 với OLED:

### BMP388

BMP388 không cần GPIO mới. Đấu nối:

```text
BMP388 SDA  → ESP32 GPIO21
BMP388 SCL  → ESP32 GPIO22
BMP388 GND  → GND
BMP388 VCC  → 3V3 (hoặc VIN theo đúng thông số module)
```

- `CSB`: phải ở mức cao/3V3 để chọn I2C; module đang có điện trở kéo lên.
- `SDO`: chỉ chọn địa chỉ; theo lần đo hiện tại đang kéo lên nguồn nên dự kiến `0x77`.
  Nếu kéo xuống GND thì địa chỉ là `0x76`; xác nhận bằng I2C Scanner trước khi chốt code.
- `INT`: chưa cần cho chế độ đọc tuần tự. Nếu dùng ngắt data-ready, nối vào **GPIO25**.

Firmware đọc MPU6050 ở 1 kHz và chạy vòng điều khiển ở 250 Hz trên core 1.
BMP388 được đọc khoảng 45 lần mỗi giây trong task độ cao trên core 0. BMP388 và
OLED dùng chung bus nên được bảo vệ bằng mutex, và việc đọc BMP không chặn vòng MPU.

```cpp
// MPU6050 trên Wire
Wire.begin(32, 33, 400000);

// OLED trên controller I2C thứ hai
TwoWire I2C_OLED = TwoWire(1);
I2C_OLED.begin(21, 22, 400000);

// BMP388 dùng chung I2C_OLED (địa chỉ theo I2C Scanner: 0x76 hoặc 0x77)
// bmp.begin_I2C(BMP_ADDR, &I2C_OLED);
```

## 3. PWM cho ESC

| Tham số | Giá trị |
|---|---:|
| Tần số PWM | 200 Hz |
| Độ phân giải | 16 bit |
| Dải hiệu chuẩn ESC | 1000–2000 µs |
| Idle output | 1000 µs |
| Motor floor khi bay | `MOTOR_MIN_US` |
| Hover mặc định | `HOVER_DEFAULT` |
| Miền hover chỉnh từ sender | `HOVER_MIN_ALLOWED` đến `HOVER_MAX_ALLOWED` |

Giá trị của các hằng số trên nằm trong
[PARAMETERS.md](../drone_alt_hold_1m/docs/PARAMETERS.md).

`main/cali/cali.ino` khai báo `escPin1..4` theo thứ tự `13, 26, 27, 14`,
khác thứ tự M1–M4 của firmware bay (`26, 13, 14, 27`). Sketch calibration
vẫn hiệu chuẩn được cả bốn ESC, nhưng không dùng tên `escPin1..4` để suy ra
vị trí motor.

## 4. MTF01P trên UART1

GPIO19/23 được giải phóng sau khi bỏ NRF24L01, là GPIO hai chiều, không phải
chân strapping và không xung đột với GPS, I2C, ESC hay UART0.

```text
ESP32 GPIO19 (RX1)  ←  MTF01P TX
ESP32 GPIO23 (TX1)  →  MTF01P RX
ESP32 5V            →  MTF01P 5V/VCC
ESP32 GND           ↔  MTF01P GND
```

Thông số và khởi tạo:

- UART `115200 baud, 8N1`, dữ liệu khoảng 100 Hz.
- Logic UART LVTTL 3,3 V: có thể nối trực tiếp với ESP32.
- Cảm biến phải được cấp **5 V** (không cấp từ chân 3V3), công suất khoảng 500 mW.
- Cảm biến phải đặt ở giao thức **Micolink**. Firmware parse tin nhắn 0x51 trong task độ cao trên core 0, không chặn vòng điều khiển.
- Nếu UART không có byte nào trong `MTF_UART_RECOVERY_MS`, firmware tự mở lại UART1.

### Phương án thay thế

Nếu **không dùng GPS**, có thể chuyển MTF01P sang UART2:

```text
GPIO16 (RX2)  ←  MTF01P TX
GPIO17 (TX2)  →  MTF01P RX
```

Không nên dùng GPIO2/15 cho flight controller. Đây là chân strapping được đọc
trong lúc reset; mức idle HIGH của UART hoặc điện trở kéo trên MTF01P có thể làm
ESP32 boot lỗi hoặc nạp firmware không ổn định. Chỉ dùng khi đã kiểm tra trên
đúng board và có thể ngắt cảm biến lúc nạp/cứu firmware.

## 5. GPS trên UART2 (firmware chưa dùng)

| Tín hiệu | GPIO ESP32 | Kết nối |
|---|---:|---|
| RX2 | **16** | GPS TX vào ESP32 |
| TX2 | **17** | ESP32 ra GPS RX |
| PPS | **4** | GPS PPS vào ESP32 |

```cpp
HardwareSerial gpsSerial(2);
gpsSerial.begin(115200, SERIAL_8N1, 16, 17);
```

Baud phải khớp cấu hình module u-blox; nhiều module mặc định 9600 baud, còn
cấu hình bay có thể dùng 115200 baud.

## 6. GPIO dự phòng và chân cần tránh

### Dự phòng ưu tiên

- **GPIO34:** chỉ input, ADC1. Đề xuất cho cầu chia áp đo pin vì ADC1 vẫn đọc được khi Wi‑Fi chạy. Phần cứng chưa có.
- **GPIO18:** GPIO hai chiều, không phải strapping; dự phòng.
- **GPIO25:** dành cho BMP388 `INT` nếu dùng ngắt; nếu không dùng vẫn có thể để dự phòng.
- **GPIO5:** được giải phóng từ NRF24L01 nhưng vẫn là chân strapping, nên tránh
  nếu còn lựa chọn khác.

### Hạn chế phần cứng

| GPIO | Hạn chế |
|---|---|
| **0, 2, 5, 12, 15** | Chân strapping; thiết bị ngoài có thể làm sai chế độ boot |
| **1, 3** | UART0 cho nạp code và Serial Monitor |
| **6–11** | Kết nối SPI flash trên module; không sử dụng |
| **34–39** | Chỉ input, không có pull-up/pull-down nội; chỉ phù hợp làm UART RX |
| **20, 24, 28–31** | Không tồn tại như GPIO khả dụng trên ESP32 Classic |

GPIO ADC2 vẫn dùng bình thường cho UART/PWM số khi Wi‑Fi hoạt động; chỉ việc
đọc ADC2 ở chế độ analog bị xung đột với Wi‑Fi.

## 7. Sơ đồ kết nối nhanh

```text
ESP32 DevKit V1
├─ MPU6050 : SDA 32, SCL 33
├─ OLED    : SDA 21, SCL 22
├─ BMP388  : SDA 21, SCL 22, INT tùy chọn GPIO25
├─ ESC M1  : GPIO26 (FL, CW)      ─┐
├─ ESC M2  : GPIO13 (FR, CCW)      ├─ PWM 200 Hz
├─ ESC M3  : GPIO14 (BR, CW)       │
├─ ESC M4  : GPIO27 (BL, CCW)     ─┘
├─ GPS     : RX16, TX17, PPS4
└─ MTF01P  : RX19, TX23, 5V, GND
```

## 8. Checklist trước khi cấp nguồn

1. Xác nhận đúng chân VCC/GND/TX/RX trên MTF01P; không chỉ dựa vào màu dây.
2. Đảm bảo MTF01P nhận **5 V**; BMP388 cấp theo thông số module (ưu tiên 3V3).
3. Nối chung GND giữa ESP32, cảm biến và nguồn.
4. Kiểm tra TX/RX đấu chéo.
5. Tháo cánh quạt khi thử UART và kiểm tra frame ở 115200 baud.
6. Kiểm tra telemetry: số overrun của vòng điều khiển không tăng khi MTF01P đang gửi dữ liệu.
7. Quét I2C xác nhận BMP388 xuất hiện ở `0x76` hoặc `0x77`, đồng thời kiểm tra CSB ở mức cao.
8. Chỉ đưa BMP388/optical flow/range vào điều khiển sau khi dữ liệu ổn định.

## Tài liệu tham khảo

- [Bosch BMP388 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf)
- [DFRobot SEN0371 BMP388](https://wiki.dfrobot.com/sen0371/)
- [MicoAir MTF01P](https://micoair.com/optical_range_sensor_mtf-01p/)
- [Giải mã bản tin Micolink](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/)
- [Arduino ESP32 HardwareSerial](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/serial.html)
- [ESP32 GPIO và chân strapping](https://docs.espressif.com/projects/esp-idf/en/v5.1.5/esp32/api-reference/peripherals/gpio.html)
