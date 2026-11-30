# Chương 6. Công cụ, firmware và thời gian

Phép tính đúng còn phải đến đúng lúc. Chương này dựng phần khung để chương 7–9 có dữ liệu mới, thời gian rõ và đầu ra kiểm được. Triển khai firmware mới trong thư mục riêng, ví dụ `firmware_rebuild/flight_controller/`; giữ source cũ để đối chiếu. Lịch Hz dưới đây là đề xuất cần đo, chưa có benchmark board cho hệ mới.

## 6.1. Toolchain: từ source tới chương trình có thể truy lại

Bộ công cụ build (toolchain) gồm Arduino CLI, compiler/core hỗ trợ board và thư viện. Khác core có thể khác API LEDC/callback ESP-NOW. Môi trường viết sách có CLI `1.5.2-rc.1` nhưng truy cập core packages bị AccessDenied, nên chưa compile ESP32; chi tiết ở [PROGRESS.md](../PROGRESS.md).

Trên máy có core cho board, dùng các lệnh sau. Thay `<...>` bằng giá trị thật; nạp chỉ khi tháo cánh và có đường dừng.

```powershell
arduino-cli version
arduino-cli core list
arduino-cli lib list
arduino-cli board list
arduino-cli board details --fqbn <FQBN_BOARD_DA_NHAN_DANG>
arduino-cli compile --fqbn <FQBN_BOARD_DA_NHAN_DANG> --warnings all --output-dir .\build .\firmware_rebuild\flight_controller
arduino-cli upload --fqbn <FQBN_BOARD_DA_NHAN_DANG> --port <COM_PORT> --input-dir .\build .\firmware_rebuild\flight_controller
```

`FQBN` là định danh board đầy đủ; chọn board/options từ `board details`, không dùng ESP32 Dev Module cho C3/S3. Chốt phiên bản core/thư viện rồi compile. Lưu CLI/core/compiler/FQBN/options, thư viện được link, hash source/config/calibration/binary và log build. API core 2.x/3.x cần adapter trong lớp phần cứng, không rải vào estimator.

**Thực hành 6.1 — build có thể truy lại.** Đầu vào: máy phát triển, board nhận dạng được, firmware riêng; chưa nối nguồn lực motor.

1. Chạy các lệnh liệt kê, chọn FQBN/options, compile với warnings và lưu binary/log.
2. Ghi versions/hashes; kiểm warning về kiểu số, packet đóng gói và thời gian.
3. Nạp không cánh: boot/reset ở DISARMED, bốn output về `pulse_stop`; mất link không tự ARM.

Đạt khi build không lỗi và truy được môi trường của binary. Sai nếu đổi core không ghi lại, callback không khớp hoặc boot làm motor chạy. Dừng bằng đầu ngắt nguồn lực nếu xung ngoài dự kiến; sửa backend trước nối cánh.

## 6.2. Chia module theo hợp đồng dữ liệu

Driver trả “đo gì, khi nào, hợp lệ không”; estimator trả trạng thái; controller trả lệnh; allocator trả lệnh từng motor. Tách trách nhiệm giúp tìm tầng đầu tiên sai.

| Module | Đầu vào → đầu ra | Quy tắc |
|---|---|---|
| `board_config/manifest` | cấu hình → cấu hình được kiểm | danh tính/đơn vị/hash; chưa đo thì chặn ARM |
| `imu_driver` | I2C/DRDY → `ImuSample` | đọc burst; timeout/ID; thời điểm thu mẫu |
| `mtf_driver` | UART → `RangeFlowSample` | sum8; range/flow cùng khung tin; seq/time map |
| `bmp_driver` | AUX → `PressureSample` | mẫu mới/thời gian chuyển đổi; không chặn IMU |
| `calibration` | raw → SI trong B | cùng bias/rates cho AHRS/PID/flow |
| `attitude` | IMU mới → q/rates/history | q_EB liên tục, đổi sang W tại ARM |
| `navigation` | sự kiện + history → trạng thái/sức khỏe | t_h/t_xy riêng; báo mẫu muộn/lặp/gap |
| `controllers` | trạng thái + quỹ đạo → lệnh | dt riêng; một nơi sở hữu mỗi I |
| `allocator/output` | lệnh → final/inverse | giới hạn/slew/blend phản ánh trong residual |
| `modes/safety` | lệnh + sức khỏe → quyền điều khiển | ARM rõ; KILL latch; touchdown không tăng motor |
| `command_link` | packet → lệnh đã xác thực | peer/session/seq/CRC; KILL riêng |
| `log/telemetry` | bản ghi → đường truyền | hàng đợi hữu hạn; bỏ log được, không chặn control |

Đối chiếu phần tái dùng/thay ở [AUDIT §7](../AUDIT.md). Dưới đây là mã giả hợp đồng, chưa là C++ firmware:

```text
SampleHeader = {seq, t_sample_us, t_receive_us, t_publish_us,
                valid, flags, stream_id, sensor_epoch}
ImuSample = {header, raw_accel, raw_gyro, temperature, clip_flags}
RangeFlowSample = {header, range_mm, flow_raw_xy, status,
                   strength, quality, protocol_metadata}
StateSnapshot = {q_WB, omega_B, z_CG, vz_CG, h_bottom, vz_bottom,
                 p_W_xy, v_W_xy, t_h, t_xy, ages,
                 imu_ok, height_ok, flow_data_ok, xy_estimate_ok,
                 xy_control_eligible, bounds, source, WHY}
MotorResult = {requested, allocated, final[4], effective, residual}
```

Bản chụp trạng thái (snapshot) phải nhất quán: không đọc q mới với z/age cũ khi writer đang sửa. Dùng mutex ngắn, double buffer hoặc copy có sequence check với đồng bộ/memory ordering đúng. `volatile` không làm nhiều trường thành một giao dịch atomic. Mỗi bus/parser có một chủ sở hữu; OLED bỏ lượt nếu AUX bận, không truyền khi bay.

## 6.3. Một đồng hồ, nhiều trục thời gian

`t_sample/t_receive/t_publish` và tuổi mẫu đã học ở §3.3. MTF có uptime 32-bit ms cần xử lý wrap/reboot rồi map sang đồng hồ MCU 64-bit đơn điệu. Đo offset, drift và trễ bên trong; nếu tạm dùng `receive−latency_estimate` thì ghi độ không chắc. Khung 27 byte ở 115200/8N1 mất `27*10/115200≈2,34 ms` trên dây, chưa tính sensor.

Navigation có hàng đợi hữu hạn sắp lại thứ tự tới watermark `now−reorder_lag`; khởi điểm 10 ms cần đo. **IMU không chờ cửa sổ này:** Core1 cập nhật q/rates/history ngay. Nav nội suy history tại sample time; thiếu hai đầu để nội suy hoặc quá tuổi thì loại. History khoảng 0,5 s chưa cho phép nhận mẫu cũ 0,5 s.

`t_h` cho observer đứng, `t_xy` cho flow/odometry, `t_imu` cho attitude history; mỗi luồng có seq/time đã dùng riêng. Range và flow cùng tin có thể cập nhật cả t_h lẫn t_xy. Baro alignment không làm t_h tiến để loại range/flow. Sự kiện tới ngoài reorder window vẫn nhận được nếu mới hơn trạng thái liên quan và còn fresh; cũ/lặp thì loại có counter. Baseline chưa rewind toàn bộ trạng thái.

## 6.4. Lịch chạy và dt thật

![Timeline đề xuất](../figures/06_timeline.svg)

*Hình 6.1. Nhịp danh định minh họa; dùng timestamp thật. PWM 200 Hz không phát mọi command của controller 250 Hz.*

| Công việc | Nhịp đề xuất | Kiểm trên board |
|---|---:|---|
| IMU/q/history | 1 kHz, Core1 | mẫu mới, gap, runtime |
| Rate/allocator/output | 250 Hz, Core1 | period 4 ms; WCET mục tiêu <2 ms khi có tải |
| Angle P | 125/250 Hz đồng bộ | dt_angle riêng |
| z/XY ngoài | 50 Hz, Core1 | khoảng 20 ms; health kiểm mỗi rate tick |
| MTF/nav | sensor khoảng 100 Hz, Core0 | tuổi mẫu/hàng đợi/bỏ mẫu |
| BMP3xx | 25–50 Hz, Core0 AUX | đo conversion/cadence mới |
| Radio status | 10 Hz, Core0 thấp | chỉ giám sát |
| Log chọn theo bài | 100–250 Hz, Core0 thấp | byte budget/drops |
| OLED | ≤4 Hz disarmed/idle | bỏ lượt nếu bus bận |
| PWM | 200 Hz nếu ESC hỗ trợ | scope period/pulse/phase |

`dt=(now_us−previous_update_us)/1e6` [s]. Tick mất 7 ms thì ghi 0,007 s và deadline miss, không clamp về 4 ms hay chạy bù nhiều PID bằng mẫu cũ. Ngoài miền dt hợp lệ áp policy giữ I/hạ cấp/dừng, không tiếp tục vô hạn. Chạy hai core vẫn bị ảnh hưởng bởi Wi-Fi/flash/critical section.

**Thực hành 6.2 — scheduler có tải.** Đầu vào: board không cánh/output stop, diagnostic/logger; analyzer nếu có.

1. Ghi dt/age/runtime, deadline misses, queue depth/drops.
2. Bật BMP, radio, logger từng phần; OLED chỉ disarmed. So phân vị và worst observed với baseline.
3. Scope rate tick/PWM; PWM 5 ms và rate 4 ms có thể ghi đè command trước xung mới.
4. Bơm đầy queue bằng phát lại; counter phải tăng nhưng control không bị chặn, gap được báo.

Đạt khi thỏa budget dưới tải và mất log công khai. Sai nếu backlog mà age≈0 hoặc scope thấy miss nhưng dt luôn 4 ms. Dừng thử/output, sửa lịch/ownership trước tuning.

## 6.5. Cấu hình: biết số nào, đo số nào

Lưu schema version, hardware/build/config/calibration ID và đơn vị. GPIO đã đối chiếu có thể điền; geometry, bias/scale, S_flow/K_rot, noise/latency, ESC bounds, c_hover(V), k_c và gains phải đo. Validator kiểm finite/dải/đơn vị/danh tính/hiệu lực phép đo; thiếu thì chặn ARM có WHY.

Moment trim/feedforward=0 sau cân cơ khí là quyết định baseline; gyro bias=0 chưa chứng minh calibration. Đổi mounting/chip/range làm calibration liên quan hết hiệu lực. Loader production vẫn cần triển khai.

## 6.6. Log phải đủ nhanh và đủ nhỏ

115200/8N1 cần 10 bit/byte: trần `115200/10=11520 byte/s=11,52 kB/s` (kB thập phân). Record 248 byte×250 Hz là 62 kB/s; buffer chỉ trì hoãn tràn. Stream rate 40 byte×250 Hz=10 kB/s cộng nav 64 byte×100 Hz=6,4 kB/s đã 16,4 kB/s trước overhead, không vừa 115200.

Tách binary stream theo bài hoặc đo baud cao hơn: 460800 có trần 46,08 kB/s, chỉ dùng sau kiểm USB bridge/receiver/file writer. Lưu seq/time/schema/unit; không trộn text/CSV vào cổng binary. Logger được bỏ bản ghi có counter, không chặn controller. Status 10 Hz/log lịch sử 2 Hz chưa đủ tuning rate.

Fast log giữ gyro/rate_sp, P/I/D, request/final4/inverse/residual, dt/runtime. Sensor log giữ raw/calibration/time/status/quality/q/geometry/pressure/flow/bounds; event giữ mode/phase/WHY/session/commandseq. Thu tới `stop_commanded/PWM_at_stop` của cả bốn output, rồi chờ/quan sát rotor dừng thật trước lại gần.

**Thực hành 6.3 — byte budget.** Đầu vào: record size/rates thật, receiver/recorder; không cánh.

1. Tính `Σ(record_bytes*Hz)` gồm header/checksum/event.
2. Thu liên tục 60 s; so record dự kiến/nhận, seq gaps, mức đầy ring và file bytes.
3. Giảm/tách stream hoặc đo baud cao hơn nếu có drops; thử dưới tải BMP/radio.

Đạt khi throughput có dự trữ và không deadline miss. Sai nếu buffer tăng mãi/log bị cắt không báo. Dừng capture, giữ output stop, sửa budget trước kết luận PID.

## 6.7. Chạy mã tham chiếu trên host

[reference_core.py](../examples/reference_core.py) và [reference_selfcheck.py](../examples/reference_selfcheck.py) dùng thư viện chuẩn, Python≥3.10. Từ workspace root:

```powershell
python docs/drone_manual/examples/reference_core.py
python docs/drone_manual/examples/reference_selfcheck.py
```

Đã chạy 7 nhóm PASS: phép quay/ARM, mixer/final AW, observer/dt/duplicates/gap, hình học CG–đáy, flow/lever arm, AW nhiều nhịp và bất biến mode. Đây là kiểm phép tính và phát lại trên host. Chưa có parser/time map/reorder production, đồng bộ MCU, config loader, PWM, FSM đầy đủ, mô phỏng lực đẩy hoặc anchor. `paired_frame` minh họa hai timeline; `TeachingModes` dùng packet đã validate/bool Python, chưa chứng minh atomic ESP32.

## 6.8. Tự kiểm tra và đáp án

1. Sample 100 ms, publish 111 ms, now 112 ms: age? **12 ms; 1 ms chỉ là tuổi publication.**
2. Vì sao reorder 10 ms không áp lên IMU? **IMU age gate đề xuất 8 ms; attitude/rate cập nhật ngay, nav dùng history.**
3. Record 80 byte×200 Hz vừa UART115200? **Không: 16 kB/s vượt 11,52 kB/s trước overhead.**
4. Range đã cập nhật t_h thì bỏ flow cùng tin? **Không; flow có t_xy/dedup riêng.**
5. Python PASS chứng minh LEDC pulse đúng? **Chưa; compile backend và scope trên đúng board/ESC.**
