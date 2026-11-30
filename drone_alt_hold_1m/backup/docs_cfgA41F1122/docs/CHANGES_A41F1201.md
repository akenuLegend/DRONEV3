# Bản sửa cấu hình 0xA41F1201

Bản này sửa `drone_alt_hold_1m.ino` từ cấu hình `0xA41F1122`. Bản gốc được lưu ở
`backup/drone_alt_hold_1m_cfgA41F1122.ino.orig`. Thư mục `backup/` không nằm
trong sketch nên Arduino không biên dịch nó.

Bản này chỉ mới được biên dịch bằng `arduino-cli` với core `esp32:esp32` 3.3.11.
Chưa chạy bước nào trên phần cứng. `docs/TEST_PLAN.md` vẫn là cổng bắt buộc,
bắt đầu lại từ Stage A. Khi khởi động, Serial phải in `cfg=0xA41F1201`.

Telemetry vẫn là v5, 248 byte. `sender_1m.ino` không cần sửa.

## Các thay đổi

| # | Vấn đề | Nguồn | Thay đổi trong code |
|---|---|---|---|
| 1 | TAKEOFF bị failsafe "mat flow qua 1.5s" khi còn trên đất | Audit A01/C01 | `updatePositionHold()` chỉ cộng `positionFlowLostS` khi hold được phép chạy (`holdEligible`) mà flow hỏng. Khi hold bị chặn có chủ ý, bộ đếm về 0. |
| 2 | AHRS trừ bias gyro online, rate PID và yaw heading thì không | Audit A03/C03 | `estimateAttitude()` trừ `ahrs.b*` cho cả ba. Bias online chỉ học khi `FS_DISARMED` và bị kẹp ở ±3 deg/s. |
| 3 | Optical flow không bù chuyển động quay | Audit A08, firmware_lab `estimateHorizontalVelocity()` | Trừ `GAIN * rate_trễ * h` trước median/EMA. Gain mặc định bằng 0 nên hành vi giữ như cũ cho đến khi đo FLOWCAL. |
| 4 | Lúc touchdown, mixer có thể đẩy motor lên lại | Audit A04/A05/C04 | Từ lúc commit touchdown, mỗi motor chỉ được giảm. |
| 5 | UART MTF01P câm sau brownout thì không tự hồi | firmware_lab `readOpticalFlow()` | Không có byte trong 1 s thì `end()`/`begin()` lại UART1, tối đa 1 lần mỗi giây. |
| 6 | Khâu I cao độ tích phân trên số liệu ngoại suy | firmware_lab `updateAltitudeHoldControl()` | Khi `source == ALT_SOURCE_COAST`, khâu I đứng yên. |

### Chi tiết lỗi 1

`suppressHold` bằng true suốt pha ground transition. Bản cũ vẫn cộng
`positionFlowLostS` mỗi tick. `updateAltitudeSafety()` gọi
`startLanding(true, "mat flow qua 1.5s")` khi bộ đếm vượt 1,5 s. Ga ramp từ
1050 us với tốc độ 200 us/s nên cần 1,65 s mới tới mốc 1380 us. Vì vậy failsafe
luôn kích trước khi drone có lực nâng.

### Chi tiết thay đổi 3

Khi thân drone xoay với tốc độ omega, ảnh mặt đất trượt qua camera với vận tốc
khoảng omega × h, dù drone không tịnh tiến. Ở h = 0,8 m, 10 deg/s tạo ra
0,14 m/s vận tốc giả. Con số này lớn so với `POS_HOLD_MAX_VEL_MPS = 0,35`.
Vòng position hold nghiêng drone để sửa, rate sinh flow giả, rồi vòng lại
nghiêng thêm.

Dấu của gain phụ thuộc hướng lắp MTF01P, nên firmware không tự đoán. Hai hằng
số `FLOW_GYRO_GAIN_FWD` và `FLOW_GYRO_GAIN_RIGHT` mặc định bằng 0. Lấy giá trị
bằng bài đo FLOWCAL dưới đây.

## Bài đo FLOWCAL

Chạy bài đo khi đã tháo cánh quạt và drone ở DISARMED.

1. Cấp nguồn, để drone đứng yên trên sàn 5 giây cho đến khi Serial in `[ALT] CAL OK`.
2. Cầm drone cao khoảng 0,5 đến 0,8 m trên sàn có vân rõ, đủ sáng.
3. Lắc quanh trục pitch (chúc mũi lên xuống) khoảng 1 đến 2 lần mỗi giây, biên độ 10 đến 20 độ. Giữ tâm drone đứng yên, không tịnh tiến.
4. Làm lại với trục roll.
5. Cứ 3 giây Serial in một dòng, ví dụ:
   `[FLOWCAL] FWD gain=-0.84 delay=40ms r2=0.91 n=210 | RIGHT gain=+0.79 delay=40ms r2=0.88 n=190`
6. Chỉ lấy dòng có r2 từ 0,6 trở lên ở cả hai trục. Lặp 3 lần rồi lấy trung vị.
7. Ghi gain vào `FLOW_GYRO_GAIN_FWD` và `FLOW_GYRO_GAIN_RIGHT`, ghi delay vào `FLOW_GYRO_DELAY_MS`, rồi đổi `FLIGHT_CONFIG_SIGNATURE`.
8. Nạp lại firmware và lặp bài lắc. Lúc này telemetry `flowForwardMps` và `flowRightMps` phải gần 0 khi chỉ xoay.
9. Rút nguồn và cấp lại trước khi bay, để calibration IMU và calibration độ cao chạy lại khi drone đứng yên.

Nếu r2 thấp, có thể drone đã bị tịnh tiến khi lắc, sàn thiếu vân, hoặc
`flowQuality` dưới 40. Telemetry có giá trị quality để kiểm tra.

## Những việc chưa làm

- Bù điện áp pin cho hover feed-forward như firmware_lab. Phần cứng chưa có cầu chia áp. DESIGN đề xuất GPIO34.
- Giới hạn khâu I của rate PID: `RATE_I_LIMIT_PR = 20` tính bằng deg·s, nhân `KI = 0,40` chỉ ra 8 us (audit A12). Sửa chỗ này làm đổi tuning, nên cần đo trên giá thử trước.
- Dấu ma trận xoay yaw cho odometry (audit A09). Cần kiểm tra bằng bài xoay yaw trên giá.
- Các tài liệu trong `docs/` vẫn mô tả cấu hình `0xA41F1101` với mục tiêu 0,50 m và hover 1430 us. Code hiện tại dùng 0,80 m và 1495 us.
