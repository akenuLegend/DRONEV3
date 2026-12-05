# Lịch sử bay thử, lỗi và các lần sửa

Tài liệu này ghi những gì đã xảy ra. Số liệu ở mục 1 là của firmware lúc bay
thử, không phải của cấu hình hiện hành. Tài liệu gốc đầy đủ, kể cả log thô, nằm
trong `backup/docs_cfgA41F1122/`.

## 1. Năm lần bay thử

Cả năm lần bay dùng mục tiêu 1,00 m. Log không ghi signature cấu hình, nên không
xác định chính xác binary của từng lần.

| Lần | Độ cao lớn nhất | Hiện tượng | Nguyên nhân đã xác định | Kết thúc |
|---|---|---|---|---|
| 1 | 0,30 m | Không lên nổi, kẹt sát sàn | Hover 1400 us quá thấp. M1 chạm trần mixer 1610 us. Hiệu chỉnh độ cao chạm trần +80 us | Failsafe "khong phat hien roi dat" |
| 2 | 0,61 m | Trôi sang phải 0,81 m rồi rơi | Ngưỡng flow quality 80 quá cao nên mất flow khi lên. Strength ToF tụt còn 28 ở 0,6 m | Failsafe "khong phat hien roi dat" |
| 3 | 1,03 m, rồi 1,14 m | Vọt quá mục tiêu ở +0,6 m/s, rơi, rồi bật lên lại | Leo quá nhanh. Khi rơi chạm đất trong failsafe, ga vẫn 1580 us nên drone bật lên | Failsafe "roi xuong khi cat canh" |
| 4 | 1,39 m | Kẹt dưới sàn rồi vọt lên như dây thun | Setpoint chạy theo thời gian lên 0,77 m khi drone còn ở 0,17 m. Sai số và khâu I tích lũy | DISARMED khi va đất |
| 5 | 0,99 m | Dao động lên xuống giữa 0,08 và 0,95 m, chu kỳ khoảng 1,5 s, kèm lắc ngang. LAND thì lật | Setpoint bị kéo theo độ cao đo bằng `fminf(z + 0.15, sp)`. Gain giữ vị trí quá lớn (7°, Kp 6) | TRIPPED, sai số góc |

Quan sát chung: strength ToF thường còn 11 đến 18 ở khoảng 1 m, trong khi gần
đất là 255. Đây vẫn là rủi ro chính khi giữ 1,00 m. Stage B3 của TEST_PLAN kiểm
tra điểm này.

Các sửa sau các lần bay này:

- Bỏ việc kéo setpoint theo độ cao đo. Setpoint tăng đơn điệu.
- Giảm góc giữ vị trí tối đa, giảm gain vận tốc ngang và tốc độ đổi góc.
- Hạ ngưỡng quality flow, sau đó đổi thành ngưỡng trễ `FLOW_MIN_QUALITY` / `FLOW_KEEP_QUALITY`.
- Viết lại cất và hạ cánh thành các pha có xác nhận rời đất, touchdown và ramp motor (Task 3).

Hiệu quả của các sửa này chưa được kiểm chứng bằng chuyến bay.

## 2. Danh sách vấn đề F-01 đến F-12

| ID | Vấn đề | Trạng thái ở `0xA41F1205` |
|---|---|---|
| F-01 | Log không định danh được firmware | Đã có `configSignature` trong telemetry và dòng `[BUILD]`. Chưa có log trên drone |
| F-02 | Dao động độ cao và vọt quá | Cơ chế cũ đã bỏ. Kết quả trên phần cứng chưa kiểm chứng |
| F-03 | Timer cất cánh không hoạt động | Đã sửa ở Task 3 |
| F-04 | Trễ bộ lọc độ cao có thể làm vọt quá | Chưa đo độ trễ đầu cuối |
| F-05 | Mẫu ToF yếu vẫn được tin gần như hoàn toàn | Vẫn là cổng nhị phân strength ≥ 10. Chưa có trọng số theo độ tin cậy |
| F-06 | Trôi ngang và lắc kiểu con lắc | Đã giảm gain, sửa A01, thêm bù quay theo hình học với gain lý thuyết. Chưa kiểm chứng |
| F-07 | Hạ cánh còn lực nâng, nảy hoặc lật | Đã có touchdown latch, mỗi motor chỉ giảm (A04/A05). Chưa kiểm chứng |
| F-08 | Bão hòa mixer và chênh lệch motor | Chưa đo lực đẩy từng motor |
| F-09 | Baro trôi, bước nhảy khi đổi nguồn | Chưa có dữ liệu |
| F-10 | Windup và nhiễu D | Đã có chống windup theo cờ mixer, slew và COAST. Chưa đo |
| F-11 | `dt` sai, nhiễu giữa hai core | Log 2026-11-29: chu kỳ điều khiển 4000 đến 4012 us, MTF 100 Hz, BMP 41 đến 46 Hz. Từ `0xA41F1206` các giá trị max là max cửa sổ 1 s |
| F-12 | Ga hover chỉ là ước lượng | `HOVER_DEFAULT` chưa được hiệu chuẩn bằng Stage E1 |

## 3. Kết quả audit A01 đến A12

Audit do tác vụ viết sổ tay thực hiện, chi tiết trong `docs/drone_manual/AUDIT.md`.

| ID | Nội dung | Trạng thái |
|---|---|---|
| A01 | Bộ đếm mất flow tăng cả khi hold bị chặn trên đất, nên cất cánh luôn failsafe sau 1,5 s | Đã sửa ở `0xA41F1201` |
| A02 | Mốc vị trí bị đặt lại ở calibration, lúc rời đất và lúc hold khóa lần đầu | Giữ nguyên, đã ghi rõ trong ARCHITECTURE mục 8 |
| A03 | AHRS trừ bias online nhưng rate PID và yaw thì không | Đã sửa ở `0xA41F1201` |
| A04 | Mixer dịch ga chung mà vòng độ cao không biết phần bị mất | Mới có một phần: cờ bão hòa. Chưa có back-calculation từ output thật |
| A05 | Lúc touchdown, mixer có thể tăng motor | Đã sửa ở `0xA41F1201` |
| A06 | Mốc độ cao là range mặt đất lúc khởi động, không phải offset 12 cm cố định | Đúng với code. Tài liệu đã sửa |
| A07 | Flow scale theo range đã lọc, tuổi mẫu tính theo lúc đọc UART | Chưa sửa |
| A08 | Flow không bù chuyển động quay | Bù quay từ `0xA41F1201`, gain lý thuyết và chia cos² từ `0xA41F1205`. Cần FLOWCAL để kiểm dấu |
| A09 | Dấu ma trận xoay yaw của odometry có thể ngược | Chưa sửa. Cần bài xoay yaw trên giá |
| A10 | Hợp nhất sửa nhiều lần trên cùng một mẫu | Chưa sửa |
| A11 | Bias flow học khi chưa xác nhận IMU đứng yên | Đã sửa ở `0xA41F1206`: zero flow tiếp tục học khi DISARMED, IMU đứng yên và drone nằm trên mặt đất calibration (`FLOW_BIAS_TRACK_ENABLE`). Chưa kiểm chứng trên phần cứng |
| A12 | Giới hạn I của rate PID chỉ cho vài µs, `dt` bị kẹp, đọc MPU không dùng DRDY | Chưa sửa. Đổi giới hạn I là đổi tuning, cần đo trên giá |

## 4. Nhật ký cấu hình

| Cấu hình | Nội dung chính |
|---|---|
| Task 0 | Ghi lại kiến trúc gốc |
| Task 2 | Mutex AUX có giới hạn thời gian chờ. OLED không truyền I2C khi bay. Đọc UART trước và sau BMP. Thêm chẩn đoán timing vào telemetry v4 |
| Task 3 | Chia cất và hạ cánh thành pha. Xác nhận rời đất liên tục. Touchdown, ramp motor. Sửa F-03 |
| Task 4 | Cất cánh trên mặt nghiêng: chụp tư thế, mixer mặt đất có giới hạn, chuyển giao mixer |
| Task 5 (`0xA41F0501`) | Mailbox lệnh nguyên tử, seqlock độ cao, chặn NaN/Inf, ESC idle trước khi tạo task |
| Task 6 (`0xA41F0601`) | MPU phải đọc lại đúng cấu hình. LAND gọi lại không reset pha |
| Task 9 | Chuẩn hóa flow theo độ cao của từng mẫu, vị trí tính bằng mét |
| Task 10 | Bù trọng tâm bằng mixer thay cho angle trim. Profile thẳng đứng nhẹ hơn |
| Task 11 (`0xA41F1101`) | Đổi dấu bù trọng tâm vì pin lệch về sau. Telemetry v5 |
| `0xA41F1122` | Nhiều thay đổi tham số không có tài liệu, chỉ thấy qua comment trong code. Ví dụ: mục tiêu 0,80 m, `HOVER_DEFAULT` 1495, `CG_PITCH_COMP_US_AT_HOVER` -8, `FLOW_X_SIGN` -1, `ALT_POS_KP` từ 0,70 xuống 0,50, `ALT_VEL_KP_US_PER_MPS` từ 80 xuống 50, `ALT_SETPOINT_SLEW_MPS` từ 0,15 lên 0,30, `POS_HOLD_MIN_ALT_M` 0,25, ngưỡng trễ quality flow |
| `0xA41F1201` | Sửa A01, A03, A04/A05 (touchdown latch). Thêm bù quay flow và FLOWCAL (gain mặc định 0). Tự mở lại UART MTF. Dừng khâu I độ cao khi COAST |
| `0xA41F1202` | `ALT_TARGET_M` từ 0,80 lên 1,00 m. Thêm tên OLED cho 4 lý do failsafe. Viết lại bộ tài liệu, thêm `tools/gen_params.py`. Sender in "1.00m" thay cho "0.80m" (drone không dùng `targetCm` trong gói lệnh). Bỏ WiFi AP và log trên flash của sender. Thêm `tools/serial_log.py` để lưu Serial ra file .txt trên laptop |
| `0xA41F1203` | Thêm chế độ OTA: lệnh `CMD_OTA` (`8 OTA YES` trên sender), chỉ khi DISARMED. Drone phát WiFi `OTA_AP_SSID` trên `WIFI_CHANNEL`, ESC giữ 1000 us khi ghi flash. Firmware lên khoảng 1,06 MB. Thêm docs/UPLOAD_AND_LOG.md |
| `0xA41F1204` | OLED trực tiếp: trang góc và bốn motor vẽ cả khi bay, bật sẵn khi khởi động (`OLED_LIVE_DEFAULT` 1), lệnh `CMD_OLED_LIVE` (`7`) bật/tắt khi DISARMED. Đổi đánh đổi cũ: BMP388 mất mẫu khi OLED giữ bus. Serial TX buffer `SERIAL_TX_BUFFER` 2048 byte, bỏ khoảng trễ 12 ms của vòng điều khiển lúc nhận TAKEOFF |
| `0xA41F1205` | Bù quay flow theo hình học: `v = (flow − gain·ω·h) / cos²θ`, gain lý thuyết `FLOW_GYRO_GAIN_FWD` +1 và `FLOW_GYRO_GAIN_RIGHT` -1 thay cho 0. Bù trôi yaw: đo tốc độ trôi còn dư khi DISARMED đứng yên, trừ khỏi gyro z từ lúc ARM (`YAW_DRIFT_COMP_ENABLE`). Lý do: log thử tay 2026-11-29 cho thấy nghiêng 10 đến 15° làm vị trí trôi tới 1,2 m và gây `POS UNSAFE` |
| `0xA41F1206` | Rà soát firmware theo cách ArduPilot, Betaflight và firmware_lab tổ chức hệ thống. (1) Driver BMP388/BMP390 chế độ NORMAL 50 Hz thay thư viện Adafruit BMP3XX chạy FORCED: mỗi lần đọc chỉ một lượt 7 byte, không còn ghi lại cấu hình và chờ bận 5 ms. Công thức bù đã so với `bmp3.c` của Bosch. Hằng `BMP_POLL_MS`. (2) Bộ đệm RX của UART MTF `MTF_RX_BUFFER` 1024 byte, vì log đo backlog 216 trên 256 byte mặc định. (3) Watchdog vòng điều khiển bằng `esp_timer`, `CONTROL_WDT_TIMEOUT_MS`: khi khác DISARMED mà vòng điều khiển treo thì cắt xung ESC và khởi động lại. Pre-arm từ chối nếu watchdog không tạo được. (4) Sửa A11: học lại zero flow khi DISARMED, IMU đứng yên, trên mặt đất (`FLOW_BIAS_TRACK_ENABLE`, `FLOW_BIAS_TRACK_TAU_S`, `FLOW_BIAS_TRACK_MAX_ALT_M`). (5) Các giá trị max chẩn đoán timing tính theo cửa sổ 1 s, không còn bão hòa từ lúc boot. Bố cục telemetry v5 không đổi. (6) Snapshot OLED chụp 10 Hz thay vì 250 Hz. (7) Bỏ code chết: THRUST_EXPO và hàm tuyến tính hóa lực đẩy (luôn tắt), công tắc ENABLE_AUTO_CALIB (cho phép bay không hiệu chuẩn IMU), RATE_I_LIMIT (không dùng), biến pendingTargetCm và bộ đếm đọc snapshot không ai đọc. Không đổi tuning, bộ lọc, tần số PWM, OTA hay đường ghi log. Flash từ 1 062 210 xuống 1 060 030 byte, RAM tĩnh từ 58 256 xuống 58 160 byte. Bộ đệm RX 1024 byte cấp phát lúc chạy. Chưa chạy trên phần cứng |
| `0xA41F1207` | Chuyển drone sang ESP32-S3-DevKitC-1 44 chân. (1) Chân mới: ESC M1 11, M2 13, M3 14, M4 12; MPU6050 SDA 41, SCL 40, INT 42; BMP388 và OLED SDA 21, SCL 47; MTF01P RX 1, TX 2. GPIO13, 14, 21 giữ số cũ, các chân cũ còn lại không có hoặc không dùng được trên S3. Chân được chọn cùng mạch in một lớp mới trong `PCBDroneDesign/`. (2) LEDC 14 bit (`ESC_PWM_BITS`), chốt duty bằng `duty_start` và `low_speed_update`, `static_assert` cho `ESC_PWM_HZ` và `ESC_PWM_BITS`. (3) Đọc MPU6050 theo xung INT data-ready (`IMU_DRDY_ENABLE`, `MPU_INT_PIN`, `IMU_DRDY_TIMEOUT_MS`), tự quay về đếm `micros()` khi không có xung. (4) Giữ MAC drone cũ bằng `esp_wifi_set_mac()` (`DRONE_FIXED_MAC`) để sender không phải nạp lại. (5) `main/cali/cali.ino` dùng cùng chân, `escPin1..4` trùng M1..M4. Không đổi tuning, bộ lọc, tần số PWM, telemetry hay gói lệnh. Flash 1 046 172 byte. Chỉ mới biên dịch, chưa chạy trên phần cứng |
| `0xA41F1208` | Đổi chân cảm biến cho mạch in một lớp `PCBDroneDesign/v4`, để mọi đường mạch nằm trên một lớp đồng mà không cần dây nối hay cầu 0 Ω. MPU6050 SCL 41, SDA 40, INT 39 (`MPU_SCL`, `MPU_SDA`, `MPU_INT_PIN`). BMP388 và OLED SCL 1, SDA 2 (`AUX_SCL`, `AUX_SDA`). MTF01P RX 21, TX 47 (`MTF_RX_PIN`, `MTF_TX_PIN`). ESC giữ nguyên. Mạch v4 cắm OLED xoay 180 độ, firmware quay hình bằng `OLED_ROTATION` 2. Không đổi tuning, bộ lọc, telemetry hay gói lệnh. Flash 1 046 184 byte. Chỉ mới biên dịch, chưa chạy trên phần cứng |

Bản `0xA41F1122` của firmware được lưu ở `backup/drone_alt_hold_1m_cfgA41F1122.ino.orig`, bản `0xA41F1202` ở `backup/drone_alt_hold_1m_cfgA41F1202.ino.orig`, bản `0xA41F1203` ở `backup/drone_alt_hold_1m_cfgA41F1203.ino.orig`, bản `0xA41F1204` ở `backup/drone_alt_hold_1m_cfgA41F1204.ino.orig`, bản `0xA41F1205` ở `backup/drone_alt_hold_1m_cfgA41F1205.ino.orig`.
