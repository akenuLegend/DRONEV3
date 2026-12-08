# Kiến trúc flight controller

Tài liệu này mô tả code của cấu hình `0xA41F1208` (ESP32-S3-DevKitC-1). Giá trị của mọi hằng số nằm
trong [PARAMETERS.md](PARAMETERS.md). Ở đây chỉ ghi tên, để tài liệu không lệch
khỏi code khi đổi tham số.

Mục tiêu điều khiển là giữ khoảng cách đáy drone tới mặt đất bằng
`ALT_TARGET_M` (0,50 m) và giữ vị trí ngang tại mốc lấy sau khi rời đất.

## 1. Luồng dữ liệu tổng quát

```text
MPU6050 ─ 1 kHz, theo xung INT ─> trung bình IMU_OVERSAMPLE mẫu ─> Madgwick ─> pitch/roll/yaw, rate
                                                                     │
MTF01P range ─> lọc + bù nghiêng ─┐                                  │
BMP388 ───────> lọc + căn offset ─┴─> hợp nhất độ cao ─> z, Vz       │
                                         │                           │
              vòng độ cao: z -> Vz setpoint -> PI -> ga ─────────────┤
                                                                     │
MTF01P flow ─> lọc, chuẩn hóa theo h, bù quay (gyro trễ) ─> v_forward, v_right
              ─> tích phân vị trí ─> vòng vị trí ─> pitch/roll setpoint
                                                                     │
              vòng góc ─> vòng rate ─> mixer X ─> 4 ESC <────────────┘
```

## 2. Thực thi, core và chia sẻ dữ liệu

| Ngữ cảnh | Core | Nhịp | Việc |
|---|---|---|---|
| `loop()` | 1 | `SAMPLE_HZ`, theo xung INT của MPU6050 | Đọc MPU6050, cộng dồn mẫu |
| `controlTick()` | 1 | `CONTROL_HZ` | Ước lượng tư thế, điều khiển, mixer, ghi ESC |
| `altitudeTask` | `ALT_TASK_CORE` | 1 tick RTOS | Parse MTF01P, đọc BMP388, hợp nhất độ cao và flow |
| `espnowTask` | `ESPNOW_TASK_CORE` | Theo gói | Kiểm tra gói lệnh, ghi mailbox |
| `telemTask` | `TELEM_TASK_CORE` | `TELEM_HZ` | Gửi telemetry v7 về sender |
| `oledTask` | `OLED_TASK_CORE` | `OLED_MS` | Vẽ OLED. Trang thường chỉ khi không bay. Khi `oledLive` bật thì vẽ cả lúc bay, và BMP388 mất mẫu trong lúc OLED giữ bus |
| `otaTask` | `OTA_TASK_CORE` | 10 ms | Chỉ tạo sau lệnh `CMD_OTA`. Bật WiFi `OTA_AP_SSID`, chạy `ArduinoOTA` |
| `ctrl_wdt` (esp_timer) | 0 | 10 ms | Watchdog vòng điều khiển, xem mục 10 |

Quy tắc chia sẻ dữ liệu:

- `altitudeTask` là nơi duy nhất ghi snapshot độ cao. Core 1 đọc bằng seqlock. Nếu đọc 4 lần đều trùng lúc ghi, core 1 giữ bản đọc được gần nhất. Snapshot cũ hơn `ALTITUDE_SNAPSHOT_STALE_MS` bị coi là mất nguồn.
- Lệnh từ ESP-NOW đi qua mailbox nguyên tử. Một lệnh thường không ghi đè lệnh đang chờ, nhưng `KILL` luôn được ghi đè. Vòng điều khiển lấy và xóa lệnh trong một thao tác.
- Core 1 ghi cos nghiêng, rate pitch/roll và cờ "DISARMED và IMU đứng yên" vào biến `volatile` 32 bit. Core 0 đọc để bù nghiêng range, bù quay flow và học lại zero flow.
- UART1 của MTF01P có bộ đệm RX `MTF_RX_BUFFER`. Bộ đệm mặc định 256 byte của core chỉ hơn mức backlog 216 byte đo được ngày 2026-11-29.
- `loop()` ngủ trong `ulTaskNotifyTake()` cho tới khi ngắt trên `MPU_INT_PIN` báo MPU6050 có mẫu mới, rồi đọc ngay. Bản ESP32 classic tự đếm `SAMPLE_US` bằng `micros()`. Đồng hồ của MPU6050 và ESP32 lệch nhau, nên cách cũ thỉnh thoảng đọc một mẫu hai lần hoặc bỏ sót một mẫu. Lúc khởi động, `imuDrdyBegin()` đếm xung trong 50 ms và chỉ bật chế độ này khi thấy ít nhất 40 xung. Nếu đang chạy mà không có xung trong `IMU_DRDY_TIMEOUT_MS`, firmware tắt ngắt và quay về cách đếm `micros()` cho tới lần khởi động sau. Nếu một lần chờ nhận về hơn một xung, vòng lặp đã trễ: cờ overrun bật và `imuDrdySkipped` cộng số mẫu bị bỏ.
- Vòng điều khiển không chờ khóa, queue hay bus I2C/UART nào. BMP388 và OLED dùng chung bus qua mutex, BMP chờ tối đa `AUX_MUTEX_WAIT_MS`.

Thứ tự trong một `controlTick()`: đọc snapshot độ cao, làm sạch giá trị không
hữu hạn, cập nhật link và xử lý lệnh, ước lượng tư thế, cập nhật odometry ngang,
kiểm tra failsafe độ cao và vị trí, chạy mode hiện tại, ghi ESC, rồi mới phát
telemetry, Serial và OLED. Snapshot OLED được chụp cùng nhịp telemetry `TELEM_HZ`.
Cuối tick, vòng điều khiển báo cho watchdog rằng tick đã xong.

## 3. Ước lượng tư thế

- Lúc khởi động, `calibrateImu()` lấy mẫu theo lô `CAL_BATCH`. Hai lô liên tiếp phải khớp trong `CAL_CONVERGE_DPS` và `CAL_ACC_MOVE_G`, tối đa `CAL_MAX_BATCH` lô. Kết quả là bias gyro, offset nằm ngang và độ lớn trọng lực tham chiếu.
- Madgwick dùng accel với trọng số giảm dần khi độ lớn accel lệch khỏi 1 g, theo hai ngưỡng `ACC_DEV_FULL` và `ACC_DEV_ZERO`.
- Khi bay, accel đo lực đẩy cộng gia tốc thẳng, không đo được trọng lực. Drone nghiêng và tăng tốc ngang thì accel vẫn vuông góc với mặt cánh, nên Madgwick kéo góc ước lượng về 0 trong khi góc thật còn nghiêng. Từ `0xA41F1218`, khi `FLOW_AIDED_ATT_ENABLE` bật, sau khi rời đất, từ `POS_HOLD_MIN_ALT_M` và khi flow, range còn mới, firmware tính góc đo = góc từ accel − atan(gia tốc ngang từ flow / g). Gia tốc ngang là đạo hàm vận tốc flow lọc theo `FLOW_AID_DERIV_TAU_S`, cộng thành phần quay yaw. Accel và góc ước lượng qua hai tầng lọc `FLOW_AID_MATCH_TAU_S` để có cùng độ trễ với chuỗi flow. Sai số (góc đo − góc ước lượng), kẹp trong `FLOW_AID_ERR_LIMIT_DEG`, nhân `FLOW_AID_GAIN_PER_S` rồi cộng vào gyro chỉ cho Madgwick; rate PID vẫn dùng gyro gốc. Trong lúc này bước accel của Madgwick tắt. Mẫu có gia tốc vượt `FLOW_AID_MAX_ACCEL_MPS2` thì bỏ qua và giữ góc theo gyro.
- Sai số vượt `FLOW_AID_FAULT_ERR_DEG` liên tục `FLOW_AID_FAULT_S` (chỉ đếm sau `FLOW_AID_FAULT_ARM_S` kể từ lúc bật) nghĩa là flow và IMU mâu thuẫn, thường do dấu `FLOW_X_SIGN`/`FLOW_Y_SIGN` sai. Firmware tắt hỗ trợ góc và giữ vị trí, chuyển FAILSAFE hạ cánh với lý do `flow/IMU mau thuan`, chốt tới khi DISARM. Chốt này chỉ là lớp dự phòng: mô phỏng với dấu flow sai cho thấy nó bật khi drone đã lệch 1,2 đến 2 m. Bài B2 bước 4 mới là cách kiểm dấu.
- Bias gyro online của Madgwick chỉ được học khi DISARMED, drone đứng yên và accel tin cậy. Bias này bị kẹp trong ±`GYRO_ONLINE_BIAS_MAX_DPS`.
- Cùng một gyro đã trừ cả bias khởi động lẫn bias online được dùng cho Madgwick, rate PID và tích phân yaw.
- Rate qua bộ lọc PT2 `GYRO_LPF_HZ` và `GYRO_YAW_LPF_HZ`. `MPU_MOUNT_Y_FORWARD` chọn hướng lắp chip.
- Không có la bàn, nên `yawHeading` là tích phân gyro. Madgwick không học được bias trục z từ trọng lực. Khi DISARMED và đứng yên (cả ba trục quay chậm hơn `YAW_DRIFT_STILL_DPS`, accel tin cậy), firmware lấy trung bình tốc độ quay yaw còn dư trong cửa sổ `YAW_DRIFT_TAU_S`. Từ lúc ARM, nó trừ giá trị này khỏi gyro z, nên `yaw_bù = yaw − drift × thời gian`. Firmware chỉ bù khi đã đứng yên ít nhất `YAW_DRIFT_MIN_S`, và kẹp bù trong `YAW_DRIFT_MAX_DPS`. Dòng `[YAW] Bu troi ...` in giá trị dùng lúc ARM. Các log ngày 2026-11-29 đo được độ trôi từ 0 đến -0,08 °/s tùy lần khởi động, nên firmware đo lại mỗi lần thay vì dùng hằng số.

## 4. Điều khiển tư thế

Pitch và roll là vòng cascade:

1. Setpoint góc qua bộ lọc `SETPOINT_LPF_HZ`, rồi qua deadband mềm `ANGLE_DEADBAND`.
2. `sqrt_controller` đổi sai số góc thành rate mong muốn với `PITCH_ANGLE_KP` / `ROLL_ANGLE_KP`. Gia tốc góc bị giới hạn bởi `ANGLE_ACCEL_MAX`, rate bị kẹp ở `MAX_RATE`.
3. Rate PID lấy D trên giá trị đo, D qua lọc `DTERM_LPF_HZ`. Khâu I dừng khi PID tự bão hòa hoặc mixer báo đã cắt trục đó ở tick trước. Khâu I cũng giảm khi rate mong muốn lớn (`ITERM_RELAX_DEG`).

Yaw giữ hướng bằng `YAW_ANGLE_KP` rồi chạy rate PID `YAW_RATE_*`.

Giới hạn I của rate PID (`RATE_I_LIMIT_PR`) tính bằng deg·s và nhân với `*_RATE_KI`,
nên phần I của pitch/roll chỉ đóng góp tối đa vài µs. Phần mô-men tĩnh do lệch
trọng tâm được bù riêng bằng `CG_PITCH_COMP_US_AT_HOVER`.

## 5. Mixer và ESC

- Mixer X theo bảng trong README. Thứ tự ưu tiên là pitch/roll trước, sau đó yaw với sàn thẩm quyền `YAW_HEADROOM_PCT`, sau cùng là ga chung. Khi một motor chạm biên, ga chung bị dịch để giữ tư thế, và cờ bão hòa được báo cho các PID.
- Dải motor khi bay là `MOTOR_MIN_US` đến `HOVER_THROTTLE + throttleBand`. Dải `throttleBand` tính theo `THROTTLE_BAND_PCT` và bị kẹp trong `THROTTLE_BAND_MIN`, `THROTTLE_BAND_MAX`.
- Angle boost (`ANGLE_BOOST_ON`) chia ga cho cos nghiêng, kẹp bởi `ANGLE_BOOST_COS_MIN`.
- Bù trọng tâm: `CG_PITCH_COMP_US_AT_HOVER` và `CG_ROLL_COMP_US_AT_HOVER` bằng 0 ở `MOTOR_MIN_US` và tăng tuyến tính tới giá trị đặt khi ga đạt hover. Giá trị âm giảm M1/M2 và tăng M3/M4, tức đẩy thêm phía sau, dùng cho pin lệch về sau. Tổng bù bị kẹp bởi `CG_COMP_MAX_US`. Angle trim (`PITCH_TRIM_DEG`, `ROLL_TRIM_DEG`) giữ bằng 0.
- Có ba mixer cho các pha cất cánh. Trước khi rời đất, `motorMixGroundLimited` không cho motor nào vượt ga chung + `TAKEOFF_GROUND_MOTOR_DELTA_US` và không dùng angle boost. Sau khi rời đất, output chuyển dần từ mixer mặt đất sang mixer thường trong `TAKEOFF_ATTITUDE_TRANSFER_S`. Từ đó trở đi dùng mixer thường.
- Touchdown latch: từ lúc commit chạm đất, mỗi motor chỉ được giảm.
- `escWriteAll()` là nơi duy nhất ghi xung ESC. Hàm gọi `ledc_set_duty()` rồi bật hai bit `duty_start` và `low_speed_update` của kênh LEDC, nên duty mới có hiệu lực ở đầu chu kỳ PWM kế tiếp. Đây là phần ghi thanh ghi của `ledc_update_duty()`, bỏ spinlock vì chỉ `loop()` gọi hàm này. LEDC của ESP32-S3 tối đa 14 bit, nên `ESC_PWM_BITS` là 14 thay cho 16 của bản classic. `static_assert` chặn `ESC_PWM_BITS` vượt giới hạn của chip và chặn `ESC_PWM_HZ` cao tới mức chu kỳ PWM ngắn hơn `ESC_MAX_US` cộng 500 us. Firmware không tuyến tính hóa lực đẩy. Hằng THRUST_EXPO cũ đã bỏ ở `0xA41F1206` vì luôn bằng 0.

## 6. Ước lượng độ cao

### MTF01P range

- Parser Micolink chỉ nhận tin nhắn 0x51 dài 20 byte có checksum đúng và timestamp cảm biến tăng dần. Khi MTF khởi động lại, timestamp lùi hơn 5 s và parser nhận đó là dòng thời gian mới.
- Một mẫu range chỉ được nhận nếu: status 0x01, strength ít nhất 10, khoảng cách từ 30 đến 12000 mm.
- Bước nhảy lớn bị loại cho tới khi lặp lại 3 mẫu liên tiếp.
- Range được nhân với cos nghiêng, qua median 5 mẫu rồi EMA `RANGE_FILTER_TAU_S`.
- Vận tốc đứng lấy từ hồi quy tuyến tính trên `RANGE_VELOCITY_SAMPLES` mẫu, rồi qua EMA `RANGE_VELOCITY_TAU_S`.
- Nếu UART không có byte nào trong `MTF_UART_RECOVERY_MS`, task mở lại UART1.

### BMP388

Từ `0xA41F1206`, firmware dùng driver thanh ghi riêng thay cho thư viện Adafruit
BMP3XX, giống cách `AP_Baro_BMP388` của ArduPilot làm:

- Lúc khởi động: kiểm tra chip ID (0x50 là BMP388, 0x60 là BMP390), soft reset,
  đọc 21 byte hệ số hiệu chuẩn, đặt áp suất x8, nhiệt độ x1, IIR hệ số 7, ODR
  50 Hz, rồi bật chế độ NORMAL. Firmware đọc lại thanh ghi lỗi và thanh ghi chế độ nguồn. Nếu
  cảm biến báo lỗi cấu hình, BMP bị coi là không có và pre-arm từ chối ARM.
- Thời gian một lần đo là 18,9 ms, nhỏ hơn chu kỳ 20 ms của ODR 50 Hz.
- Khi chạy: mỗi `BMP_POLL_MS`, `altitudeTask` lấy mutex AUX (chờ tối đa
  `AUX_MUTEX_WAIT_MS`) và đọc một lượt 7 byte từ STATUS tới DATA. Chỉ khi cờ
  `drdy_press` bật thì mẫu mới được nhận. Cờ này tự xóa khi đọc dữ liệu.
- Công thức bù nhiệt và áp suất là bản số thực của Bosch, tính bằng `double`.
  Phần đọc hệ số và công thức đã được so với `bmp3.c` của Bosch trên 200 000 bộ
  số ngẫu nhiên và cho kết quả trùng khớp.

Thư viện cũ chạy chế độ FORCED. Mỗi lần đọc, nó ghi lại toàn bộ cấu hình (khoảng
8 giao dịch I2C), có thể chờ bận 5 ms, và trả về kết quả của lần đo trước. Log
2026-11-29 cho thấy thời gian đọc lớn nhất bão hòa ở 65 535 us.

Áp suất được đổi sang độ cao so với áp suất P0 lấy lúc calibration, lọc IIR,
và vận tốc lấy từ lịch sử 12 mẫu. Nếu một lần đọc lỗi hoặc ra số ngoài khoảng
hợp lý, mẫu đó bị bỏ và bộ đếm lỗi tăng.

### Calibration độ cao

Từ giây 1 đến giây 4 sau khi task chạy, drone phải đứng yên. Task cần ít nhất 100
mẫu range có độ lệch chuẩn không quá 3 cm và 50 mẫu BMP. Khi đủ, task ghi:
range mặt đất (mốc 0), P0, bias và nhiễu flow từng trục. Nếu không đủ, task
calibration lại.

### Hợp nhất

| Nguồn (`altitudeSource`) | Khi nào | Đo lường dùng |
|---|---|---|
| `FUSED` | MTF và BMP cùng fresh và lệch không quá `BARO_INNOVATION_GATE_M` | Pha trộn theo `FUSION_BARO_HEIGHT_WEIGHT`, `FUSION_BARO_VEL_WEIGHT` |
| `MTF` | Chỉ MTF fresh, hoặc BMP lệch quá cổng | Range |
| `BARO` | Chỉ BMP fresh | BMP đã căn offset |
| `COAST` | Cả hai mất, mẫu cuối chưa cũ hơn `ALT_COAST_MS` | Ngoại suy theo Vz, Vz tắt dần |
| `NONE` | Còn lại | Không có độ cao |

Offset của BMP được căn theo MTF một lần, sau đó chỉ học chậm theo
`BARO_ALIGN_TAU_S`. Bộ quan sát dự báo bằng Vz, rồi sửa về giá trị đo với hằng
số `FUSION_HEIGHT_TAU_MTF_S` hoặc `FUSION_HEIGHT_TAU_BARO_S`. Nhờ vậy, đổi nguồn
không tạo bước nhảy độ cao.

## 7. Điều khiển độ cao

Setpoint độ cao theo mode:

- Khi cất cánh, setpoint tăng với tốc độ `ALT_SETPOINT_SLEW_MPS` tới `ALT_TARGET_M`.
- Khi đang ALT_HOLD, setpoint bằng `ALT_TARGET_M`.
- Khi hạ cánh, setpoint giảm với tốc độ `ALT_LAND_SLEW_MPS`. Dưới `LAND_NEAR_GROUND_M`, tốc độ giảm còn `ALT_LAND_NEAR_SLEW_MPS`.

Chuỗi điều khiển:

1. Sai số độ cao qua deadband `ALT_POS_DEADBAND_M`, nhân `ALT_POS_KP` ra Vz mong muốn. Vz bị kẹp trong `ALT_VEL_MAX_UP_MPS` / `ALT_VEL_MAX_DOWN_MPS` và đổi tốc độ không quá `ALT_VEL_ACCEL_UP_MPS2` / `ALT_VEL_ACCEL_DOWN_MPS2`.
   - Khi cất cánh và còn thấp hơn mục tiêu, Vz mong muốn không âm.
   - Khi hạ gần đất, Vz mong muốn không thấp hơn `-ALT_LAND_NEAR_MAX_DOWN_MPS`.
2. Vòng PI vận tốc dùng `ALT_VEL_KP_US_PER_MPS` và `ALT_VEL_KI_US_PER_M`, khâu I kẹp trong `ALT_I_LIMIT_US`. Khâu I dừng trong ba trường hợp: mixer bão hòa ga, slew ga đang giới hạn, hoặc nguồn độ cao là `COAST`. Ngoại lệ là khi tích phân giúp thoát bão hòa. Trong TAKEOFF, khâu I không tích khi sai số vận tốc từ −`TAKEOFF_I_MAX_VERR_MPS` trở xuống, tức drone lên nhanh hơn lệnh do đà rời đất. Chiều dương vẫn tích, để drone thấp hơn đích và lên chậm hơn lệnh tự tăng ga.
3. Ga = `HOVER_THROTTLE` + hiệu chỉnh. Hiệu chỉnh bị kẹp trong `ALT_CORRECTION_UP_US` / `ALT_CORRECTION_DOWN_US`.
   - Ngay sau khi rời đất, dưới `TAKEOFF_SUPPORT_ALT_M` và trong `TAKEOFF_SUPPORT_TIME_S`, ga không được thấp hơn hover − `TAKEOFF_SUPPORT_MARGIN_US`.
   - Khi hạ cánh, ga không vượt hover + `LAND_THROTTLE_HEADROOM_US` (gần đất là `LAND_NEAR_THROTTLE_HEADROOM_US`), và không vượt `LAND_THROTTLE_MAX_US`.
4. Ga qua slew hai chiều. Khi bay thường dùng `ALT_THROTTLE_UP/DOWN_US_PER_S`, khi hạ cánh dùng `LAND_*_US_PER_S`. Nếu đang rơi nhanh hơn `LAND_FALL_ARREST_VZ_MPS`, slew lên dùng `LAND_FALL_ARREST_UP_US_PER_S`.

`HOVER_THROTTLE` bắt đầu từ `HOVER_DEFAULT`. Lệnh `HOVER n` chỉ đổi được khi
DISARMED, và giá trị thay đổi dần với tốc độ `HOVER_SLEW_US_PER_S`.

Nếu nguồn độ cao là `NONE` khi đang hạ, ga giảm hở vòng với tốc độ
`BLIND_THROTTLE_DOWN_US_PER_S`. Quá `BLIND_LAND_MS`, drone chuyển sang TRIPPED.
Nếu nguồn là `NONE` mà chưa vào hạ cánh, ga được giữ nguyên. Khi MTF mất quá
`RANGE_FAILSAFE_MS`, failsafe chuyển sang hạ cánh.

## 8. Optical flow và giữ vị trí

### Xử lý flow (core 0)

1. Mẫu flow chỉ được dùng khi: calibration xong, range của cùng frame được nhận, flow status bằng `FLOW_GOOD_STATUS`, và khoảng cách từ `FLOW_MIN_HEIGHT_MM` trở lên.
2. Quality dùng ngưỡng trễ: khóa khi quality đạt `FLOW_MIN_QUALITY`, nhả khi quality xuống dưới `FLOW_KEEP_QUALITY`.
3. Giá trị raw trừ bias đo lúc calibration, rồi nhân `h / FLOW_REFERENCE_HEIGHT_M` để đổi từ cm/s ở 1 m sang m/s ở độ cao thực. `h` là range của chính frame đó.
4. Đổi trục bằng `FLOW_SWAP_XY`, `FLOW_X_SIGN`, `FLOW_Y_SIGN`. Sau bước này, +forward là về phía mũi drone và +right là sang phải.
5. Bù quay theo hình học. Camera nhìn xuống ở độ cao `h`, nghiêng góc θ, thì điểm nó nhìn thấy lệch ngang `s = h·tan θ`. Khi drone chỉ xoay với tốc độ ω, điểm đó chạy với tốc độ `ds/dt = h·ω / cos²θ`, và flow báo đó là vận tốc. Firmware tính vận tốc thật theo từng trục:

   ```text
   v_forward = (flow_forward − FLOW_GYRO_GAIN_FWD   × rate_pitch × h) / cos²(pitch)
   v_right   = (flow_right   − FLOW_GYRO_GAIN_RIGHT × rate_roll  × h) / cos²(roll)
   ```

   Rate tính bằng rad/s, lấy tại thời điểm cũ hơn `FLOW_GYRO_DELAY_MS`, từ bộ đệm lịch sử 160 ms. cos bị kẹp dưới tại `FLOW_TILT_COS_MIN`. Gain lý thuyết suy từ quy ước dấu: pitch dương là ngóc mũi, camera quét về trước, giống bay tới, nên gain forward là +1. Roll dương là nghiêng phải, camera quét sang trái, giống bay sang trái, nên gain right là -1. Bài FLOWCAL trong TEST_PLAN kiểm tra dấu và độ lớn này.
6. Lọc median 5 mẫu, EMA `FLOW_FILTER_TAU_S`, rồi deadband tự thích nghi. Deadband bằng `FLOW_ZERO_SIGMA_MULTIPLIER` lần nhiễu đo lúc calibration, kẹp trong khoảng `FLOW_DEADBAND_MPS` đến `FLOW_MAX_DEADBAND_MPS`.
7. Mẫu nhanh hơn `FLOW_MAX_SPEED_MPS` bị loại.

Zero flow (bias) được lấy lần đầu trong cửa sổ calibration lúc boot. Nếu
`FLOW_BIAS_TRACK_ENABLE` bật, zero flow tiếp tục được học chậm với hằng số thời
gian `FLOW_BIAS_TRACK_TAU_S` khi đủ bốn điều kiện: DISARMED, IMU đứng yên (cùng
ngưỡng `YAW_DRIFT_STILL_DPS` với bù trôi yaw), quality đã khóa, và range lệch
khỏi mặt đất calibration không quá `FLOW_BIAS_TRACK_MAX_ALT_M`. Trên mặt đất,
drone không thể tịnh tiến, nên flow đo được lúc đó chính là zero của cảm biến.
Từ lúc ARM, zero flow đóng băng. Dòng `[FLOW] Zero luc ARM` in giá trị đang
dùng. Đây là sửa cho A11: log thử tay ngày 2026-11-29 cho thấy trôi giả 0,19 m/s
khi drone nằm yên.

Khi DISARMED, task chạy thêm FLOWCAL. Nó hồi quy flow chưa bù theo `rate × h` với
sáu độ trễ khác nhau. Cứ mỗi `FLOW_CAL_REPORT_MS`, Serial in gain và độ trễ phù
hợp nhất.

### Odometry và mốc vị trí

Vận tốc flow được xoay theo độ lệch yaw so với hướng tham chiếu, rồi tích phân
mỗi tick điều khiển. Bán kính bị kẹp ở `POS_HOLD_ESTIMATE_LIMIT_M`.

Yaw dương là quay ngược kim đồng hồ nhìn từ trên. Chip MPU nằm Z hướng lên, nên
`yawRate` lấy thẳng từ gyro Z. Drone quay trái góc ψ so với hướng tham chiếu thì:

```text
F_moc =  cos ψ · F_than + sin ψ · R_than
R_moc = −sin ψ · F_than + cos ψ · R_than
```

Vòng giữ vị trí dùng phép xoay ngược lại để đổi vận tốc mong muốn từ trục mốc về
trục thân. Trước `0xA41F1219`, dấu sin bị ngược ở cả hai chỗ. Khi đó sai số xoay
bằng 2ψ, và mô phỏng cho thấy với ψ từ 20° trở lên drone không về được mốc.

MTF01P nằm ở đầu drone, trước tâm bốn motor một đoạn `FLOW_SENSOR_FORWARD_M`. Khi
drone quay yaw với tốc độ ω, mắt flow trượt ngang ω·d dù tâm drone đứng yên. Xử
lý flow cộng lại ω·d vào trục right, với ω lấy từ cùng bộ đệm rate trễ
`FLOW_GYRO_DELAY_MS`.

Mốc (0,0) được đặt ở ba thời điểm:

1. Khi calibration độ cao xong. Pre-arm cần mốc này.
2. Khi xác nhận rời đất. Mốc và hướng yaw tham chiếu được lấy lại tại điểm cất cánh.
3. Khi position hold khóa lần đầu sau khi rời đất. Odometry tích lũy trong lúc leo bị xóa. Các lần khóa lại sau khi mất flow giữ nguyên odometry.

Vì vậy, vị trí drone giữ là vị trí ngang lúc hold khóa lần đầu, khi drone đã cao
hơn `POS_HOLD_MIN_ALT_M`.

### Thử motor bằng tay

Khi DISARMED, drone được cầm cao hơn `FLOW_TEST_LIFT_ALT_M` và đứng yên
`MOTOR_PREVIEW_LOCK_S` (vận tốc dưới `MOTOR_PREVIEW_STILL_MPS`, rate dưới
`MOTOR_PREVIEW_STILL_DPS`), `updateMotorPreview` chốt mốc vị trí, độ cao và yaw.
Sau đó mỗi tick nó tính:

1. Lệnh nghiêng giữ vị trí bằng cùng hàm `positionVelocityError` và
   `positionFlowConfidence` với vòng bay, không có khâu I và slew.
2. PID góc và yaw trên bản sao của `pitchAxis`, `rollAxis`, `yawRatePid`, khâu I
   khóa. Trạng thái PID của vòng bay không đổi.
3. Ga giữ cao bằng luật P của `altitudeThrottle` quanh độ cao mốc.
4. Bốn motor qua `motor_mix`, `mixLimit` của vòng bay được trả lại sau đó.

Kết quả chỉ đi ra OLED và telemetry. ESC vẫn nhận `IDLE_THROTTLE` trong nhánh
DISARMED.

### Vòng giữ vị trí

- Hold được phép chạy khi đã xác nhận rời đất, không ở pha mặt đất hay touchdown, mốc vị trí đã có, và độ cao từ `POS_HOLD_MIN_ALT_M` trở lên. Ngoài ra, flow và range phải fresh liên tục `POS_HOLD_FLOW_CONFIRM_S`.
- Sai số vị trí nhân `POS_HOLD_KP_PER_S` ra vận tốc mong muốn. Độ lớn vector vận tốc bị kẹp ở `POS_HOLD_MAX_VEL_MPS`. Vòng PI vận tốc (`POS_HOLD_VEL_KP_DEG_PER_MPS`, `POS_HOLD_VEL_KI_DEG_PER_M`, giới hạn I `POS_HOLD_I_LIMIT_DEG`) ra góc nghiêng.
- Góc bị nhân với độ tin cậy theo quality. Ở `FLOW_MIN_QUALITY` độ tin cậy là 40%, và đạt 100% khi quality cao hơn ngưỡng đó 30 đơn vị.
- Góc nghiêng cuối bị kẹp ở `POS_HOLD_MAX_TILT_DEG` và đổi không nhanh hơn `POS_HOLD_TILT_SLEW_DEG_PER_S`. Dấu dùng `POS_HOLD_PITCH_SIGN`, `POS_HOLD_ROLL_SIGN`.
- Trong lúc chuyển giao sau khi rời đất, hiệu chỉnh vị trí được cộng thêm vào profile tư thế cất cánh. Thẩm quyền của nó tăng theo cùng hệ số chuyển mixer.
- Sức khỏe dữ liệu tách riêng khỏi quyền điều khiển. Bộ đếm mất flow chỉ tăng khi hold được phép chạy mà flow hoặc range không fresh. Hold giữ nguyên góc phanh 0,35 s, sau đó xóa khâu I và đưa góc dần về trim. Khi flow tốt lại, hold khóa lại về mốc cũ.

## 9. State machine

```text
DISARMED ──ARM + pre-arm ARM_CONFIRM_S──> ARMED_IDLE ──TAKEOFF──> TAKEOFF
TAKEOFF:  SPOOL_UP → GROUND_TRANSITION → (rời đất) CONTROLLED_ASCENT → ALTITUDE_CAPTURE
          ──gần mục tiêu, Vz nhỏ 0,6 s──> ALT_HOLD
LAND / FAILSAFE:  CONTROLLED_DESCENT → GROUND_APPROACH → TOUCHDOWN_DETECTION
          → MOTOR_RAMP_DOWN → DISARMED
Hủy trước khi rời đất ────────────────────> MOTOR_RAMP_DOWN → DISARMED
Bất kỳ mode nào ──KILL / lỗi tư thế / mất MPU / quá hạn hạ cánh──> TRIPPED (chỉ reset mở khóa)
```

### ARM

Firmware không tự ARM. Lệnh ARM hết hạn sau 10 s. Mọi điều kiện sau phải đúng
liên tục `ARM_CONFIRM_S`:

- Có link sender. Watchdog vòng điều khiển đã tạo được.
- IMU và độ cao đã calibration.
- MTF range, BMP và flow cùng fresh.
- Mốc vị trí đã có.
- Độ cao gần 0.
- Offset nằm ngang không quá `LEVEL_OFFSET_MAX`.
- Góc không quá `ARM_MAX_ANGLE`, rate không quá `ARM_MAX_RATE`.
- Rung không quá `ARM_VIB_MAX`, số mẫu accel bão hòa không quá `ARM_CLIP_MAX`.

ARMED_IDLE quay motor lên `MOTOR_MIN_US` trong `SPOOL_UP_S`. Sau
`ARMED_IDLE_TIMEOUT_MS` không có TAKEOFF, drone tự DISARM.

### Cất cánh

- TAKEOFF bị từ chối nếu `HOVER_THROTTLE` không lớn hơn `TAKEOFF_GROUND_TRANSITION_US`, hoặc mặt đất nghiêng quá `TAKEOFF_GROUND_MAX_TILT_DEG`.
- Khi nhận TAKEOFF, tư thế hiện tại được chụp làm setpoint. Ga bắt đầu từ output của ARMED_IDLE.
  - Trong SPOOL_UP, ga tăng với tốc độ `TAKEOFF_SPOOL_RAMP_US_PER_S` và setpoint tư thế giữ nguyên giá trị đã chụp.
  - Từ `TAKEOFF_GROUND_TRANSITION_US` (pha GROUND_TRANSITION), ga tăng chậm hơn với `TAKEOFF_RAMP_US_PER_S` và không vượt hover. Setpoint tư thế trượt về trim với tốc độ `TAKEOFF_LEVEL_SLEW_DEG_PER_S`.
- Xác nhận rời đất cần ga đã qua mốc ground transition và range fresh. Độ cao phải tăng `TAKEOFF_LIFTOFF_M` so với lúc bắt đầu, hoặc tăng ít nhất 2,5 cm với Vz từ `TAKEOFF_LIFTOFF_VZ_MPS` trở lên. Điều kiện này phải đúng liên tục `TAKEOFF_LIFTOFF_CONFIRM_S`. Trước đó setpoint độ cao và mọi khâu I không tích lũy.
- Có bốn điều kiện hủy cất cánh:
  - Nghiêng quá `TAKEOFF_GROUND_ABORT_ANGLE_DEG` hoặc rate quá `TAKEOFF_GROUND_ABORT_RATE_DPS` liên tục `TAKEOFF_GROUND_ABORT_CONFIRM_S` khi còn trên đất.
  - Không rời đất sau `TAKEOFF_NO_RISE_S`.
  - Rơi về dưới `TAKEOFF_FALL_ALT_M` sau khi đã qua `TAKEOFF_CLEARANCE_ARM_M`.
  - Quá `TAKEOFF_TIMEOUT_S`.
- Drone vào ALT_HOLD khi cách mục tiêu dưới `ALT_HOLD_TOLERANCE_M` với Vz nhỏ, liên tục 0,6 s.

### Hạ cánh

- LAND có thể gọi lặp lại mà không reset pha hay đồng hồ hạ cánh. FAILSAFE không bị hạ cấp thành LANDING. Ngược lại, LANDING có thể được nâng thành FAILSAFE và vẫn giữ tiến trình hiện tại.
- Position hold vẫn chạy khi hạ có điều khiển nếu flow tốt. Nó tắt từ TOUCHDOWN_DETECTION.
- TOUCHDOWN_DETECTION bắt đầu khi range fresh báo dưới `ALT_LANDED_M` và drone không đi lên. Ga chung giảm với tốc độ `LAND_TOUCHDOWN_DOWN_US_PER_S`, và mỗi motor chỉ được giảm. Khi đứng yên đủ `ALT_LANDED_CONFIRM_S`, hoặc sau `LAND_TOUCHDOWN_TIMEOUT_S`, drone sang MOTOR_RAMP_DOWN.
- MOTOR_RAMP_DOWN nội suy bốn motor về 1000 us trong `LAND_MOTOR_RAMP_S`, rồi DISARM.

## 10. Failsafe

| Sự kiện | Điều kiện | Hành động |
|---|---|---|
| Mất link | Không có gói hợp lệ trong `LINK_TIMEOUT_MS` | ARMED_IDLE thì DISARM. TAKEOFF/ALT_HOLD thì FAILSAFE hạ cánh |
| Mất MTF range | Tuổi mẫu quá `RANGE_FAILSAFE_MS` khi TAKEOFF/ALT_HOLD | FAILSAFE hạ cánh bằng BMP nếu còn |
| Mất cả hai nguồn độ cao | Nguồn `NONE` khi đang hạ | Giảm ga hở vòng, TRIPPED sau `BLIND_LAND_MS` |
| Quá cao | Độ cao trên `ALT_MAX_M` | FAILSAFE hạ cánh |
| Bay quá lâu | Quá `MAX_FLIGHT_S` từ lúc TAKEOFF | FAILSAFE hạ cánh |
| Vị trí không an toàn | Hold đang chạy và trôi quá `POS_HOLD_ABORT_RADIUS_M` hoặc nhanh quá `POS_HOLD_ABORT_SPEED_MPS`, liên tục `POS_HOLD_ABORT_CONFIRM_S` | FAILSAFE hạ cánh |
| Mất flow | Hold được phép chạy mà flow không fresh quá 1,5 s | FAILSAFE hạ cánh |
| Hạ cánh quá lâu | Quá `LAND_TIMEOUT_S` | TRIPPED |
| Sai số tư thế | Sai số pitch/roll quá `SAFE_ANGLE_ERR` liên tục `SAFE_ANGLE_HOLD_S` | TRIPPED |
| Tư thế không hữu hạn | NaN/Inf trong góc hoặc rate | TRIPPED |
| Mất MPU6050 | `SENSOR_FAIL_LIMIT` lần đọc lỗi liên tiếp | TRIPPED |
| KILL | Lệnh `KILL YES` | TRIPPED, motor về idle ngay |
| Vòng điều khiển treo | Khác DISARMED và `controlTick()` không xong trong `CONTROL_WDT_TIMEOUT_MS` | `esp_timer` dừng xung bốn ESC (chân về mức thấp) rồi khởi động lại board. Lần khởi động sau in `[WDT] Lan chay truoc bi reset ...` |

TRIPPED đưa motor từ giá trị hiện tại về 1000 us trong `TRIP_RAMP_S`. Riêng KILL
về 1000 us ngay. Chỉ reset board mới mở khóa TRIPPED.

Lưu ý về thời gian hạ cánh, tính theo tốc độ setpoint mặc định:

- Từ 0,50 m, setpoint xuống tới `ALT_LANDED_M` sau khoảng 9 s, vì dưới `LAND_NEAR_GROUND_M` setpoint chỉ giảm theo `ALT_LAND_NEAR_SLEW_MPS`.
- Từ trần `ALT_MAX_M`, setpoint cần khoảng 22,5 s. Cộng thêm thời gian touchdown, tổng thời gian sát `LAND_TIMEOUT_S`.

## 11. Telemetry và log

Telemetry v7 (`TelemPacket`, 249 byte) gửi về sender với tần số `TELEM_HZ`. Gói
chứa:

- Tư thế, rate, output và khâu I của PID, bias, rung, clip.
- Bốn motor, ga, hover.
- Độ cao hợp nhất, độ cao range, độ cao baro, setpoint, Vz, nguồn, strength.
- Flow, vị trí, góc hiệu chỉnh vị trí, quality.
- Từ v7: sai lệch giữa góc đo bằng accel trừ gia tốc ngang từ flow và góc ước lượng (`aidPR`, đơn vị 0,1°), và phần trăm chu kỳ có flow hỗ trợ góc trong cửa sổ (`aid`). Giá trị 255 (sender in `LOI`) nghĩa là hỗ trợ đã tắt vì flow và IMU mâu thuẫn.
- Chẩn đoán timing: chu kỳ điều khiển và số overrun, tần số MTF/BMP, các khe lớn nhất, backlog UART, lỗi CRC, lỗi đọc. Từ `0xA41F1206`, các giá trị lớn nhất (chu kỳ điều khiển, khe MTF, thời gian đọc BMP, thời gian chờ bus AUX, khe của `altitudeTask`, backlog UART) là max trong cửa sổ 1 s vừa xong. Các bộ đếm vẫn tăng dần từ lúc boot.
- `configSignature`.

Lệnh `STATUS` của sender chỉ in một phần các trường. Drone không lưu log. Mọi
bằng chứng thử nghiệm phải được ghi từ Serial của drone và sender.

Các dòng Serial quan trọng:

| Dòng | Ý nghĩa |
|---|---|
| `[BUILD] ... cfg=0x...` | Định danh firmware |
| `[CAL]`, `[ALT] CAL OK`, `[FLOW] zero` | Kết quả calibration |
| `[POS] Moc calib da khoa`, `[POS] First lock` | Mốc vị trí |
| `[PHASE] ...` | Đổi pha cất cánh hoặc hạ cánh |
| `[FAILSAFE] ...`, `[SAFETY] ...` | Lý do failsafe hoặc TRIPPED |
| `[FLOWCAL] ...` | Gain và độ trễ bù quay flow đề nghị |
| `[MTF01P] Khong co byte ...` | UART1 vừa được mở lại |
| `[BMP388] OK @0x.. chip=...` | BMP đã vào chế độ NORMAL 50 Hz |
| `[WDT] ...` | Trạng thái watchdog lúc boot, hoặc lần chạy trước bị watchdog reset |
| `[FLOW] Zero luc ARM ...` | Zero flow đã học khi DISARMED, đóng băng từ lúc này |
| `[OTA] ...` | Bật chế độ OTA, tiến trình nạp, lỗi nạp, hết `OTA_WINDOW_MS` |

Chế độ OTA: `CMD_OTA` chỉ được nhận khi DISARMED và không đang chờ pre-arm. `otaActive` chặn ARM từ lúc đó. `otaTask` chạy trên core 0 và bật WiFi AP trên `WIFI_CHANNEL`, nên ESP-NOW, telemetry và KILL vẫn hoạt động. Khi bắt đầu nhận firmware, `otaInProgress` làm `loop()` bỏ qua điều khiển và chỉ ghi 1000 us ra bốn ESC. Nạp xong, `ArduinoOTA` khởi động lại board. Nạp lỗi thì firmware cũ giữ nguyên và cửa sổ `OTA_WINDOW_MS` tính lại. Hết cửa sổ mà chưa nạp, drone khởi động lại với firmware hiện tại. Quy trình dùng nằm trong [UPLOAD_AND_LOG.md](UPLOAD_AND_LOG.md).
