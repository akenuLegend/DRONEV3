# AUDIT HARDWARE — Khảo sát A

Ngày khảo sát: 2026-10-01. Vai trò: Khảo sát A, `gpt-6.1-sol`, effort `xhigh` theo giao việc. Firmware gốc chỉ đọc; các file dưới `hardware_sources/` là bản trích xuất/phân tích hỗ trợ. Chưa đo điện, tín hiệu, độ trễ hoặc bay trên airframe.

Trong báo cáo, `M:L` là `main/drone_espnow_final/drone_espnow_final.ino:L`; `H:L` là `drone_alt_hold_1m/drone_alt_hold_1m.ino:L`. Dải dòng được ghi để chủ trì mở đúng hàm; các kết luận là về snapshot source hiện có, không về binary từng bay.

## 1. Kết luận cần đưa ngay vào DESIGN

1. **Chân tín hiệu thống nhất giữa firmware và Fritzing**, nhưng sơ đồ nguồn chưa dùng làm hướng dẫn lắp được. Mạng Mini-360 `IN+` nối với ESP32 GND và `IN-` nối với VIN theo nhãn part; MTF power/ground, BMP common ground và ESC power chưa hoàn chỉnh. Đây là lỗi/net của artifact, chưa phải bằng chứng drone thực tế đấu sai. Evidence: [fritzing_nets.txt](hardware_sources/fritzing_nets.txt):38–73, 128–163; part Mini-360 connector definitions; mục 3 dưới đây.
2. **Danh tính cảm biến chưa chốt**: `BMP388.png` có silkscreen **BMP390**; `MTF01.png` có nhãn **MTF-01 V1.1**, không đủ xác nhận biến thể P. Firmware dùng tên BMP388/MTF01P; Fritzing chọn Adafruit BMP388 và part MTF01. BOM phải có bước xác minh `chipID` và model/firmware MTF.
3. **Height hiện tại là dịch chuyển so với range lúc calibration**, do `rangeAlt = rangeEma - groundRangeM`, không còn trừ cố định 0.12 m trong vận hành đã calibrated (`H:1814–1820`). Nó chỉ bằng khoảng hở đáy drone–sàn nếu pose ban đầu, vị trí điểm đáy và hình học sensor đã được xác nhận. README và nhiều comment mô tả clearance cố định 12 cm đã cũ.
4. **Flow raw có thang đo phụ thuộc khoảng cách**; code chuyển sang m/s trước lọc là hướng đúng. Tuy nhiên nó dùng `rangeEma` đã lọc (`H:1521–1526`), nên không phải khoảng cách tức thời đồng bộ của chính frame như comment nói. `acceptFlow()` không sử dụng gyro hoặc model chuyển động quay. Không có bảo đảm trong tài liệu Micolink đã đọc rằng flow được bù quay nội bộ; phải kiểm tra fixture quay tại chỗ trước khi coi là vận tốc tịnh tiến.
5. **Có mâu thuẫn dấu yaw–phép quay ngang nếu MPU lắp +Y về mũi, +Z lên**: yaw trong code lấy `+gcz`, còn ma trận body forward/right sang reference có dấu của yaw clockwise (`H:3185–3202`, `3291–3294`). Xem phép kiểm tra toán ở mục 6; không khẳng định hướng lắp airframe khi chưa có ảnh/measurement.
6. **Flow + gyro không quan sát được vị trí tuyệt đối x/y hoặc heading tuyệt đối**. Code tích phân flow, đóng băng khi mất flow, lại reset origin ở liftoff và first hold lock (`H:3273–3307`, `3358–3361`, `3564–3568`). Sai số bias, scale, yaw và quãng đường bỏ lỡ vẫn tích lũy; cần ghi giới hạn drift của hold tương đối, hoặc bổ sung absolute anchor nếu yêu cầu không cho phép drift.

## 2. Phạm vi đọc và cấp độ bằng chứng

| Artifact | Đã khảo sát | Giá trị bằng chứng / giới hạn |
|---|---|---|
| `main/drone_espnow_final/drone_espnow_final.ino` | Config, IMU raw/init/calibration/AHRS, output ESC, setup | Firmware main có MPU + OLED + ESP-NOW + ESC; không có driver BMP, MTF hay GPS. Đã tìm toàn file theo symbol/giao tiếp |
| `.ino.bak` cùng thư mục | Config/hardware symbols, driver/AHRS entry points | Backup có cùng pin/PWM và đường MPU; không phải phiên bản hold độc lập. Không suy ra binary đã bay từ tên `.bak` |
| `drone_alt_hold_1m/drone_alt_hold_1m.ino` | Config, sensor packet/parser, filters, calibration, fusion, snapshots, attitude, odometry, range-related transitions, ESC | Source hiện tại là nguồn chính cho behavior đã nêu |
| `main/cali/cali.ino` | Toàn đường calibration và tự quét motor | Calibration ESC riêng, 50 Hz, khác PWM bay 200 Hz; số thứ tự esc1..4 khác M1..4 bay |
| `main/PIN_MAPPING.md` | Toàn bộ | Mô tả dự kiến; có GPS và `setRxBufferSize(512)` nhưng các chức năng này không có trong firmware bay hiện tại |
| `main/drone.fzz` | Giải ZIP; đọc `drone.fz`, tất cả part definitions; giải net breadboard/schematic | Có thể đối chiếu chính xác nhãn connector và dây. Không chứng minh BOM thật, voltage thật hoặc sơ đồ đã lắp |
| `main/BMP388.png`, `MTF01.png`, `sodo.png`, ảnh pinout ESP32 | Xem ảnh | Ảnh sản phẩm/diagram có chú thích, không phải ảnh airframe hoàn chỉnh. Nhãn nhìn thấy được là evidence về ảnh |
| `main/gitcode.odt` | Trích toàn text từ `content.xml` | Chỉ là hướng dẫn Git/branch/PR; không chứa BOM, phép đo hay sensor design. Bản text: [gitcode_odt_text.txt](hardware_sources/gitcode_odt_text.txt) |
| `main/esc.txt` | Toàn file | Chỉ có `4, 2, 1, 3` theo dòng, không có chú giải; không dùng làm motor map |
| README và docs sensor-fusion/position-normalization/final audit của hold | Đọc phần kỹ thuật cảm biến, đối chiếu symbol | Có mô tả cũ và references tới diagnostic sketches không tồn tại trong snapshot; không dùng claim đã PASS như chứng minh sensor đã tune |
| `drone_alt_hold_1m/FLIGHT_LOGS_ANALYSIS.md` | Các dòng sensor/log liên quan | Có log chép trong Markdown; không có raw capture hay reference measurement độc lập. Không suy ra quality, bias hoặc motion truth từ log này |

Không có `AGENTS.md` tìm thấy trong workspace bằng `rg --files -g AGENTS.md`. Không có thêm file sensor diagnostic trong danh sách repo hiện có. Tài liệu web chính thức đã đọc và giới hạn truy cập ghi ở mục 9.

## 3. Pin/source truth matrix và nguồn

### 3.1 Tín hiệu

| Tín hiệu | Main code | Hold code | Fritzing explicit net | Kết luận |
|---|---|---|---|---|
| M1 FL CW | GPIO26, LEDC0 (`M:51,59`) | GPIO26, LEDC0 (`H:40–41`) | D26 → ESC M1[2008] connector2, nets:26–27 | Khớp tên/chân; vị trí/chiều quay là mô tả code, cần thử motor từng chiếc |
| M2 FR CCW | GPIO13, LEDC1 (`M:52,59`) | GPIO13, LEDC1 | D13 → ESC M2[2010], nets:35–36 | Khớp |
| M3 BR CW | GPIO14, LEDC2 (`M:53,59`) | GPIO14, LEDC2 | D14 → ESC M3[2012], nets:32–33 | Khớp |
| M4 BL CCW | GPIO27, LEDC3 (`M:54,59`) | GPIO27, LEDC3 | D27 → ESC M4[2005], nets:29–30 | Khớp |
| MPU SDA/SCL | GPIO32/33, `Wire`, 400 kHz, addr0x68 (`M:62–65,1677`) | Same (`H:46–49,3018`) | D32→SDA, D33→SCL, nets:20–24 | Khớp; AD0 của module phải chọn 0x68; code không probe I2C0x69 |
| OLED SDA/SCL | GPIO21/22, `TwoWire(1)`, 0x3C (`M:66–74,1651`) | AUX21/22, 0x3C (`H:52–70,2986`) | D21→OLED SDA, D22→OLED SCK, nets:9–15 | Khớp |
| BMP SDA/SCL | Không có driver | AUX21/22, probe0x77 rồi0x76 (`H:1903–1916`) | Chung net OLED, BMP SDA/SCL, nets:11,15 | Chỉ hold đọc BMP; address thật chưa biết |
| MTF TX/RX | Không có driver | TX sensor→GPIO19 RX host; RX sensor←GPIO23 TX host, UART1,115200/8N1 (`H:55–57,684,2991`) | D19→MTF TX, D23→MTF RX, nets:17–18,59–60 | Khớp, đấu TX/RX chéo |
| GPS RX/TX/PPS | Không có driver | Không có driver | RX2/TX2/D4 → GPS connectors, nets:50–57 | Có trong `PIN_MAPPING.md:22–23`, Fritzing; chưa là nguồn estimator |
| MPU INT / BMP INT | Không cấu hình | Không cấu hình | Không có active path dùng INT | Driver polling; GPIO25 BMP INT trong doc là đề xuất |
| UART0 | Serial115200 | Serial115200 | Board USB là reference | Dùng nạp/chẩn đoán; không dành RX0/TX0 cho MTF |

`main/cali/cali.ino:12–15` dùng esc1=13, esc2=26, esc3=27, esc4=14. Đây là **hoán vị tên**, không xung đột GPIO: cả bốn cùng nhận `writeAll()` (`:109–113`). Không lấy tên esc1 làm vị trí M1.

**Kiểm tra bằng code:** [extract_fritzing_nets.py](hardware_sources/extract_fritzing_nets.py) parse XML part names và union các wire endpoints riêng cho breadboard/schematic. Hai view cho cùng signal nets (`fritzing_nets.txt:3–73`, `93–163`). Bộ chân chủ động của hold là `{26,13,14,27,32,33,21,22,19,23}`; không lặp chân ngoài cặp shared I2C21/22 có chủ ý. Không có SPI/NRF init trong main/hold; D19/D23 không xung đột NRF ở snapshot này. Đây là kiểm tra artifact/code, chưa kiểm tra continuity dây thật.

ESP32 classic là target hợp lý vì source dùng các GPIO này và thanh ghi LEDC classic; ảnh pinout 30-pin là hình tham khảo. Các GPIO active nêu trên không thuộc tập strapping GPIO0/2/5/12/15; không dùng GPIO34–39 làm output. Cần giữ logic tín hiệu 3.3 V. Nguồn: [Espressif ESP32 datasheet, mục Pin Definitions/Boot Configurations](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf). Không áp pin map này sang ESP32-C3/S3 hoặc suy ra VIN của clone từ datasheet chip.

### 3.2 BOM và nguồn chưa xác minh

| Thành phần | Có evidence | Chưa biết / cần đo |
|---|---|---|
| ESP32 DevKit V1/30-pin | Fritzing part `ESP32S-PIN30`, ảnh generic WROOM32 | Model board thật, regulator, đường USB/VIN và protection/backfeed |
| MPU trên GY-521 | Fritzing GY521; MPU-like I2C register code | ChipID thật, orientation, rail sau regulator module, resistor pullups, mounting/rung |
| Barometer | Ảnh BMP390; Fritzing AdafruitBMP388#3966; thư viện BMP3XX | Module thật thuộc loại nào, chipID0x50/0x60, có regulator/level-shifter không, VCC định mức, CSB/SDO connections |
| MTF-01 family | Ảnh MTF-01V1.1; Fritzing MTF01; code mong Micolink | MTF-01 hay01P, firmware version, lens/board direction, optical-center offset và field latency |
| 4ESC | Fritzing Littlebee20A part, code PWM | Nhãn/revision ESC thật, firmware BLHeli/khác, chấp nhận200Hz/3.3V không, rated current/voltage và BEC có hay không |
| Mini-360 | Fritzing part | Model IC/module thật, voltage input/output, dòng/thermal/ripple thực dưới tải |
| Battery/PDB/motor/cánh/frame | Fritzing có battery core generic, bốn ESC; không có nhãn đủ cho motor/cánh | Cell count, full-charge voltage, capacity/C-rating, mass, KV, prop pitch/diameter, frame size, wire rating, thrust/current/CG |
| OLED/GPS | Fritzing/firmware OLED, Fritzing NEO6M | Module thật/GPS supply; GPS hiện chưa xử lý |

Trong `drone.fz`, battery part là `1000AFDF10011leg` tham chiếu core `battery-AA.fzp`, không có battery-voltage property (`fritzing_nets.txt:86`). Không được đổi nó thành LiPo3S/4S trong manual. Fritzing C1/C2 là1µF và R1=220Ω trong properties (`:87–89`); giá trị này không chứng minh decoupling/voltage sense thật.

**Các net nguồn của artifact cần sửa tài liệu:**

- ESP GND ↔ MPU GND/OLED GND/GPS connector1/battery connector0/**Mini IN+** (`nets:38–43`).
- ESP VIN ↔ GPS connector0/battery connector1/**Mini IN-** (`nets:45–48`).
- Mini OUT+ ↔ BMP VCC/C1; Mini OUT- chỉ ↔ C1; BMP GND chỉ có singleton; MTF VCC và GND chỉ singleton (`nets:62–73`). ESC power connectors không xuất hiện trong connected nets.

Do extractor không tự infer bus nội của part, singleton có nghĩa không có dây nối hoàn chỉnh tới thành phần khác ở view này. Không thể coi artifact là schematic điện hợp lệ. IN+/IN- có thể còn lỗi custom part label, nhưng cần kiểm tra/xác nhận rồi mới vẽ lại; không tự tráo nhãn theo phỏng đoán.

**Thiết kế nguồn đề xuất có điều kiện:** battery đúng điện áp ESC/motor → phân phối riêng nhánh motor; battery → regulator đã chọn/đo → rail5V cho MTF và input board nếu board đó cho phép; rail3.3V/logical interface phù hợp cho IMU/BMP/OLED theo đúng breakout. Tất cả common ground có đường trở về riêng phù hợp, không kéo dòng motor qua ground dây sensor. Xác minh chống cấp ngược khi USB cùng nguồn ngoài; không nối nhiều BEC outputs song song nếu manual không cho phép. Chọn cell count/regulator rating sau khi nhận dạng/đo; không có rating giả trong BOM.

Repo main/hold không có `analogRead`, ADC battery voltage/current hay battery failsafe. `PIN_MAPPING` không chốt điện trở chia áp. Nên bổ sung giám sát pin trên ADC1 với divider/range/filter được tính từ điện áp pin đầy thật, hoặc power monitor thích hợp. Threshold phải theo chemistry/cell count/module; hiện chưa biết.

## 4. Driver IMU và calibration

### 4.1 Dữ liệu và cấu hình thực thi

- `mpuReadRaw()` đọc burst14byte từ0x3B, big-endian signed16 cho aX/Y/Z và gX/Y/Z; bỏ temperature. Scale8192LSB/g,65.5LSB/(deg/s); trả g và deg/s (`M:710–737`, `H:1013–1035`). Không có timestamp trong `ImuSample` (`H:430–434`), không đọc data-ready/FIFO/sample counter.
- Main/hold cố ghi powerPLL0x01,CONFIG0x03,GYRO0x08,ACCEL0x08,DIV0x00 (`M:762–790`, `H:1060–1088`). Đây là cấu hình nhắm ±4g,±500deg/s và sampling1kHz. DLPF trong comment gọi44Hz; register map cần dùng cho giá trị bandwidth/delay chính xác.
- WHO check cho phép0x68,0x69,0x70,0x71,0x73 nhưng bus address luôn0x68 (`H:49,1062–1063`). Chấp nhận một WHO khác không tự làm MPU6050 register config tương thích chip đó. Main chỉ warning khi readback sai và vẫn `return true`; hold abort nếu readback failure/mismatch. **Giữ fail-on-readback của hold; thay probe/driver dispatch theo chipID thật**.
- Read loop1000Hz gom4 mẫu rồi mean/control250Hz (`H:107–110,1038–1056,3902–3925`). Không đồng bộ DRDY nên1000 lần host read/s không chứng minh1000 sample độc lập/s. Poll có thể đọc trùng sample hoặc bỏ sample khi jitter; cần counters/timestamp hoặc DRDY/FIFO nếu error budget đòi hỏi.

Điện áp **chip** MPU6050 là2.375–3.46V; I2C hỗ trợ400kHz, address doAD0 chọn0x68/0x69. Đây không phải điện áp VIN của GY521 bất kỳ. Nguồn: [TDK/InvenSense MPU6000/6050 Product Specification, rev3.4, mục6.3–6.4/7.1](https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6000-datasheet1.pdf).

### 4.2 Hiệu chuẩn và quality

Main `calibrateImu()` lấy800 sample, gyro standard deviation gate3deg/s, clip=0, norm0.5–1.5g, startup gyro bias + level offset (`M:799–889`). Hold lấy100 mẫu/lô, so hai lô liên tiếp gyro change<0.15deg/s và accel-change sum<0.02g, tối đa40lô (`H:385–388,1097–1161`). Hold không đo within-batch variance; rung có mean ổn hoặc rotation đều có thể qua convergence. Hai phương pháp đều không thay thế kiểm tra đứng yên/thẳng thật.

Calibration này **không phải accel six-face offset/scale calibration**, không tìm nonorthogonality hay misalignment. Nó coi pose boot là level và lưu `accMagRef` (`H:1163–1189`). Level offset không phân biệt mặt sàn nghiêng với sensor mounting bias. Boot trên mặt nghiêng rồi offset-zero sẽ làm tilt/range/controller nhìn thấy pose sai. Manual phải yêu cầu fixture level trước khi calibrate, có bài xác minh ±axis; không dùng PID/trim để chữa axis map.

Runtime: PT2 gyro30Hz, accel20Hz, weighted Madgwick và online bias (`H:321–327,908–973,3163–3207`). Norm-gate giảm accel weight khi norm lệch reference (`H:3132–3137`), nhưng norm≈1g không chứng minh không có gia tốc ngang; acceleration gần hằng/rung lọc qua vẫn gây attitude error. Code clip flag bao gồm accel **và gyro** (`H:1033–1034`); không gọi mọi clip là accelerometer clipping.

Online bias có hai đường không nhất quán: AHRS trừ `ahrs.bx/by/bz` trong `madgwick_update()` (`H:912`); rates đưa vào PID và `yawHeading` chỉ trừ startup `gyroBiasX/Y/Z` (`H:3164–3166,3188–3202`). Vì vậy không dùng telemetry online bias để tuyên bố rate/yaw đã được bù cùng bias; đề xuất một calibrated-rate interface thống nhất.

YawHeading tích phân gyroZ và không có compass/GPS/vision correction (`H:3201–3202`). Accelerometer gravity không cung cấp heading quanh vertical; phần học bias từ gravity không tạo absolute yaw reference.

## 5. MTF packet, timestamp và quality

### 5.1 Packet thật

`MtfParser::push()` (`H:1246–1310`) tìm0xEF; thu dev/sys/msg/seq/len; max payload64; kiểm **checksum8bit cộng tất cả byte trước checksum**; nhận msg0x51,len20. Các byte payload:

| Offset trong payload | Code parse | Đơn vị/ý nghĩa |
|---|---|---|
| 0..3 | `sensorMs`, LEu32 | Sensor system-time ms |
| 4..7 | `distanceMm`, LEu32 | Range sensor–surface, mm |
| 8 | strength | Cường độ hồi đáp, không có đường variance/error đã đo |
| 9 | Bỏ qua | Precision field theo protocol |
| 10 | status | Gate range hiện nhận0x01 |
| 11 | Bỏ qua | Reserved |
| 12..13,14..15 | signedLEi16 flowX/Y | Thang flow normalized; code chuyển scale theo range |
| 16,17 | flowQuality/status | Gate flow nhận status0x01, quality hysteresis |
| 18..19 | Bỏ qua | Reserved |

Nhận dạng/phép checksum/đơn vị chính thức đối chiếu được với [MicoAir Micolink decoding sample](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/): flow là **cm/s tại1m**, `speed_cm_s = flow * height_m`; range làmm. Parser không dùng CRC16; `crc16Ccitt()` (`H:1214–1222`) phục vụ radio ControlPacket, không phải MTF. Tên counters `badCrc/mtfBadCrc` gây hiểu nhầm. Chưa xác minh ý nghĩa đầy đủ mọi status/precision từ bảng hình protocol vì hình official link trả404; các gate0x01 ở đây là sự thật **code**, cần xác nhận module output/manual.

Parser giữ seq nhưng không theo dõi seq gap; bỏ dev/sys ID validation. Timestamp phải tăng; hồi lùi≥5000ms được coi reboot (`H:1285–1291`). Có reset partial-frame sau20ms không có byte (`H:1259`); payload invalid/checksum invalid không được dùng. Hướng cấu trúc này giữ được, nhưng nên có reset-history/timeline event rõ ràng khi reboot, wrap và sequence loss.

### 5.2 Freshness/latency

`receivedUs` là lúc host **đọc byte cuối khỏi UART buffer**, không phải sample acquisition time (`H:1295,1574–1578`). Range/flow filter `dt` dùng sensorMs, nhưng freshness dùng host drain timestamp (`H:1442,1509,1808–1813`). Sau backlog, một sample vật lý cũ vẫn trông fresh. `altitudeTiltCos` là volatile float latest không mang timestamp, dùng cho toàn bộ frame đang drain; BMP completion cũng chỉ làhost time (`H:1607–1609`).

Hold có backlog max/sample-gap/task-gap/read-duration/mutex wait/error counters (`H:1377–1413,1568–1580,1824–1841`). Không có clock mapping MTF→host, transport-delay estimate, buffer-overflow counter hoặc raw timestamp trong telemetry/snapshot. `PIN_MAPPING.md:109` đề xuất512byteRXbuffer; hold chỉ `MTFSerial.begin()` (`H:2991`), chưa gọi `setRxBufferSize()`.

Micolink frame20payload +7header/checksum =27byte. 115200/8N1 mất khoảng `27*10/115200 = 2.34ms` để truyền một frame;100Hz chiếm khoảng23.4% link. Đây là phép tính serialization, **không phải đo total latency**. Tăng RXbuffer giúp chịu backlog nhưng không tự làm mẫu mới hơn. Thiết kế cần timestamp cả sample/order, drain, publish và explicit queue/drop policy.

### 5.3 Gates/filtering thật

- Range: status `0x01`, strength ≥ 10, 30–12000 mm; step gate cần 3 frame cho jump lớn; median 5 → EMA tau 0.06 s → hồi quy 7 mẫu → Vz EMA 0.10 s (`H:226–228,1438–1472`). Strength gate là heuristic, chưa có quan hệ error-versus-strength đã đo.
- Flow: range phải được accept, status `0x01`; acquire q ≥ 40 / keep q ≥ 30 (`H:245–250,1475–1506`). Optical texture failure không loại range, nhưng range failure loại flow. Gate raw distance ≥ 50 mm thấp hơn working distance > 80 mm do hãng nêu; cần nâng mission gate theo model thật và geometry, không copy 50 mm vào acceptance.
- Zero bias/noise học raw khi chưa calibrated, t = 1..4 s, q ≥ 40; không có stationarity gate IMU nối vào estimator (`H:1483–1490,1782–1797`). Nếu sensor task calibrate trong lúc drone động, motion có thể bị học thành bias. Nếu < 50 samples, chỉ warning rồi vẫn calibrated với bias = 0; nên đưa `flowCalibrationValid` riêng vào pre-arm.
- Chuyển raw-minus-bias → scale theo rangeEma → sign/swap → median 5 → EMA 0.12 s → deadband theo 2 sigma, min 0.01 / max 0.04 m/s → reject ngoài ±3 m/s (`H:1518–1565`). Deadband loại cả motion chậm thật; không chứng minh drift = 0.
- `FLOW_X_SIGN=-1, FLOW_Y_SIGN=+1, FLOW_SWAP_XY=0` (`H:240–244`). Comment ngay trước nói “Y_SIGN=-1” nhưng code Y +1; cần fixture axis test, không dùng comment như proof sign. Không đọc angular rates trong `acceptFlow()`; chuyển động quay và sensor lever arm chưa được xử lý ở đường flow.

Thông số họ sensor phải tách theo model: [MTF-01 manufacturer page](https://micoair.com/optical_range_sensor_mtf-01/) nêu UART 115200, 3.3 V LVTTL, 100 Hz, 5 V / 500 mW, flow > 8 cm / ánh sáng > 60 lux; range accuracy 4 cm ở < 2 m theo điều kiện hãng. [MTF-01P manufacturer page](https://micoair.com/optical_range_sensor_mtf-01p/) nêu 2 cm trong 0.1–2 m theo điều kiện phản xạ 90%, range 12 m; không dùng thông số P làm độ chính xác chắc chắn của ảnh MTF-01. Official pages được đọc không tuyên bố flow rotation compensation. [ArduPilot optical-flow setup](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html) hướng dẫn so flow/body-rate/gyro bằng quay tại chỗ; [MAV flow backend](https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_OpticalFlow/AP_OpticalFlow_MAV.cpp) dùng gyro của flight controller cho bodyRate. Đây là căn cứ thiết kế phép kiểm bù quay, không chứng minh firmware MTF riêng đã/không bù.

## 6. Trục, quan sát và vị trí ngang

| Đại lượng | Code hiện tại | Rủi ro/việc cần chốt |
|---|---|---|
| IMU raw | Chip X/Y/Z; gyro deg/s, accel g | Thiếu explicit chip→body rotation matrix và frame contract |
| Pitch | atan2(gY,sqrt(gX²+gZ²))-offset; pitchRate=gyroX khi Y forward (`H:3185–3189`) | Với Z up, Y forward, positive pitch = nose up; phải verify mounting |
| Roll | atan2(-gX,gZ)-offset; rollRate=gyroY | Với Z up, Y forward, positive roll = right side down |
| Yaw | +gyroZ integral (`H:3199–3202`) | Với Z up, yaw+ = CCW nhìn từ trên / nose left; heading drift |
| Flow body | Code X negative→forward, Y positive→right | Chưa có bench signed mapping / scaling / rotation compensation |
| Position | Mét; tích phân body velocity sau quay theo yawDelta | Relative odometry; yaw-sign matrix có mâu thuẫn có điều kiện; không có absolute anchor |
| Height | Mét, lên dương, rangeEma-groundRangeM | Relative ground-pose zero; không tự có lowest-point clearance |

**Kiểm tra dấu bằng toán, không phải bay:** giả sử đúng mounting Y forward, Z up. Trong mặt phẳng `[F,R]`, positive yaw CCW quay body F sang **-Rref**. Vì vậy body→reference phải

`[vFref,vRref] = [c*vF + s*vR, -s*vF + c*vR]`.

Với yawDelta = +90°, body vF = +1 m/s, vR = 0, expected reference = (0,-1). Code `H:3291–3294` cho (0,+1). Nó khớp matrix theo yaw clockwise, trái dấu `+gcz` trong điều kiện mounting nêu trên. Chủ trì cần chốt hệ trục thuận tay và quaternion/matrix phù hợp; tác giả không tự đổi một sign để “fix”. Nếu Z hướng khác, phải nhập ma trận mounting thật và kiểm lại; repo chưa có ảnh sensor trên airframe để kết luận điều kiện đó đã đúng.

`updateHorizontalOdometry()` tích phân từng control tick 250 Hz khi flowFresh; giữ velocity last sample trong cửa sổ fresh 250 ms (`H:3287–3296`). Missing flow đóng băng estimate; không có inertial propagation. Freeze không phải đã ước lượng quãng đường trong dropout. Khi recover, giữ estimate chỉ giữ số đã lưu, không lấy lại vị trí đã mất. Bound radius 2 m (`H:3298–3307`) là numerical clamp, không phải measurement hoặc mission containment.

README nói origin tại calib cho cả phiên nguồn (`README.md:9–11` và phần position) không còn đúng: origin tạo lúc đầu tại calib (`H:3278–3284`), **reset khi liftoff** (`H:3564–3568`), **reset first hold lock** (`H:3358–3361`). First lock ở height ≥ 0.25 m (`H:278,3327–3329`) có thể xóa dịch chuyển đã xảy ra trong climb. Cần DESIGN định nghĩa origin/setpoint mới, log từng reset event và xử lý estimate uncertainty.

Về khả năng quan sát: MTF cho relative image motion / velocity qua height, không đo x/y absolute; BMP đo pressure height, không đo x/y; accelerometer gravity không đo heading absolute. Nếu còn bias velocity `b_v`, position error ~ `b_v*t`; nếu yaw sai `δψ`, velocity bị trộn trục theo `δψ`. Ví dụ minh họa, bias 0.01 m/s trong 30 s → 0.30 m vị trí sai; đây là phép tính, không phải noise đã đo của sensor. Không cam kết giữ lâu “đúng điểm” chỉ bằng tích phân flow. Yêu cầu absolute hold hoặc recover after loss cần vision marker / VIO / anchors hay nguồn absolute phù hợp, kèm design/data mới.

## 7. Cao độ, BMP và fusion

Range đo slant range sensor–floor; code `verticalM=distance*clamp(cos(pitch)*cos(roll),0.5,1)` (`H:1460`). Đây là gần đúng khi sensor axis song song body vertical, floor phẳng ngang, attitude/time khớp. Nó không đúng nếu floor nghiêng, beam gặp vật thể/landing leg, sensor misaligned, hoặc clamp lớn vẫn bị dùng như sample credible. Lowest-point clearance cần cả lever arm / hình học body point; mounting offset cố định đơn thuần không giải quyết clearance khi nghiêng.

Calibration range/BMP dùng window 1..4 s; ≥100 range samples, ≥50 pressure samples và range sigma ≤ 3 cm (`H:1764–1804`). `groundRangeM` được đo để zero (`H:1818–1820`), P0 = mean pressure. Không có pressure variance / drift / stationarity gate; range sigma được tính từ rangeEma đã lọc nên nhỏ không chứng minh raw range sạch. Không có đối chiếu groundRangeM với sensor height physical đã đo. `H:139` và comment landing `H:3467` vẫn nhắc 12 cm, có thể gây guide sai.

BMP path `beginBmp388()` probe 0x77/0x76, pressure 8x, temperature NO_OVERSAMPLING, IIR 7, ODR 50 Hz (`H:1903–1916`); `updateBmp()` attempt ≥ 22 ms, `performReading()`, valid finite 30000–110000 Pa, timestamp read completion (`H:1583–1612`). `pressureZeroPa` vào formula `44330*(1-(P/P0)^0.19029495)`; EMA fixed alpha 0.08; velocity finite difference 12 samples + alpha 0.10 (`H:1612–1625`). Fixed alpha phụ thuộc cadence thật; source không có measurement-ready timestamp để biết mỗi read là sample mới.

Library version chưa pin trong repo. Upstream [Adafruit_BMP3XX implementation](https://raw.githubusercontent.com/adafruit/Adafruit_BMP3XX/master/Adafruit_BMP3XX.cpp) có `chipID()`, hỗ trợ BMP3/BMP390, forced/blocking `performReading()`. Vì vậy “set ODR 50 Hz” không chứng minh installed 50 new samples/s và tên object BMP388 không loại BMP390. Cần log chipID/library version, successful sample cadence/read time; dùng phần đọc driver phù hợp version thật.

[Bosch BMP388 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf) cho chipID 0x50 ở reg 0x00, VDD 1.65–3.6 V / VDDIO 1.2–3.6 V; typical relative accuracy ±8 Pa (~±0.66 m) theo điều kiện datasheet. [Bosch BMP390 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf) cho chipID 0x60. Không đồng nhất accuracy với short-term noise hoặc kết luận barometer không dùng được: local P0/filter/alignment giúp continuity, nhưng không tạo reference precise cho 80–100 cm khi pressure bias / prop wash thay đổi.

Fusion hiện tại là constant-velocity observer tự viết (`H:1629–1730`), không phải Kalman/EKF:

- BMP align lần đầu → MTF, học chậm tau 8 s khi 2 sources fresh, có new data và innovation ≤ 0.45 m (`H:1638–1652`); không freeze align theo mode/liftoff/ground effect.
- Nếu agree: height 90% MTF + 10% BMP, velocity 95% MTF + 5% BMP (`H:229–230,1670–1674`). README nói 30% velocity BMP là cũ. Disagree và MTF fresh → MTF; nếu MTF lost, BMP fresh → BMP, kể cả nếu BMP trước đó đang disagree; cần policy fallback confidence.
- Prediction/correction chạy trên 1 ms service poll cả khi cùng measurements lặp (`H:1691–1709`); newRange/newBaro chỉ gate alignment và seen markers, không gate measurement correction. Repeated correction không phải nhiều measurement độc lập; cần tách prediction/new-measurement updates.
- Khi 2 sources stale: coast ≤ 600 ms, z += vz*dt, vz decay tau 0.35 s; sau đó NONE (`H:1663–1665,1710–1717`). Range fresh 250 ms / failsafe 800 ms / BMP fresh 250 ms là constants code, chưa xác minh dropout distribution và acceptable open-loop duration.
- Không có vertical specific acceleration / gravity subtraction trong fusion; height/Vz đều từ range/pressure history. Giữ phương án đơn giản khả thi cho hover nhẹ nhưng phải biết phase delay của các filters xếp chồng.

Prop wash / ground effect có thể làm pressure khác hydrostatic height; baseline/fusion alignment tự học có thể hấp thụ bias. Repo không có pressure truth reference hay measurement chứng minh mức độ này trên airframe. Ghi đây là hypothesis cần bench thrust run và independent height reference, không gán làm nguyên nhân đã chắc chắn.

## 8. ESC, packet observability và bảng tái sử dụng

Main/hold dùng 200 Hz / 16 bit, logical 1000–2000 us với idle 1000 / min 1050. Cali sketch dùng 50 Hz / 1000–2000 us và sau calib tự sweep 1000→1400→1000 lặp (`main/cali/cali.ino:141–195`); nó là test sketch quay motor, không dừng tự động sau calibration. Phải tháo cánh, có cách ngắt nguồn thật, xác nhận model ESC / trình tự beep trước thao tác.

Hold ghi trực tiếp LEDC dùng low-speed timer 0, channels 0..3, hardcoded para-up bit 4 và bỏ qua ESP-IDF return codes (`H:1924–1933,1951–1977`). Cần giữ target classic / ràng buộc toolchain và đo xung bằng logic analyzer / oscilloscope; controller 250 Hz không tăng actual ESC pulse frequency ngoài 200 Hz. Duty quantization lý tưởng 5 ms / 65536 ≈ 0.076 µs (phép tính). Không xác nhận latency/accuracy installed từ resolution.

`THRUST_EXPO=0` (`H:378`), nên `escLinearize()` hiện identity (`H:1937–1944`). `curM1..4` ghi trước linearize (`H:1981–1986`); nếu mở expo, telemetry M là logical pre-linearization, không còn actual pulse width. Không dùng nó để fit thrust curve khi chưa đổi observability.

Telemetry v5 packed 248 bytes (`H:501–551`) có height/range/baro/flow/quality/ages/position + timing counters, nhưng không raw pressure, raw range, raw flow, precision/status fields, MTF sensorMs/receivedUs, clock mapping, innovation/confidence/reject reasons hoặc groundRangeM/P0 trong mỗi snapshot. Snapshot flow không có sample ID; không replay new-measurement updates từ telemetry 10 Hz và flow filtered alone. Reference logger mới nên có raw sensor/sample metadata riêng và counters dropped records. Không cần nhồi mọi field vào ESP-NOW 248 bytes; log local / USB / phép bench phù hợp.

| Giữ / sửa / thay | Thành phần | Lý do và điều kiện |
|---|---|---|
| Giữ | Active pin map, hai I2C controllers, UART1 MTF | Khớp code/net; giảm OLED/BMP ảnh hưởng MPU. Kiểm tra PCB actual / mức logic |
| Giữ có điều kiện | MPU/GY521 | Đủ attitude hover nếu identity/rung/timing/calibration pass; không tự mua IMU mới để che axis/timing lỗi |
| Sửa | MPU identity / DRDY / timestamp / bias interface | Fail on wrong chip/config; một nguồn calibrated rates; sample time rõ |
| Giữ có điều kiện | MTF family range + flow | Đủ local range / relative velocity trên floor hợp; xác nhận model / working range / surface / light |
| Sửa | Flow orientation, rotation / lever-arm compensation, scale/time alignment | Hiện còn approximation và signs chưa xác minh; fixture translation/rotation ở nhiều range |
| Sửa | Calibration quality contract | Stationarity nối IMU, valid flags cho flow/raw variance; không fallback bias 0 rồi ARM silently |
| Giữ vai trò phụ | BMP3 family | Trend / continuity / disagreement monitor; part ID khớp; không hứa absolute 80–100 cm chỉ baro |
| Sửa | Fusion new measurement / state / confidence / recovery | Tránh repeated measurement / fallback disagree; delay budget và raw log |
| Thay tài liệu | Fritzing power schematic, ảnh axes | Giữ source gốc; vẽ mới nguồn conditional, đánh số motors/chân, trục rõ |
| Giữ có điều kiện | ESC/motor/battery/frame | Chưa đủ BOM/thrust/current/voltage; verify trước thay; không chốt “20A” thật từ Fritzing |
| Bổ sung | Battery voltage/current monitor; local diagnostic logger | Hiện không có measurement path / battery failsafe; thiết kế divider/threshold theo hardware thật |
| Bổ sung theo yêu cầu | Absolute XY/yaw anchor | Cần nếu mục tiêu hold lâu không drift / recovery point chính xác vượt relative flow capability |

## 9. Sources chính thức và giới hạn truy cập

Nguồn web kiểm tra2026-10-01; đây là links sống, không phải bản library/datasheet đã pin trong firmware gốc.

| Nguồn | Đã dùng / trạng thái |
|---|---|
| [TDK MPU6000/6050 Product Specification rev3.4](https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6000-datasheet1.pdf) | Đọc PDF 52 trang: electrical/spec/interface/axis; không suy VIN module từ VDD chip |
| [TDK/InvenSense register map rev4.2](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Register-Map1.pdf) | Official search index thấy nội dung; direct open lỗi. Link old www.invensense cũng lỗi. Cần xác minh/tải bản chính thức cho register bandwidth/delay table trước phần deep driver |
| [Bosch BMP388 datasheet rev1.7](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf) | Đọc PDF 59 trang: chip ID, rails, accuracy, interface/forced mode |
| [Bosch BMP390 datasheet rev1.7](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf) | Đọc PDF 59 trang: chip ID để phân biệt ảnh/driver |
| [MicoAir MTF01](https://micoair.com/optical_range_sensor_mtf-01/) / [MTF01P](https://micoair.com/optical_range_sensor_mtf-01p/) | Đọc manufacturer pages; variants/spec khác nhau; chưa đo installed performance |
| [MicoAir Micolink decoding](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/) | Đọc full sample C/checksum/payload/units. Coordinate image/protocol image trên page trả 404; không rút detailed axes/status từ hình chưa đọc |
| [MicoAir MTF01 manual repository](https://github.com/micoair/MTF-01_USER_MANUAL/blob/main/README.md) | Official manufacturer account; đọc README; không tự coi phần compensation chưa nêu là bảo đảm |
| [Espressif ESP32 datasheet v5.3](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf) | Đọc PDF; classic GPIO/strapping; board clone/regulator chưa định danh |
| [Adafruit BMP3XX implementation](https://raw.githubusercontent.com/adafruit/Adafruit_BMP3XX/master/Adafruit_BMP3XX.cpp) | Primary library source current; không đồng nhất với thư viện đã cài bởi user |
| [ArduPilot optical-flow setup](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html) / [MAV backend](https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_OpticalFlow/AP_OpticalFlow_MAV.cpp) | Primary implementation/docs cho fixture/gyro comparison; không phải firmware MTF |
| Littlebee20A / Mini360 / board DOIT manual | Chưa tìm được official ESC manual đủ và chưa xác minh revision actual. Không dùng reseller/rating generic làm BOM truth. Board VIN/BEC/ESC signal rate/regulator input range **needs verification** |

Các tài liệu extracted dưới `hardware_sources/` phục vụ kiểm chứng; không thay thế manual manufacturer hay schematic mới. Có thể tái tạo net report bằng `python -X utf8 docs/drone_manual/working/hardware_sources/extract_fritzing_nets.py`.
