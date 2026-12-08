# drone_alt_hold_1m

Firmware cho quadcopter X dùng ESP32-S3-DevKitC-1 (44 chân). Drone tự cất cánh, giữ khoảng cách
**0,50 m** từ đáy drone tới mặt đất và giữ vị trí ngang bằng optical flow. Sau đó
drone hạ cánh có điều khiển khi nhận lệnh hoặc khi gặp sự cố.

| Mục | Giá trị hiện hành |
|---|---|
| Cấu hình | `FLIGHT_CONFIG_SIGNATURE = 0xA41F1220` |
| Vi điều khiển | ESP32-S3-DevKitC-1. Bản ESP32 classic dừng ở `0xA41F1206` |
| Telemetry | v7, 249 byte (sender phải nạp cùng phiên bản) |
| Độ cao giữ | `ALT_TARGET_M = 1.00` m, đo từ đáy drone |
| Trần an toàn | `ALT_MAX_M = 1.00` m |
| Nạp firmware | USB lần đầu, sau đó drone nạp được qua WiFi riêng `DroneOTA` (OTA) |
| Trạng thái thử nghiệm | Mới biên dịch. Chưa chạy bước nào của [TEST_PLAN](docs/TEST_PLAN.md) trên bản này |

Thư mục gồm:

- `drone_alt_hold_1m.ino`: toàn bộ flight controller.
- `sender_1m/sender_1m.ino`: trạm phát ESP-NOW, nhận lệnh qua Serial Monitor.
- `docs/`: tài liệu kỹ thuật, xem mục cuối.
- `tools/gen_params.py`: sinh bảng tham số từ code và kiểm tra tài liệu.
- `tools/serial_log.py`: thay Serial Monitor, vừa gõ lệnh vừa lưu Serial ra file `.txt` trong `logs/`.
- `logs/`: các file log do `serial_log.py` tạo ra.
- `backup/`: các bản firmware và tài liệu cũ, gồm cấu hình `0xA41F1122`, `0xA41F1202` đến `0xA41F1205` và bản ESP32 classic cuối cùng `0xA41F1206`. Arduino không biên dịch thư mục này.

## Phần cứng và chân nối

| Thiết bị | ESP32-S3 | Ghi chú |
|---|---|---|
| ESC M1, trước trái, CW | GPIO11 | LEDC kênh 0 |
| ESC M2, trước phải, CCW | GPIO13 | LEDC kênh 1 |
| ESC M3, sau phải, CW | GPIO14 | LEDC kênh 2 |
| ESC M4, sau trái, CCW | GPIO12 | LEDC kênh 3 |
| MPU6050 SDA / SCL | GPIO40 / GPIO41 | I2C-0, 400 kHz, `0x68` |
| MPU6050 INT | GPIO39 | Xung data-ready, vòng lặp đọc IMU theo xung này |
| BMP388 SDA / SCL | GPIO2 / GPIO1 | I2C-1, `0x77` hoặc `0x76` |
| OLED SSD1306 SDA / SCL | GPIO2 / GPIO1 | I2C-1 chung với BMP388, `0x3C`. Cắm xoay 180 độ, `OLED_ROTATION` 2 |
| MTF01P TX, vào ESP32 RX | GPIO21 | UART1, 115200, Micolink |
| MTF01P RX, từ ESP32 TX | GPIO47 | MTF01P cấp 5 V |

Từ `0xA41F1208` chân cảm biến được chọn cho mạch in một lớp
[PCBDroneDesign/v4/](../PCBDroneDesign/v4/README.md). Chân ESC giữ nguyên. Lý do
từng chân nằm trong [main/PIN_MAPPING.md](../main/PIN_MAPPING.md). Mạch v2 và v3
dùng bộ chân của `0xA41F1207`, nên không chạy đúng với firmware này.

Chiều quay motor và cánh quạt ở bảng trên đã được xác nhận đúng với drone thật.
Mixer trong code dùng đúng quy ước này:

```text
M1 (FL, CW)  = T + P + R + Y        M2 (FR, CCW) = T + P - R - Y
M4 (BL, CCW) = T - P + R - Y        M3 (BR, CW)  = T - P - R + Y
```

ESC chạy PWM 200 Hz, 1000 đến 2000 us, độ phân giải 14 bit. ESC phải được hiệu
chuẩn trước bằng `main/cali/cali.ino`. Từ bản S3, `escPin1..4` trong sketch đó
trùng thứ tự M1 đến M4. Sơ đồ chân đầy đủ, kể cả chân dự phòng, nằm trong
[main/PIN_MAPPING.md](../main/PIN_MAPPING.md).

`MTF_SENSOR_TO_DRONE_BOTTOM_M = 0.12` m là khoảng cách từ mặt đo của MTF01P tới
điểm thấp nhất của drone. Code chỉ dùng giá trị này trước khi calibration độ cao
xong. Sau calibration, mặt đất lúc khởi động được lấy làm mốc 0. Nếu sửa cơ khí,
đo lại giá trị này.

## Build và nạp

Drone dùng board `ESP32S3 Dev Module`, FQBN `esp32:esp32:esp32s3`, giữ mọi tùy
chọn mặc định (flash 4 MB, partition Default, PSRAM tắt, USB CDC On Boot tắt).
Firmware có `#error` nếu build cho chip khác. Sender vẫn là ESP32 classic,
FQBN `esp32:esp32:esp32`, và không phải sửa. Thư viện cần có: Adafruit GFX,
Adafruit SSD1306 (kèm Adafruit BusIO). Từ `0xA41F1206`, BMP388 dùng driver thanh
ghi trong firmware, không cần thư viện Adafruit BMP3XX nữa.

```sh
arduino-cli compile --fqbn esp32:esp32:esp32s3 drone_alt_hold_1m
arduino-cli compile --fqbn esp32:esp32:esp32 drone_alt_hold_1m/sender_1m
```

DevKitC-1 có hai cổng USB. Nạp và xem Serial qua cổng ghi **UART**. Cổng ghi
**USB** là USB native của chip; firmware không dùng cổng này cho Serial.

Sender chỉ nhận gói từ MAC drone ghi sẵn trong `sender_1m.ino`. Board S3 mới có
MAC khác, nên firmware đặt MAC WiFi của drone bằng MAC board classic cũ
(`DRONE_FIXED_MAC`, `DRONE_STA_MAC`). Nhờ vậy không phải nạp lại sender. Đừng bật
board classic cũ cùng lúc với drone S3, vì hai board sẽ trùng MAC.

Trước khi nạp, kiểm tra trên cả hai sketch:

- `peerMac` của drone là MAC của sender, và `peerMac` của sender là MAC của drone.
- `WIFI_CHANNEL` giống nhau.
- `espnowPmk` và `espnowLmk` giống nhau từng byte. Khóa mẫu trong code chỉ để bring-up, hãy thay bằng 16 byte riêng.

Lần đầu nạp cả hai board qua USB. Những lần sau, drone nạp được qua WiFi:
gõ `8 OTA YES` trên sender, nối laptop vào WiFi `DroneOTA`, rồi chọn cổng mạng
`drone-1m` trong Arduino IDE và bấm Upload. Hướng dẫn từng bước, cách xử lý tường
lửa và các trường hợp vẫn phải dùng USB nằm trong
[docs/UPLOAD_AND_LOG.md](docs/UPLOAD_AND_LOG.md).

Sau khi đổi bất kỳ hằng số nào: đổi `FLIGHT_CONFIG_SIGNATURE`, chạy
`python tools/gen_params.py` để sinh lại [docs/PARAMETERS.md](docs/PARAMETERS.md),
rồi chạy `python tools/gen_params.py --check`.

## Vận hành

1. Bật sender trước, rồi bật drone trên mặt phẳng ngang, MTF01P nhìn xuống sàn có vân. Giữ yên khoảng 5 giây cho calibration IMU và độ cao.
2. Chờ Serial báo `cfg=0xA41F1207`, `[IMU] Doc theo xung INT GPIO42`, `[ALT] CAL OK` và `[POS] Moc calib da khoa`.
3. Gõ `1` để ARM. Drone kiểm tra pre-arm 2 giây rồi vào ARMED_IDLE, motor quay ở `MOTOR_MIN_US`. Nếu không có lệnh TAKEOFF trong 15 giây, drone tự DISARM.
4. Gõ `2` để cất cánh. Drone tự lên 0,50 m rồi giữ độ cao và vị trí.
5. Gõ `3` để hạ cánh. Drone hạ chậm, chạm đất, giảm motor rồi DISARM.

Lệnh gõ vào Serial của sender (115200 baud, gửi kèm newline), qua Serial Monitor hoặc `tools/serial_log.py`:

| Số | Lệnh chữ | Tác dụng |
|---:|---|---|
| `0` | `STATUS` | In telemetry mới nhất |
| `1` | `ARM` | Bắt đầu pre-arm 2 giây |
| `2` | `TAKEOFF` | Cất cánh và giữ 0,50 m cùng vị trí ngang |
| `3` | `LAND` | Hạ cánh có điều khiển |
| `4` | `DISARM` | Chỉ có hiệu lực ở ARMED_IDLE hoặc khi đã ở đất |
| `5 1450` | `HOVER 1450` | Đổi ga hover trong RAM, chỉ khi DISARMED, trong khoảng `HOVER_MIN_ALLOWED` đến `HOVER_MAX_ALLOWED` |
| `7` | `OLED LIVE` | Bật hoặc tắt OLED trực tiếp. Chỉ khi DISARMED. Mặc định bật mỗi lần khởi động |
| `8 OTA YES` | `OTA YES` | Bật WiFi `DroneOTA` để nạp firmware. Chỉ khi DISARMED. Drone từ chối ARM cho đến khi nạp xong hoặc hết `OTA_WINDOW_MS` |
| `9` | `KILL YES` | Tắt motor khẩn cấp và khóa đến khi reset board |
| `?` | `HELP` | In bảng lệnh |

`KILL` cắt lực đẩy ngay, nên chỉ dùng khi có nguy hiểm trực tiếp. Hạ cánh bình
thường dùng `LAND`.

### Ghi log để phân tích

Serial Monitor của Arduino IDE không lưu log. Dùng script thay cho nó, chạy từ
`d:\drovev3` sau khi đã đóng Serial Monitor:

```text
cd d:\drovev3
python drone_alt_hold_1m/tools/serial_log.py COM5
```

Gõ lệnh trong cửa sổ đó như trong Serial Monitor. Mỗi lần chạy tạo một file
`.txt` mới trong `logs/`, không xóa file cũ. Log chỉ nằm trên laptop. Cách dùng
đầy đủ, kể cả ghi Serial của drone, nằm trong mục 5 của
[docs/UPLOAD_AND_LOG.md](docs/UPLOAD_AND_LOG.md). Khi cần phân tích, gửi file
`.txt` của chuyến đó.

### Đọc OLED

OLED có hai trang. Biến `oledLive` chọn trang, và lệnh `7` trên sender đổi
trang khi drone đang DISARMED. Mỗi lần khởi động, drone quay về giá trị
`OLED_LIVE_DEFAULT`, hiện là 1, tức trang trực tiếp.

Trang trực tiếp cập nhật mỗi `OLED_MS` ở mọi trạng thái, kể cả khi đang cất cánh,
giữ độ cao và hạ cánh. Nó dùng để xem góc và motor khi thử bằng tay:

| Dòng | Ý nghĩa |
|---|---|
| `LIVE TAKEOFF T1490` | Mode và ga chung, µs |
| `Z 0.42 SP 0.80 L` | Độ cao, setpoint (m), link (`L` có, `X` mất) |
| `P -1.8 R +5.5` | Pitch và roll, độ |
| `Y  -3.4 VZ+0.09` | Heading yaw (độ) và vận tốc đứng (m/s) |
| `M1 1482  M2 1558` | Motor trước trái và trước phải, µs |
| `M4 1432  M3 1515` | Motor sau trái và sau phải, µs. Bố trí giống vị trí thật trên khung |
| `CONTROLLED_ASC H` | Pha cất hoặc hạ cánh. `H` là giữ vị trí đang chạy, `F` là flow tốt |
| `POS UNSAFE` | Lý do của mode hiện tại, cùng bảng mã `WHY` bên dưới |

Từ `0xA41F1218` có thêm trang thử dấu flow. Trang này tự hiện thay hai trang kia
khi drone DISARMED và được cầm cao hơn `FLOW_TEST_LIFT_ALT_M`. Nó cộng dồn vận tốc
flow theo trục thân (không xoay theo yaw) và về 0 khi đặt drone xuống thấp hơn
`FLOW_TEST_RESET_ALT_M`:

| Dòng | Ý nghĩa |
|---|---|
| `THU DAU FLOW  Q:104` | Tên trang và quality flow |
| `TIEN 0.48m` | Quãng đường theo trục mũi. `TIEN` là về phía mũi (M1, M2), `LUI` là về phía đuôi. `----` khi dưới `FLOW_TEST_SHOW_MIN_M` |
| `PHAI 0.02m` | Quãng đường theo trục ngang. `PHAI` là về phía M2, M3, `TRAI` là về phía M1, M4 |
| `v +0.25/+0.01 m/s` | Vận tốc flow tiến/phải lúc này. `X` ở cuối là flow không còn mới |

Đưa drone về phía mũi mà OLED hiện `LUI`, hoặc sang phải mà hiện `TRAI`, nghĩa là
dấu flow sai. Đừng bay khi dấu flow sai.

Từ `0xA41F1219`, nếu giữ yên drone `MOTOR_PREVIEW_LOCK_S` trên trang thử dấu flow,
firmware chốt mốc gồm vị trí, độ cao và hướng, rồi chuyển sang trang thử motor.
Trang này chạy chuỗi điều khiển bay thật: giữ vị trí, PID góc, giữ hướng và mixer.
Phần giữ cao chỉ có khâu P, cùng hằng số `ALT_*`. Motor không quay, ESC vẫn ở
`IDLE_THROTTLE`. Sender nhận cùng các giá trị này, kèm lý do `THU MOTOR (ao)`.

| Dòng | Ý nghĩa |
|---|---|
| `THU MOTOR ao  Q:104` | Tên trang và quality flow. `ao` là giá trị tính, motor không quay |
| `TIEN 30cm->LUI  1.9` | Lệch theo trục mũi so với mốc, rồi hướng và góc (độ) mà giữ vị trí muốn nghiêng để kéo về |
| `PHAI 10cm->TRAI 0.6` | Lệch theo trục ngang và góc nghiêng kéo về |
| `CAO  12cm->GA  -16` | Cao hơn (`CAO`) hoặc thấp hơn (`THAP`) mốc, và ga cộng thêm so với hover, µs |
| `XOAY  +0d->Y   +0` | Yaw lệch so với mốc, dương là mũi quay sang trái, và lệnh yaw PID |
| `M1 1503    M2 1515` | Motor trước trái và trước phải, µs |
| `M4 1443    M3 1455` | Motor sau trái và sau phải, µs |
| `P +0.4 R -0.2 G1479` | Pitch, roll hiện tại và ga chung |

Khi drone nằm ngang mà lệch về phía mũi, hai motor trước (M1, M2) phải cao hơn hai
motor sau để ngóc mũi và lùi về. Lệch sang phải thì M2, M3 cao hơn M1, M4. Cầm
cao hơn mốc thì `GA` âm, thấp hơn thì `GA` dương. Phải giữ thân gần ngang, vì
nghiêng tay vài độ đã tạo lệnh PID góc lớn hơn lệnh kéo về vị trí. Đặt drone thấp
hơn `FLOW_TEST_RESET_ALT_M` thì mốc bị xóa.

Mỗi lần vẽ, OLED giữ bus I2C khoảng 25 ms, nên BMP388 mất khoảng một mẫu 50 Hz
mỗi lần vẽ. Độ cao vẫn dựa chủ yếu vào MTF01P. Khi chuyển sang bay thật có cánh,
gõ `7` lúc DISARMED để tắt, hoặc đặt `OLED_LIVE_DEFAULT` về 0.

Trang thường chỉ cập nhật khi DISARMED hoặc ARMED_IDLE, gồm 5 dòng số liệu và
2 dòng giải thích:

| Dòng | Ý nghĩa |
|---|---|
| `HOLD L T:1495` | Mode, link (`L` có, `X` mất), ga µs |
| `Z:0.98 SP:1.00` | Độ cao đáy drone và setpoint, mét |
| `VZ:+0.02 SRC:F` | Vận tốc đứng và nguồn độ cao: `F` hợp nhất, `M` MTF, `B` BMP, `C` ngoại suy |
| `F:+0.01/-0.02 Q:120` | Vận tốc flow forward/right (m/s) và quality |
| `P:+0.03/-0.01 H` | Độ lệch vị trí forward/right (m). `H` là position hold đang chạy, `F` là flow tốt nhưng hold chưa chạy |
| `WHY:...` | Lý do của mode hiện tại |
| `ACT:...` | Firmware đang làm gì, hoặc người vận hành cần làm gì |

| `WHY` | Nguyên nhân | Kiểm tra trước |
|---|---|---|
| `NO SENDER LINK` / `LINK LOST` | Không có gói hợp lệ từ sender trong `LINK_TIMEOUT_MS` | Nguồn sender, MAC, channel, PMK/LMK |
| `MTF NOT READY` / `MTF LOST/STALE` | Không có frame MTF mới trong `RANGE_FAILSAFE_MS` | Dây UART 19/23, Micolink 115200, nguồn 5 V |
| `BMP NOT READY` | BMP388 không đọc được | Dây 21/22, địa chỉ I2C |
| `FLOW NOT READY` / `FLOW LOST` | Flow không fresh hoặc quality thấp | Vân sàn, ánh sáng, quality |
| `POS UNSAFE` | Trôi quá `POS_HOLD_ABORT_RADIUS_M` hoặc nhanh quá `POS_HOLD_ABORT_SPEED_MPS` | Dấu flow, bù quay flow, gain position hold |
| `OTA READY` / `OTA UPLOADING` | Đang ở chế độ OTA sau lệnh `8 OTA YES`. `ACT` hiện `UPLOAD VIA WIFI` | Nạp xong hoặc chờ hết `OTA_WINDOW_MS`, xem [UPLOAD_AND_LOG](docs/UPLOAD_AND_LOG.md) |
| `ALT NOT CAL` / `GROUND NOT ZERO` | Calibration độ cao chưa xong hoặc drone không ở mặt đất | Để yên drone trên sàn, khởi động lại |
| `NOT LEVEL` / `MOVING/VIBRATION` / `ACCEL CLIPPED` | Pre-arm thấy nghiêng, chuyển động hoặc rung | Mặt phẳng, khung, cánh, giảm chấn |
| `NO LIFT` | Hết `TAKEOFF_NO_RISE_S` trong ground transition mà chưa rời đất | Pin, cánh, ga hover |
| `GROUND TILT/RATE` | Nghiêng hoặc lắc quá giới hạn khi còn trên đất | Mặt đất, CG, chiều motor |
| `FALL ON TAKEOFF` | Rơi xuống sau khi đã lên khỏi `TAKEOFF_CLEARANCE_ARM_M` | Ga hover, vòng độ cao |
| `TAKEOFF TIMEOUT` | Không vào ALT_HOLD trong `TAKEOFF_TIMEOUT_S` | Gain độ cao, chất lượng range |
| `OVER ALT MAX` | Vượt `ALT_MAX_M` | Range MTF, vòng độ cao |
| `FLIGHT TIMEOUT` | Bay quá `MAX_FLIGHT_S` | Giới hạn phiên thử, không phải lỗi sensor |
| `NO ALT SENSOR` | Mất cả MTF và BMP khi đang hạ | Hai cảm biến độ cao |
| `LAND TIMEOUT` | Hạ cánh quá `LAND_TIMEOUT_S` | Range gần đất, motor còn đẩy |
| `ATTITUDE ERROR` / `ATTITUDE INVALID` | Sai số góc quá `SAFE_ANGLE_ERR` hoặc giá trị không hữu hạn | Chiều motor, PID, MPU |
| `MPU LOST` | Đọc MPU6050 lỗi liên tục | Dây 32/33, nguồn |
| `KILL COMMAND` | Sender gửi `KILL YES` | Reset board |

`ACT:SLOW LAND` là firmware đang hạ có điều khiển. `ACT:RESET REQUIRED` là drone
đã vào TRIPPED, chỉ reset board mới mở khóa. `ACT:CHECK THEN 1=ARM` là đang
DISARMED, cần xử lý nguyên nhân ở dòng `WHY` trước khi ARM.

## Giới hạn đã biết

- Ở 1 m, cường độ phản xạ ToF trong các lần bay cũ có lúc chỉ còn 11 đến 18. Firmware loại mẫu có strength dưới 10, nên mức 1 m nằm sát giới hạn của MTF01P trên sàn đó. Kiểm tra strength ở 1 m trước khi bay, theo Stage B của TEST_PLAN.
- Bù quay cho optical flow dùng gain lý thuyết (`FLOW_GYRO_GAIN_FWD = 1`, `FLOW_GYRO_GAIN_RIGHT = -1`) suy ra từ quy ước dấu của firmware. Chưa đo xác nhận. Phải chạy FLOWCAL (Stage B4) để kiểm dấu trước khi tin vào position hold.
- Không có la bàn. Hướng yaw là tích phân gyro. Firmware đo tốc độ trôi còn dư khi DISARMED và đứng yên, rồi trừ đi khi bay (`YAW_DRIFT_COMP_ENABLE`). Phần trôi thay đổi trong lúc bay, ví dụ do nhiệt, vẫn còn.
- Optical flow đo vận tốc, không đo vị trí tuyệt đối. Vị trí là tích phân nên sai số tăng theo thời gian.
- Watchdog vòng điều khiển chỉ khởi động lại board và cắt xung ESC khi `controlTick()` treo quá `CONTROL_WDT_TIMEOUT_MS`. Nó không thay cho kill cứng.
- Chưa có đo điện áp pin, kill cứng độc lập, phản hồi RPM của ESC, IMU dự phòng hay bộ ghi log lưu trên drone.

## Tài liệu

| File | Nội dung |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Kiến trúc: task và core, ước lượng, các vòng điều khiển, state machine, failsafe |
| [docs/PARAMETERS.md](docs/PARAMETERS.md) | Bảng mọi tham số cấu hình, sinh tự động từ code |
| [docs/TEST_PLAN.md](docs/TEST_PLAN.md) | Quy trình thử bắt buộc từ bàn thử đến bay, kèm bài đo FLOWCAL |
| [docs/UPLOAD_AND_LOG.md](docs/UPLOAD_AND_LOG.md) | Nạp USB lần đầu, nạp qua WiFi (OTA), ghi log và điều khiển qua sender |
| [docs/HISTORY.md](docs/HISTORY.md) | Các lần bay thử, nguyên nhân lỗi, các lần sửa theo cấu hình |
| [main/PIN_MAPPING.md](../main/PIN_MAPPING.md) | Sơ đồ chân ESP32-S3, lý do chọn chân, chân dự phòng |
| [PCBDroneDesign/v4/README.md](../PCBDroneDesign/v4/README.md) | Mạch in một lớp v4 cho ESP32-S3-DevKitC-1, bản in ủi mực |

Tài liệu chỉ ghi số cho vài giá trị chính ở trên. Mọi giá trị khác được gọi bằng
tên hằng số. Muốn biết giá trị, tra [PARAMETERS.md](docs/PARAMETERS.md).
