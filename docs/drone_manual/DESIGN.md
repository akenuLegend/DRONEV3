# Thiết kế thống nhất — v1.0 (frozen)

Ngày2026-10-01. Chủ trì: technical_lead, gpt-6.1-sol/xhigh. Trạng thái: **frozen v1.0 — PASS design analysis sau review chéo xhigh**. R01–R07 được giải quyết; xem [DESIGN_REVIEW.md](working/DESIGN_REVIEW.md). Bản này cho phép bàn giao tác giả, không chứng minh firmware đã build, phần cứng đã đo hoặc drone đã bay. Firmware gốc chỉ đọc. Đọc cùng [AUDIT.md](AUDIT.md), [audit phần cứng](working/AUDIT_HARDWARE.md), [audit điều khiển](working/AUDIT_CONTROL.md).

Nhãn bằng chứng: **verified-code** = đã đối chiếu source/artifact, không chứng minh phần cứng; **proposed** = thiết kế mới; **needs measurement** = người dùng phải nhận dạng/đo trên đúng airframe. Trừ những dòng được ghi verified-code, kiến trúc trong tài liệu này là proposed. Không có kết quả bay hoặc bộ tuning đã xác nhận.

## 1. Nhiệm vụ, môi trường và tiêu chí

Giữ tư thế điều khiển roll/pitch/yaw; giữ độ cao điều khiển chuyển động đứng; giữ vị trí điều khiển x/y. Khung phẳng vẫn có thể trôi hoặc rơi. Main chỉ có feedback tư thế và collective hở vòng theo code, không phải hệ giữ cao.

Chọn setpoint cố định trước ARM trong **0.80–1.00 m**, bài tích hợp dùng **0.90 m**. Khoảng này là miền setpoint, không phải dung sai. Mốc cao là khoảng hở đứng từ **điểm chuẩn đáy dưới tâm khung** tới sàn ngang. Đánh dấu điểm chuẩn trên hình lắp; không tùy lúc gọi sensor/CG/đầu cánh là đáy.

Baseline: sàn phẳng ngang có vân tương phản cố định, đủ sáng, ít gió, không phản quang hoặc vật khác đi qua vùng nhìn. Cất cánh từ mặt phẳng; v1.0 không triển khai tilted takeoff. XY tilt ban đầu giới hạn tổng góc 5° (proposed thử tuần tự), thời lượng bài hold đầu 30 s. Giới hạn này không thay thế kết quả kiểm tra drift/timing.

### 1.1 Hai cấp giữ ngang

| Cấp | Quan sát | Khả năng và giới hạn |
|---|---|---|
| LOCAL_HOLD | Gyro/attitude + MTF range/flow | Velocity và odometry tương đối; giữ cục bộ trong phép thử hữu hạn. Bias, scale, yaw drift và outage làm vị trí trôi |
| ANCHORED_HOLD | Cấp local + nguồn pose x/y/yaw có mốc phòng cố định | Sửa drift theo nguồn ngoài đã calibration; phần bổ sung có giao diện ở §5.4, chưa có hardware thật |

Thiết kế triển khai cấp local trước với thiết bị hiện có; không cam kết giữ đúng điểm vô hạn bằng flow tích phân. Tăng PID hay tích phân accel không tạo khả năng quan sát vị trí tuyệt đối. Magnetometer có thể giúp heading nếu lắp đúng nhưng không đo x/y; GPS chỉ có trong tài liệu/sơ đồ, chưa có driver trong main/hold, không dùng cho baseline trong nhà.

**Origin XY:** capture một lần tại ARM; frame W cùng heading tại ARM, p=(0,0). Khi còn tiếp xúc sàn, không tích phân nhiễu flow; bắt đầu odometry lúc liftoff xác nhận với cùng origin. Đây là điểm cất cánh theo **giả định không trượt trước liftoff**; muốn biết trượt cần mốc ngoài. Không reset x/y ở first hold lock. Hãm vận tốc là bài riêng v_sp=0; khi bật position hold giữ p_sp=(0,0) và ramp quyền điều khiển. ARM phiên mới tạo origin mới, không giữ mốc sau nhấc bằng tay.

### 1.2 Nghiệm thu đề xuất do người dùng thực hiện

Dùng 30 s steady sau capture; thực hiện nhiều lượt với điều kiện pin/ánh sáng/sàn ghi rõ. Các con số dưới đây là **mục tiêu đề xuất**, không kết quả:

| Đại lượng | Tham chiếu độc lập | Mục tiêu đề xuất |
|---|---|---|
| Height | Video bên cạnh + thước cố định hoặc sensor độc lập đã kiểm chuẩn | RMS≤0.05 m, p95 absolute error≤0.10 m; báo overshoot riêng |
| XY | Camera trên cao + lưới/thước và marker trên drone | RMS radius≤0.10 m, p95≤0.20 m; không vượt khu thử đã đánh dấu |
| Drift | Đứng yên/đi rồi về mốc, so với camera | Báo cm/s hoặc m/phút; chọn thời lượng local từ drift budget |
| Timing | MCU timestamps + PWM logic analyzer | Không deadline miss; sample age/rate/runtime đáp ứng manifest |
| Fault/modes | Replay bench và thử từng lỗi có kiểm soát | Đúng state/WHY; không tự ARM; motor không tăng sau touchdown latch |

RMS=sqrt(mean(error²)); p95 là phân vị95% của độ lớn sai số. Ghi cửa sổ steady, số mẫu, sai số reference và cách đồng bộ thời gian. Dùng chính MTF/flow làm ground truth không nghiệm thu độ chính xác ngoài. Sách có biểu mẫu trống, không điền kết quả giả.

## 2. BOM, đấu nối và nguồn

### 2.1 Nhận dạng phần cứng trước khi chọn tham số

| Thiết bị | Evidence | Quyết định / việc cần xác nhận |
|---|---|---|
| ESP32 classic DevKit | GPIO/LEDC trong source, ảnh pinout/Fritzing | Giữ nếu board thật phù hợp nguồn/timing. Không áp pin map sang C3/S3 |
| MPU6050-like | Driver raw I2C; Fritzing moduleId MPU6050_GY521 | Đọc WHO_AM_I, nhãn module và dùng driver đúng chip; chấp nhận WHO khác không làm register6050 tương thích |
| BMP3xx | Code gọi BMP388, ảnh BMP388.png rõ nhãn BMP390 | Xác minh chipID0x50/0x60 và breakout voltage/regulator; gọi BMP3xx trước khi chốt model |
| MicoAir MTF family | Code gọi01P, ảnh MTF-01V1.1 | Nhận dạng01/01P, protocol/firmware, hướng lens, range/quality thực |
| 4 ESC/motor/cánh/khung | PWM và part Fritzing | Thiếu model/KV/cánh/cell/mass/arm/CG; ghi nhãn và đo, không suy rating thật từ part |
| Pin/PDB/buck/BEC | Sơ đồ nguồn cũ không hoàn chỉnh | Vẽ lại có điều kiện; xác minh VBAT/rail/current/ripple/USB backfeed |
| OLED SSD1306 | AUX I2C0x3C | Giữ hiển thị khi disarmed/idle, không truyền I2C lúc bay |
| Sender ESP-NOW | sender_1m.ino | Giữ transport, nâng session/command/log contract |
| Battery voltage monitor | Chưa có driver | Bổ sung ADC1 GPIO34 + divider đã tính/đo hoặc monitor phù hợp |
| External pose | Chưa có | Bổ sung khi cần absolute hold; không bịa pin connector/model |

Giữ sensor/MCU/motor khi vượt kiểm tra; thay khi nguồn/lắp/calibration/timing đã đúng mà vẫn không đạt envelope. Nếu drift vượt mục tiêu, thêm anchor; không coi thay toàn bộ firmware là mặc định.

### 2.2 Pin tín hiệu verified-code, motor physical needs measurement

Motor nhìn **từ trên xuống, nose ở đầu hình**.

| Tín hiệu | GPIO / bus | Connection |
|---|---|---|
| MPU SDA/SCL |32/33, Wire controller0,400kHz | Pull-up logic3V3; address theo AD0, code cũ0x68 |
| BMP SDA/SCL |21/22, TwoWire controller1 | Probe0x76/0x77 theo SDO; CSB chọn I2C |
| OLED SDA/SCL |21/22,0x3C | Chung AUX, một owner/mutex |
| MTF TX→ESP RX1 |19 |115200,8N1,Micolink |
| MTF RX←ESP TX1 |23 | Nối khi cần cấu hình, logic3V3 |
| M1 FL/CW |26,LEDC0 | Thrust +z body |
| M2 FR/CCW |13,LEDC1 | Thrust +z body |
| M3 BR/CW |14,LEDC2 | Thrust +z body |
| M4 BL/CCW |27,LEDC3 | Thrust +z body |
| USB UART0 |RX3/TX1 | Debug/nạp |
| Battery divider proposed |34 ADC1 | Input-only, ratio/max calibrated |
| GPS optional chưa có driver |RX16/TX17/PPS4 | Không dùng navigation baseline |
| Dự phòng |18,25 |25 có thể BMP INT sau triển khai |

Avoid strapping0/2/5/12/15 cho chức năng mới khi có lựa chọn;6–11 flash;34–39 input-only. ESP GPIO logic3V3 không chịu5V. Datasheet chip không xác nhận VIN của clone DevKit.

### 2.3 Nguồn: thay sơ đồ hướng dẫn, giữ artifact gốc

Fritzing netlist có IN+/IN− Mini360 nối đáng ngờ, MTF/BMP/ESC power incomplete; đây là lỗi artifact, **chưa chứng minh phần cứng đấu sai**. Không reuse nguyên hình để cấp điện.

```text
Pin đúng chemistry/cell/rating -> đầu ngắt -> PDB -> ESC1..4 VBAT/GND
Pin -> buck/BEC đã chọn/đo -> rail5V sạch
  -> VIN/5V ESP32 nếu đúng board cho phép
  -> MTF VCC nếu exact module yêu cầu5V
Rail3V3 phù hợp -> IMU/BMP/OLED theo breakout thật
GND logic/sensor/ESC signal chung, đường hồi dòng motor riêng có chủ ý
GPIO PWM -> ESC signal; signal GND -> ESC GND
```

Không nối VBAT vào3V3/sensor. Không song song nhiều dây +5V BEC trừ manual cho phép. Motor current không đi qua breadboard/DevKit/dây GND sensor. Xác minh USB cùng BEC không cấp ngược; dùng power mux/diode hoặc ngắt đúng đường theo board schematic. Chọn current margin/thermal/decoupling từ load-step/ripple đo, không điền tụ giả coi đã chữa nhiễu.

Divider: V_adc=V_bat·Rlow/(Rhigh+Rlow). Chọn theo điện áp **pin đầy thật** và dải ADC calibrated với margin; kiểm hai điểm bằng DMM, filter/range theo Espressif, log voltage sag dưới tải. Ngưỡng LAND theo chemistry/cell/load, chưa mặc định3S/4S.

### 2.4 Lắp cơ khí

Đo mass/arm/CG; dời pin để CG gần tâm thay vì angle trim che CG. Thrust/current headroom từ nhà sản xuất đúng cánh/điện áp hoặc thrust stand có bảo vệ, không giữ bằng tay. IMU gầnCG, mounting chắc với giảm rung phù hợp; quá mềm làm lag. MTF hướng xuống, gần trụcCG, không dây/chân đáp che field; BMP tránh propwash/nhiệt/ánh sáng bằng che thoáng áp. Đánh dấu axes/nose/motor/rotation và đo sensor-bottom/lever arm. Repo không có ảnh airframe hoàn thiện; hình layout mới phải ghi minh họa.

## 3. Trục, dấu và units — hợp đồng không được đổi ở chương

**Body B FLU thuận tay:** x trước,y trái,z lên. **W local:** x theo nose tạiARM,y trái tạiARM,z lên, cố định. R_WB chuyển body→world: v_W=R_WB v_B. Quaternion scalar-first q_WB cùng nghĩa; R=Rz(psi)Ry(theta)Rx(phi).

| Quantity | Dấu dương | Nội bộ |
|---|---|---|
| roll phi/body rate p | Cánh phải xuống |rad/rad/s |
| pitch theta/body rate q | **Mũi xuống** |rad/rad/s |
| yaw psi/body rate r | CCW nhìn trên, mũi sang trái |rad/rad/s |
| h/vz | Lên |m/m/s |
| x/y,vx/vy | W cố định |m/m/s |
| IMU specific force | Phẳng yên→(0,0,+g) |m/s² |
| c,r_u,p_u,y_u | Collective/moment command proxy |µs, không N/N·m |

Body p/q/r chỉ gần level mới bằng Euler derivatives. Yaw lấy từ quaternion để consistent kinematics; gyro6axis vẫn drift, zero yaw tại ARM không làm yaw tuyệt đối. Degrees ở UI/plot, đổi rad một lần tại boundary.

Nếu chip+Y forward,+X right,+Z up thật đúng:

```text
R_BS = [[0,1,0],[-1,0,0],[0,0,1]], det=+1
a_B = R_BS * calibrated_a_S
omega_B = R_BS * (gyro_S - bias_S)
p_B=gyroY_S; q_B=-gyroX_S; r_B=gyroZ_S
```

Đây là proper rotation cho raw accel **và** gyro. Scalar adapter legacy: roll_new=roll_old,pitch_new=−pitch_old,yaw_new=yaw_old; v_left_new=−v_right_old. Scalar sign conversion **không phải** raw rotation diag(1,−1,1). S_flow map riêng vì image movement thường ngược thân. Không đảo gyro để cứu mixer. Legacy deg gains phải đổi: Kp[µs/(rad/s)]=Kp[µs/(deg/s)]·180/pi. Không chép số PID cũ sang API SI.

Thrust +z_B; motor(x_i,y_i) tạo tau_x=y_iF_i,tau_y=−x_iF_i. Rotor CW nhìn trên có reaction yaw CCW trên khung. Ma trận motor §7 suy từ geometry này và cần fixture verify đúng rotor/thrust. Near-level accelerometer: a_x≈−g·theta, a_y≈+g·phi cho q_WB convention này; đó là **projection specific force tại đứng yên**, khác desired horizontal thrust acceleration a_forward≈+g·theta,a_left≈−g·phi. Không dùng gia tốc kế như accelerometer world horizontal tại trạng thái tĩnh.

## 4. Drivers, calibration, timestamps và flow

### 4.1 Sample contract

Mẫu immutable gồm seq, t_sample_us, t_receive_us, t_publish_us, valid, flags và raw. Clock MCU monotonic 64-bit là trục thời gian chính. Age=now−t_sample; tuổi bản công bố không phải tuổi mẫu. Seq/clock reset hoặc wrap phải có sự kiện rõ. Mẫu lặp không cập nhật filter/integration như mẫu mới. Queue có giới hạn và counters dropped/backlog. Một task sở hữu mỗi bus/parser và một task sở hữu state estimator. Control đọc snapshot nhất quán qua primitive đồng bộ đúng; volatile không làm struct nhiều trường trở thành atomic.

MTF sensor uptime32bitms unwrap→host clock map; dùng nhiều cặp sensor/receive để fit offset/drift, đo internal latency. Micolink rangeframe27byte ở1152008N1 chiếm≈2.34ms wire; chưa gồm internal delay/buffer. Nếu chưa đo time map, dùng receive−latency_estimate kèm uncertainty và hạn chế envelope; không gán backlog age0. Attitude/rates ring0.5s, nội suy tại sample effective time. Không có bracket/age vượt gate→reject thay vì bù bằng góc latest cho frame cũ.

Driver/realtime không dùng String, malloc hoặc Serial blocking. Callback mạng chỉ xử lý packet kích thước cố định theo hai đường ở §9.3; không làm công việc log dài. Không gọi 250 updates với cached sample rồi xem đó là 250 phép đo độc lập.

### 4.2 IMU và attitude filter

Xác minh chipID, chọn đúng driver và kiểm readback. MPU6050 ±500 deg/s, ±4 g là cấu hình code nhắm tới; không tự đúng cho chip khác. Đọc burst 14 byte với timeout, DRDY/FIFO nếu có, timestamp acquisition; log gap và duplicate thực. Target: IMU và quaternion update 1 kHz, rate controller 250 Hz.

Calibration theo thứ tự: warmup khi motor dừng; gyro stationary mean/std cả ba trục; accel sáu mặt tìm bias/scale; fixture phẳng chuẩn và quay ± để xác nhận R_BS; lưu model, temperature, config và calibration. Bias chỉ học chậm khi **DISARMED, motor dừng, stationary**; freeze airborne. Một omega_corrected dùng chung AHRS, rate PID và flow compensation. Không để AHRS có bias riêng còn feedback gyro chưa trừ.

Quaternion complementary filter proposed:

```text
g_pred_B = transpose(R_WB) * [0,0,1]
a_unit = a_B / norm(a_B)
epsilon = cross(a_unit, g_pred_B)
omega_fused = omega_corrected + k_att*w_acc*epsilon
q_next = normalize(q + 0.5*q tensor [0,omega_fused]*dt)
```

k_att có đơn vị 1/s, w_acc trong [0,1]. Norm/clip/vibration/maneuver gates giảm accel correction. Norm≈g không chứng minh không có gia tốc ngang; correction quá nhanh làm attitude đuổi theo thrust acceleration. Chọn cutoff từ noise/lag fixture, không chép β/ZETA cũ vào một thuật toán khác. q không finite hoặc normalization thất bại → IMU fault. Accel không quan sát yaw tuyệt đối; không học biasZ airborne từ gravity.

### 4.3 MTF parser/range/height

Micolink msg0x51, payload20 byte little-endian. Checksum **sum8 modulo256**, khác CRC16 ESP-NOW. Validate length/header/type/dev/sys/seq/time; có resync, partial timeout và counters. Status0x01 là gate trong source cũ; ý nghĩa đầy đủ status/precision còn phải xác minh manual/module vì hình official trả404. Checksum tốt không chứng minh range tốt.

Range gates gồm min/max của đúng variant, strength/status, tilt và innovation theo noise/dynamics đã đo. Threshold quality40/strength10 chưa được chứng nhận. Không nhận jump do tia gặp vật khác chỉ vì jump lặp ba frame. v1 dùng range đã gate, median3 tùy chọn cho spike với delay ghi rõ, rồi observer §5; không chồng nhiều EMA/derivative/fusion LPF khi chưa đo tổng lag.

Với sensor aligned downward, optical origin trên điểm chuẩn đáy theo bodyZ khoảng d_sb đã đo:

```text
ct = R_WB[2,2] = cos(phi)*cos(theta)
h_sensor = range_m*ct
h_bottom = (range_m - d_sb)*ct
```

Tổng quát: h_bottom=−range·e_z^T R_WB b_B−e_z^T R_WB r_SB_B. b_B là beam hướng xuống; r_SB_B=optical_origin−bottom_point. Sàn phải ngang, orientation và timestamp phải đúng. d_sb không mặc định0.12m. Thước tại nhiều height/góc xác nhận offset/scale. Zero từ groundRange chỉ bằng clearance khi grounded reference đã biết; calibration trên bệ không tự xác định geometry sensor–đáy.

### 4.4 Flow rotation/scale/lever arm

Luồng: frame valid → bias/axis optical rate → bù quay → scale bằng sensor-height cùng frame → lever arm → velocity SI → gate/filter → W. Không scale theo h_bottom, target hay rangeEma đã trễ nhiều lớp.

```text
u = S_flow*(raw_flow-raw_bias)*0.01/1.0m             [1/s]
u_trans = u - K_rot*omega_B                         [1/s]
v_sensor_B_xy = h_sensor_sample*u_trans              [m/s]
v_CG_B_xy = v_sensor_B_xy - (omega_B cross r_sensor_B)_xy
```

S_flow là signed map/scale fit riêng; K_rot là ma trận2×3 đo bằng fixture quay quanh optical origin, không tịnh tiến, rates/time đồng bộ. Nếu đã chứng minh module bù quay nội bộ, K_rot=0 để tránh bù lần hai. Official protocol đã đọc không cam kết điều đó. Trước rotation test, flow_rotation_verified=false và **chặn LOCAL_HOLD**. Không điền K giả từ signs cũ.

Đo translation trên ray/thước theo trước/trái/return ở nhiều heights để fit scale/sign; static bias không chữa scale/quay. Quay roll/pitch/yaw tại chỗ kiểm corrected velocity gần0, nâng/hạ thẳng kiểm vertical coupling. Không hard deadband trước odometry vì nó xóa chuyển động chậm thật. Dùng một LPF alpha=1−exp(−dt/tau_v) trên sample mới; tau_v cần đo.

Near level: v_W_xy=Rz(psi)·v_CG_B_xy. Sai số tilt×vz, perspective và yaw drift phải đo trong envelope; không claim model2D đúng ở góc lớn. Nếu vượt budget, cần projection model đúng camera/module hoặc anchor. Phần v_CG_B_xy dùng x/y tại CG; horizontal pose reference và lever arm phải cùng datum.

### 4.5 BMP3xx phụ trợ

Xác nhận chipID/rail/CSB/SDO và exact library. Đọc pressurePa/temp°C, warmup rồi lấy P0. Small-height model: h_baro=−R_air·T_K/g·ln(P/P0), với R_air≈287.05J/(kg·K), pressure cùng unit, T Kelvin. Local reference giúp ngắn hạn; barometer không tự đo khoảng cách tới sàn và có bias do propwash/nhiệt.

Rate25–50Hz là proposed theo readtime thực. Adafruit performReading có blocking; ODR khai báo không chứng minh cadence sample mới. Khi range tốt và stable, baro offset b+=α_align·(h_range−h_baro−b) **trên sample mới**; freeze khi disagreement/transient/range bad. Khi range mất, aligned baro với offset frozen giúp LAND tạm, không dùng scale flow bằng baro chưa có terrain model. Baro đã align không là ground truth độc lập của range. BMP bad không làm range good vô hiệu; prearm có height/fallback policy rõ thay một calibrated bool chung.

## 5. Estimator

### 5.1 Snapshot và lịch sự kiện

State gồm q_WB, omega_B, z_CG, vz_CG, h_bottom/vz_bottom derived theo §6.1, p_W_xy, v_W_xy, t_h, t_xy, t_predict, source, valid_flags, ages, innovations, alignment_offset, uncertainty và frame_id. Tách imu_ok, height_ok, flow_data_ok, xy_estimate_ok, xy_control_eligible và anchor_ok.

Estimator giữ thời gian riêng: t_h cho observer đứng, t_xy cho odometry ngang, t_imu cho attitude history; mỗi stream giữ sequence và timestamp đã tiêu thụ riêng. Control đọc prediction tới now mà không thay đổi state tại measurement. Adapter MTF tiêu thụ một frame range+flow thành một cặp cùng t_sample; kiểm geometry một lần rồi cập nhật range và flow độc lập. Việc range tiến t_h không làm flow cùng timestamp bị loại. Barometer chỉ alignment khi range primary, không tiến t_h bằng measurement thứ hai đã tương quan.

Queue reorder dùng watermark now−reorder_lag, khởi điểm proposed10ms, phải đo với latency/backlog thực. **Cửa sổ này chỉ áp dụng navigation events range/flow/BMP/anchor; không trì hoãn IMU.** Core1 tiêu thụ IMU theo acquisition timestamp và cập nhật q/rates/history ngay; nav nội suy history tại sample time. Xử lý nav tới watermark theo timestamp, age gate gồm delay do reorder. Mẫu nav tới trễ hơn cửa sổ nhưng timestamp vẫn mới hơn state liên quan và age hợp lệ có thể được nhận; mẫu cũ hơn/equal timestamp state đó bị loại và ghi late/duplicate. Late IMU không đảo ngược history; BMP cũ không khóa flow. Sensor reset invalidates riêng stream/time map, báo health mất dữ liệu. Queue overflow/drop tạo gap/uncertainty, không im lặng tiếp tục odometry. Baseline không full rewind; nếu out-of-order/latency measured vượt budget, cần delayed-state replay được kiểm riêng hoặc giảm bandwidth.

AHRS giữ q_EB liên tục trong frame E từ lúc boot. Tại ARM capture psi_arm; R_WB=Rz(−psi_arm)·R_EB, psi_W=wrap(psi_E−psi_arm), hoặc q_WB=q_z(−psi_arm) tensor q_EB. Attitude history áp cùng transform cố định của phiên. Không chỉ zero scalar yaw rồi để quaternion/vectors ở frame cũ. Bias và body gyro không đổi khi đổi world frame. Anchor cấp B phải map frame phòng về cùng W bằng extrinsics/session transform rõ.

### 5.2 Alpha-beta z/vz, range primary/baro fallback

Không tích phân accelZ hai lần. Observer lưu h=z_CG và vz=vz_CG; sample range được chuyển sang z_CG_measure ở §6.1 trước update. Trong công thức dưới h_measure nghĩa z_CG_measure, không clearance điểm đáy. Baro offset cũng align về cùng datum z_CG, có sửa height của điểm đặt BMP theo R/lever arm nếu sai số đó vượt budget. Sample mới có dt_m=t_sample−t_h>0:

```text
h_pred = h + vz*dt_m
vz_pred = vz
residual = h_measure - h_pred
lambda = exp(-omega_z*dt_m)
alpha = 1 - lambda²
beta = (1 - lambda)²
h = h_pred + alpha*residual
vz = vz_pred + (beta/dt_m)*residual
```

omega_z có đơn vị1/s, α/β vô thứ nguyên; với constant dt hai error poles đềuλ. Chọn bandwidth từ static noise và moving reference/lag, không coi nó là PID gain hoặc bộ default bay. Initial h theo ground reference, vz0. Residual gate dựa noise/dynamics; gia tốc thật không được reject vô hạn. dt0 là duplicate; gap quá lớn cần reacquire/reinitialize và blend output, không update bằng dt bị clip giả.

Range good là primary measurement; baro chỉ align/monitor, không correction lần hai từ nguồn đã tương quan. Range mất: coast rất ngắn rồi fallback nếu baro confidence đủ. Range recover cần confirm/blend state/output để tránh bước nhảy. h_now=h+vz·age chỉ dùng trong coast limit. Constant-velocity model có sai số khi tăng tốc; đo lag để giới hạn trajectory/bandwidth. Accel prediction là mở rộng sau khi calibration/rung được kiểm, không claim baseline là Kalman tối ưu.

### 5.3 XY odometry/uncertainty

Rotate/filter sample mới, dùng trapezoid giữa **hai sample liên tiếp hợp lệ**: p_next=p+0.5(v_prev+v_new)dt_flow. Không integrate cached sample như dữ liệu độc lập. Chỉ nối interval≤integration_gap_max đã kiểm; gap lớn → xy_estimate_ok=false và ghi displacement chưa quan sát. Không clamp p vào2m làm estimate tự hết trôi; estimate không là geofence độc lập.

Velocity bias b tạo error≈b·t, yaw bias làm frame quay. Diagnostic noise approximation: σ_p²+=σ_v²dt²; systematic bound B_p+=b_v_bounddt và yaw bound b_gyro_z·elapsed dựa phép đo thật. Không gọi đó là covariance EKF tối ưu. Nếu chưa đo bound, report unknown và chưa nghiệm thu position chặt. Các bound giúp chọn local duration hữu hạn; không quan sát absolute bias chỉ từ flow. Sau outage lớn không tự recover origin cũ; LAND hoặc reacquire khi disarmed/anchor.

### 5.4 Anchor extension

ExternalPoseSample={t_sample_us,frame_id,x_m,y_m,yaw_rad,covariance[3],valid,tracking_quality}. Nguồn theo một mốc phòng cố định: camera calibrated+marker/extrinsics hoặc localization tương đương. VIO bị drift không tự là absolute reference. Link có thể UART2 RX16/TX17 khi không GPS, logic3V3, hoặc ESP-NOW message riêng; chưa có model/connector được xác minh.

Cấp B dùng flow velocity tần số cao và pose correction position/yaw. Tại pose timestamp đã đồng bộ: e=p_anchor−p_est, K=P/(P+R), p+=Ke, P=(1−K)P từng axis; yaw wrap riêng. R/P cần đo. Latency lớn cần history/replay, không coi pose_now là hợp lệ. Capture p_sp trong fixed world khi entry; không reset p_sp mỗi lần anchor correction. Gate residual và reacquire bằng bounded blend. Anchor mất: local tạm chỉ khi uncertainty budget còn; quá budget → LAND.

Chương11 phải dạy chọn/calibrate/verify anchor và interface. Không hứa pinout phần cứng chưa có. Khi pose đo marker ngoài CG, transform marker→CG bằng q và lever arm trước fusion.

T_WA/frame_id phải được calibration cố định để biến room frame A sang control frame W; covariance diagonal có đơn vị [m²,m²,rad²]. Chọn ANCHORED trước ARM yêu cầu anchor fresh, frame/extrinsics/latency đã kiểm; capture p_sp từ pose CG tại ARM trong room frame cố định. Local origin0 có thể map bằng transform cố định T_AW, không âm thầm đổi mốc trong flight. Yaw innovation tại pose timestamp phải left-multiply quaternion/R với yaw correction phù hợp và cập nhật/replay history liên quan, không chỉ sửa scalar psi trong khi R/flow history ở hướng cũ. Nếu chưa có replay, chỉ nhận pose trong cửa sổ latency đã khai báo với synchronized history và phải kiểm correction/history nhất quán. Đây là yêu cầu triển khai extension, không claim host example đã có anchored estimator chạy được.

## 6. Controllers và anti-windup

### 6.1 Cascade và điểm chuẩn

Body origin là **CG**. Observer đứng lưu z_CG/vz_CG; height display và position error dùng h_bottom. r_bottom_B là bottom_point−CG, r_sensor_B là optical_origin−CG; tất cả lever arms có đơn vị m trong B.

```text
h_sensor = range_m*ct
z_CG_measure = h_sensor - e_z^T R_WB r_sensor_B
h_bottom = z_CG + e_z^T R_WB r_bottom_B
v_rot_bottom = e_z^T R_WB (omega_B cross r_bottom_B)
vz_bottom = vz_CG + v_rot_bottom

vz_bottom_sp_raw = K_pos_z*(h_bottom_sp - h_bottom)
vz_bottom_sp = asymmetric_limit_and_slew(vz_bottom_sp_raw)
vz_CG_sp = vz_bottom_sp - v_rot_bottom
```

Inner z velocity PI so vz_CG_sp với vz_CG rồi tạo az_CG_request. k_c/thrust mapping cũng dùng gia tốc CG. Height target0.90m vẫn là khoảng hở đáy tuyệt đối; h_bottom_ground phải đo, không mặc định0 nếu điểm chuẩn cao hơn chân đáp. Geometry đúng khi quay, nhưng derivative từ omega có noise: kiểm bounds/lag trong tilt envelope; không lấy derivative noisy height riêng để bù thêm.

XY positionP → velocityPI → acceleration request; axy và psi/az → attitude setpoint; angleP → body rate setpoint; ratePID → moment proxyµs; allocator/output → inverse/residual → anti-windup. PositionI=0 baseline. K_pos có đơn vị1/s. XY velocity cap theo norm; vz cap riêng lên/xuống, slew theo accel_limit·dt. Outer bandwidth phải thấp hơn inner đã đo, tỷ lệ3–5 là guideline phân tích, không kết luận từ nominalHz.

PI velocity lưu I trực tiếp theo acceleration:

```text
e_v = v_sp - v_measure
a_raw = K_vp*e_v + I_a + a_feedforward
a_accepted = limit_and_slew(a_raw)
I_a_next = clip(I_a+(K_vi*e_v+K_aw*(a_feedback-a_raw))*dt, ±Imax)
```

K_vp1/s, K_vi1/s², K_aw1/s, I_a/a m/s². Feedforward chỉ dùng derivative trajectory đã giới hạn nếu enable. Baseline không thêm angular-acceleration lever-arm feedforward; velocity feedback và position correction xử lý phần còn lại trong envelope nhỏ, phải đo tracking error khi thay tilt. Freeze/reset theo state khi ground/unhealthy. AW cần output constraints cùng units, không chỉ clampI.

### 6.2 XY acceleration sang attitude

a_Blevel=Rz(−psi)·a_W_xy, components a_f/a_l, A_req=g+az_CG_request dương:

```text
theta_raw = atan2(a_f, A_req)
phi_raw = -atan2(a_l, sqrt(A_req²+a_f²))
```

Near level theta≈a_f/g, phi≈−a_l/g. Minh họa a_f=0.30m/s², A=9.81→pitch+1.75° nose-down. Hãm drone trôi trước: e_vf<0→af<0→pitch âm/nose-up. Cap tổng thrust tilt và slew setpoint; 5° mỗi axis không phải cap tổng5°.

Sau final collective, dùng A_eff=g+az_fb, feedback model từ angles **accepted sau clamp/slew**: af_fb=A_eff·tan(theta), al_fb=−A_eff·tan(phi)/cos(theta), rotate về W. Đây là proxy khả năng lệnh theo local model, không gia tốc thực airframe. Khi final allocator làm mất PR hoặc collective vì saturation/slew vượt quantization tolerance, **freeze XY velocity I ở tick đó**; không hứa nhận biết chiều authority thực bằng một boolean. Back-calculation cho giới hạn tilt/velocity vẫn dùng đúng stages/units. Flow bad → không tích I, đưa tilt về level có giới hạn rồi LAND.

### 6.3 Collective quanh hover

needs measurement: c_hover(V) và k_c=dc/daz_CG [µs/(m/s²)] quanh hover. PWM không tuyến tính thrust; v1 local model chỉ dùng envelope nhỏ:

```text
ct = R_WB[2,2]
c_raw = c_hover + k_c*((g+az_CG_request)/ct - g)
az_fb = ct*(g+(c_eff-c_hover)/k_c) - g
```

Chỉ airborne, ct>ct_min, bound az/tilt. Không boost khi ground/touchdown hoặc nghiêng lớn; không chia thẳng toàn pulse1000–2000 như force. az_fb từ command cuối là proxy theo thrust slope, không gia tốc đo. AWz dùng residual cả collective allocation và slew. Mất collective lâu → giảm trajectory/LAND theo duration/error bounds; không tăngI vô hạn. SET_HOVER không đổi feedforward khi bay.

### 6.4 Attitude/rate và feedforward

AngleP: rate_sp=K_angle·wrap(angle_sp−angle), K1/s, rate cap/slew. Euler errors/body-rate approximation chỉ áp dụng near level; full quaternion large-angle controller không trộn trong baseline.

RatePID: u_raw=Kp·e+I_u−Kd·LPF((omega−omega_prev)/dt). Kpµs/(rad/s), Kiµs/rad, Kdµs/(rad/s²), I_u trực tiếpµs. D trên measurement, LPF theo dt actual. Sau mixer:
I_u_next=clip(I_u+(Ki·e+Kaw·(u_eff−u_raw))dt, ±Imax), khi airborne/healthy.

**Baseline trims và CG moment feedforward đều0** sau cân cơ khí; không chép−8µs legacy. Nếu phiên bản sau thêm known moment feedforward u_ff hoặc trim, AW phải dùng u_eff−(u_PID_raw+u_ff), hoặc subtract u_ff trước khi feedback PID. Không để intended feedforward tạo residual giả khi chưa saturation. D history reset đúng transition, không stale accumulator từ legacy degrees.

**Đa rate và integral ownership:** ratePID250Hz cập nhật I một lần sau mỗi final allocation, dt_rate thật. Outer velocityPI50Hz giữ a_raw/e_v giữa hai outer ticks; allocator250Hz tích lũy residual feedback theo tổng Σ(a_fb−a_raw_held)·dt_rate và bit có mất PR/collective authority. Tại outer tick kế tiếp, consume/reset tổng này đúng một lần: I+=Ki·e_v·dt_outer+Kaw·residual_integral. Không nhân mỗi tick250Hz với dt_outer20ms. Khi interval có authority loss, chặn phần Ki·e; back-calculation có thể tiếp tục tháo windup theo units. Data unhealthy thì không tích error, reset/freeze theo mode policy. Host examples phải thể hiện own dt hoặc ghi rõ single-rate illustration, không giả fullscheduler.

## 7. Mixer/PWM

### 7.1 Ma trận FLU cố định

```text
m1 = c+r_u-p_u+y_u    FL/CW/GPIO26
m2 = c-r_u-p_u-y_u    FR/CCW/GPIO13
m3 = c-r_u+p_u+y_u    BR/CW/GPIO14
m4 = c+r_u+p_u-y_u    BL/CCW/GPIO27

c_eff = (m1+m2+m3+m4)/4
r_eff = (m1-m2-m3+m4)/4
p_eff = (-m1-m2+m3+m4)/4
y_eff = (m1-m2+m3-m4)/4
```

Inverse dùng **final commands sau trim/round/clamp/slew**, không nominal request. Ví dụ c1450/r10/p−20/y5→1485/1455/1425/1435µs; inverse đúng1450/10/−20/5. Front tăng → nose-up là pitch âm. 1450 ở ví dụ không là hover của airframe.

### 7.2 Allocation policy có thể triển khai

Airborne priority roll/pitch → yaw → collective. Bounds[L,U] theo ESC/airframe đã đo, khác pulse_stop. Không đổi band theo radio tùy ý.

1. rp=[r−p,−r−p,−r+p,r+p]; nếu span(rp)>U−L thì scale r/p cùng factor.
2. Với mọi cặp i,j, tìm khoảng y thỏa −(U−L)≤rp_i−rp_j+(s_i−s_j)y≤U−L; s=[+1,−1,+1,−1]. Intersect các interval, clip y_request. Cặp equal-s được bảo đảm bởi RP span.
3. c_low=max_i(L−rp_i−s_i y), c_high=min_i(U−rp_i−s_i y); clip c_request vào khoảng này.
4. Round/clamp motor rồi slew theo elapsed actual; inverse final output và residual từng axis. Slew có thể giảm priority trong transient, phải phản ánh trong log/AW.
5. Authority mất kéo dài → giảm demand/LAND; không chỉ freeze mọiI từ flag không biết residual.

Ground: I0, no angle boost, giới hạn moment quanh collective ramp, không shift base lên để cứu floor. Transfer blendα0→1 từng motor giữa ground và airborne output; residual theo output blend thật. Touchdown latch tắt controller/mixer, mỗi motor **chỉ được giảm** tới stop.

### 7.3 PWM và stop

Verified-code:200Hz/16bit/1000–2000µs. Proposed giữ nếu đúng ESC nhận200Hz và logic3V3. Duty=round(pulse_us·2^bits·freq/1e6), clamp maximum2^bits−1. Đo period5ms/pulse bằng scope hoặc logic analyzer. Control250Hz/PWM200Hz khiến một số commands overwrite trước pulse mới và output delay0–5ms; đưa vào bandwidth budget.

Cali sketch50Hz có autosweep đến1400, không xác nhận compatibility200Hz. Kiểm không cánh với đường stop rõ. Boot gửi pulse_stop đã xác minh trước sensor/network. Reset/brownout/lastpulse behavior phải đo; watchdog reboot về DISARMED. Chưa đo ESC minrun/thrust curve nên1050/1495 không là default flight config mới.

## 8. Modes/failsafe

BOOT→DISARMED→PREARM→ARMED_IDLE→TAKEOFF_GROUND→TAKEOFF_TRANSFER→ALT_HOLD→LOCAL_HOLD; LAND→TOUCHDOWN→DISARMED; FAULT_LATCH. ANCHORED_HOLD chỉ enable khi extension được xác minh. Chọn final mode trướcARM, TAKEOFF explicit, không auto-arm.

| State | Entry/invariant | Hành vi/exit |
|---|---|---|
| DISARMED | Pulse stop; fresh session; I reset | Calibration/diagnostic; ARM request→PREARM |
| PREARM | IDs/axes/motor/voltage/calibration/link/timing tốt; auto cần range/flow verified; flat/stationary | Confirm liên tục→ARMED_IDLE; bad→DISARMED, WHY cụ thể |
| ARMED_IDLE | CaptureW/origin/hground một lần; spool có giới hạn; I0 | TAKEOFF; idle/link timeout/LAND→stop |
| TAKEOFF_GROUND | h_sp=h_bottom hiện tại, vzsp0, I0, no boost, moments limited | Bounded collective ramp; lift predicate range change/vz/demand/debounce; no-lift/unsafe→ground abort stop |
| TAKEOFF_TRANSFER | One-time liftoff event; preserve origin và running q/z/vz observer | Chỉ preload controller và init odometry timestamp, không reset observer vz0; ramp hsp từ hiện tại tới target, authority blend |
| ALT_HOLD | z hold, level/yaw relative | XY brake/position chỉ khi flow data good, height eligible, uncertainty budget |
| LOCAL_HOLD | psp origin, state có quality, thời gian giới hạn | Flow bad→tilt về level+LAND; gap lớn không automatic return tới điểm cũ |
| LAND | Capturehsp=current bottom height; blend velocity demand/PI bumpless | Descent giới hạn, XY damping chỉ healthy; ground approach→touchdown |
| TOUCHDOWN | Debounced near-ground/vz/contact/demand phù hợp | Latch no boost/mixer; từng motor chỉ giảm; timeout→stop |
| FAULT_LATCH | KILL/fatalIMU/nonfinite/extreme fault | Stop ngay/latch; reset và fresh session mới mở |

Liftoff/touchdown không chỉ height threshold. Ramp/threshold/confirm/timeout needs measurement; timer dùng elapsed actual. LAND lặp idempotent: không reset lần landing đầu, phase elapsed, trajectory, I hoặc setpoint; chỉ promotion severity được phép.

Vertical preload I_a=(ct(g+(c_previous−c_hover)/k_c)−g)−K_vp·e_v−a_ff, clampI. Nếu vượtIlimit cần sửa feedforward/trajectory trước thử. LAND không kéo hsp từ target cũ khi đã rơi sát đất.

### 8.1 Health khác eligibility

flow_data_ok chỉ từ status/seq/age/quality/range geometry/rotation verification. xy_control_eligible thêm airborne/height/mode/uncertainty. **Lost-data timer theo measurement xấu thật**, không controller suppression/ground/low-height. Healthy flow và spool>2s không được FLOW_LOST. WHYHEIGHT_NOT_ELIGIBLE khác WHYFLOW_LOST; replayA01 kiểm điều này.

### 8.2 Limits đề xuất để bench/replay, chưa tuning

Heartbeat20Hz/linkloss0.5s; flow/range fresh50ms với nominal100Hz; invalid0.10s yêu cầu degradation LAND; reacquire0.2s; coast tối đa0.10s. IMU age>8ms là fatal baseline250Hz. Đo loaded scheduling trước chọn gate; nếu không đạt, sửa kiến trúc/rate hoặc phân tích khoảng dịch chuyển/sai số trước đổi thời hạn, không tăng vô hạn để che loss.

| Event | Ground | Airborne |
|---|---|---|
| Link loss | Abort/stop | LAND khi height/attitude healthy, không auto-resume |
| Flow loss/bad scale | Block auto-flight | FreezeXYI, tilt vềlevel có giới hạn, LAND |
| Range loss | Block TAKEOFF | XYoff; alignedbaro confidence tốt→LAND tạm, không tiếp mission |
| BMP bad/range good | Report degrade | Range tiếp tục/policy LAND; không discard good range |
| Both height loss | Abort | Coast ngắn rồi bounded blind descent chỉ nếu attitude good/path đã thử; max blind time→stop, không bảo đảm hạ mềm |
| IMU loss/nonfinite | Stop/latch | Stop ngay/latch vì không biết tư thế |
| Battery low/sag | Block ARM | LAND theo threshold đo; sửa nguồn nếu brownout |
| Persistent mixer sat/tilt | Abort | Giảm trajectory/LAND khi còn controllable; extreme fatal→stop |
| KILL | Stop ngay | Stop ngay, thrust mất và có thể rơi; intentional operator command |
| Deadline miss | Block prearm | Single miss freezeI; repeated→LAND khi state còn tốt; fatalage→stop |

Blind ramp/timeout needs fixture measurement và mission bounds. Không giữ lastPWM vô hạn; mất IMU không gọi ramp1.5s là controlled landing.

## 9. Firmware modules, schedule, config và log

Implementation mới khi người dùng build ở thư mục riêng, không overwrite main/hold. Host examples đặt dưới examples/.

| Module | Contract | Legacy map |
|---|---|---|
| board_config/manifest | Pins/IDs/schema/units/version | Reuse pins, thay hardcoded tuning bằng measured configuration |
| imu_driver | Raw verified/timestamp/timeout | Reuse burst/readback, strict chip dispatch và DRDY |
| mtf_driver | Bytes→RangeFlowSample | Reuse checksum parser, thêm time/seq/backlog, sửa tên checksum |
| bmp_driver | PressureSample | Reuse Adafruit bus; exact version/blocking budget |
| calibration | R_BS/S_flow/K_rot/scales/offset/temp | Thay boot level tùy ý và validity gộp |
| attitude | q/rates/history | Common corrected rates và filter§4.2 |
| navigation | Events→height/velocity/position/health/bounds | Observer và unique-sample integration mới, bỏ first-lock reset |
| controllers | State/setpoint→requests | Reuse cascade/D-on-measurement concept, SI/AW mới |
| allocator/output | Request→final/effective/residual | Pitch sign/motor inverse/bounds/stop theoFLU |
| modes/safety | Command/health→transition | Reuse explicit ARM/LAND concept, timer/severity mới |
| command_link | Peer/session/seq/type | Reuse binary ESP-NOW/CRC/encryption; KILL slot riêng |
| log/telemetry | Snapshot→bounded records | Raw timestamps/residual/actual-stop/battery mới |

### 9.1 Schedule proposed

| Work | Nominal | Owner | Budget/cách kiểm |
|---|---:|---|---|
| IMU burst+q history |1kHz |Core1 high priority |<1ms period, đo actual DRDY/sample gap |
| Rates/mixer/output |250Hz |Core1 |Target WCET<2ms của period4ms, đo loaded |
| Angle control |125/250Hz synchronized |Core1 |dt riêng theo elapsed thực |
| z/XY outer |50Hz |Core1 |dt khoảng20ms, health kiểm mỗi rate tick |
| MTF/event navigation |Sensor~100Hz |Core0 |Bounded drain/queue, sample latency/age |
| BMP |25–50Hz |Core0 AUX owner |Blocking conversion không trong IMU task |
| Link RX |Callback bounded packet |Wi-Fi/Core0 |Hai đường KILL/normal theo§9.3 |
| Radio/status |10Hz |Core0 low priority |Version/payload và drop counters |
| Diagnostic log |Selected100–250Hz |Core0 low priority |Binary streams theo throughput budget |
| OLED |≤4Hz disarmed/idle |Core0 low priority |Mutex skip, không I2C transfer khi bay |
| PWM output |200Hz conditional |Hardware LEDC |Scope kiểm phase/delay/pulse |

Affinity không bảo đảm WCET: Wi-Fi/flash/critical section có cross-core impact. dt thực theo module, log rawdt/age; ngoài valid range→health decision, không silently clamp50ms rồi claim physics đúng. Không catch-up nhiềuPID với cùng một sample. Rate count phải chia elapsed window thật.

### 9.2 Configuration/toolchain

Schema có version, hardwareID, hash, buildID và units. GPIO/protocol đã xác minh có thể ghi số; tham số phụ thuộc measurement dùng MEASURE_REQUIRED và ARM validation:

- Hardware: exact chip/ranges/R_BS/gyro-accel scales/bias/temp/S_flow/K_rot/geometry/voltage.
- Plant: mass/arms/ESC stop/minrun/max/PWM/c_hover(V)/k_c/thrust headroom.
- Estimator: noise/latency/observer bandwidth/filter/gates/drift bound.
- Control: rate/angle/z/XY gains, limits, anti-windup, trajectories và confirmation.
- Safety: voltage/tilt/rate/height/radius/duration/age/source fallback limits.

Ví dụ tên illustration không là default flight config. Legacy1495/12cm/4.5 không trở thành calibration mới. Pin compiler/Arduino ESP32 core/libraries sau compile thật. LEDC và callbacks core2.x/3.x khác API, cần adapter; không claim buildESP32 từ Python selfcheck.

Environment root đã khảo sát: ArduinoCLI1.5.2-rc.1 có sẵn, core list bị AccessDenied khi follow symlink Arduino15/packages trong sandbox nên chưa build sketch gốc. lib list đọc được BMP3XX2.1.6, BusIO1.17.4, GFX1.12.6, SSD1306 2.5.17, UnifiedSensor1.1.15, ESP32Servo3.2.1, MPU6050 2.2.9. Các sketch có version guards cho ESP-NOW callbacks nhưng guards không thay compile validation. Chương6 cung cấp command recipe và manifest, ghi đúng phần chưa compile/nạp; không tự cài ngoài workspace.

### 9.3 Command và emergency path

Packet có peer, protocol/type/length, checksum, sequence wrap-aware và session mới. Heartbeat riêng; bỏ duplicate ARM/TAKEOFF; LAND idempotent. Target/hover chỉ đổi khi disarmed. ACK ghi accepted/rejected/result cùng reason/state. Receiver không suy link fresh từ packet tự gửi.

Callback làm phép kiểm bounded cho packet nhỏ cố định: peer/length/magic/version/CRC/session/command. KILL hợp lệ đi thẳng atomic latched kill slot bằng release-store; rate tick acquire-load trước control/allocator và gửi pulse_stop bypass mọi slew. Lệnh thường đi queue hữu hạn, overflow tăng counter. Worker không phải nơi đầu tiên nhận KILL, nên normal queue đầy không làm rơi KILL. Sau callback, stop trong tối đa một period4ms cộng jitter đo; radio delivery delay/loss nằm ngoài guarantee. Đầu ngắt nguồn vật lý dùng khi radio không truyền được. Heartbeat/lệnh tiếp theo không xóa latched KILL.

### 9.4 Log contract và transport budget

Mỗi session ghi build/config/calibration IDs. Fast record cần timestamps/dt/runtime, gyro/rate setpoint/PIDterms, moment/collective requests, all4final motor commands và inverse/residual. Sensor stream ghi raw/calibratedIMU/clip/q, rawrange/status/strength/geometry/residual, pressure/P0/offset, flow raw/status/quality/sampletime/height/S/K/v/dt, position/velocity/bounds, ages/dataOK/eligibility/battery. Event stream ghi full enumWHY/mode/phase/time/commandseq/session. Decoder có schema/unit headers.

**Transport phải đủ bền vững:** UART115200/8N1 tối đa lý thuyết11.52KB/s trước overhead. Packet248byte×250Hz=62KB/s, chưa header/checksum; không thể gửi đủ qua UART này. Bounded ring chỉ chịu burst, không sửa thiếu throughput kéo dài.

Phương án đề xuất: binary rate stream nhỏ khoảng40byte×250Hz=10KB/s, sensor/nav stream khoảng64byte×100Hz=6.4KB/s, event overhead. Tổng dự kiến>16.4KB/s nên UART115200 không đủ cả hai. Chọn UART0 baud cao hơn, ví dụ460800/8N1 có46.08KB/s lý thuyết, **chỉ sau khi USB bridge/receiver/log writer được đo**; hoặc giảm/tách stream theo từng bài test với byte budget rõ. Không đồng thời in CSV/text vào cùng cổng làm phá binary decoder. Timestamp và sequence giúp phát hiện mất record; logging overflow giảm diagnostic data và báo drops, không block control.

Radio telemetry10Hz là monitor; status2–10Hz không đủ tune rate hoặc phân biệt high-frequency oscillation. Chương6/12 phải tính payload×rate, đo sustained rate/ring high-water/drops và thu đúng stream cho vòng đang tune. Kết thúc log sau event stop_commanded/PWM_at_stop xác nhận cả4output đã tới pulse_stop, không ngay khi chữTRIPPED xuất hiện. Nếu không có RPM sensor, event này không chứng minh rotor đã ngừng vật lý; người dùng chờ spin-down và quan sát thật trước tới gần cánh. Historical logs của binary khác không là nghiệm thu current config.

## 10. Build/tuning progression người dùng thực hiện

Mỗi bài trong sách có đồ dùng/input, thao tác đánh số, kết quả cần quan sát, dấu hiệu fail, cách dừng và gate quay lại. Không cánh khi không cần lực; fixture phải biết freedom/load và có đầu ngắt nguồn. CompilePASS không là flightPASS.

| Gate | Việc làm/evidence | Nếu fail |
|---|---|---|
| G0 | BOM/chip/cell/mass/CG, continuity/polarity, DMM rails, USB backfeed/ripple/load step | Sửa nguồn trước nối theo net nghi ngờ |
| G1 | Toolchain manifest, compile sketch mới, boot/reset output stop | Sửa adapter/output backend |
| G2 | Không cánh từngGPIO/rotation/pulse/rate/minrun/KILL | Sửa map/wiring/prop, không patchgyro sign |
| G3 | ID/readback/6face/level/±rate/commonbias/rung/timing | Sửa calibration/orientation/mount |
| G4 | Thước nhiều height/góc, pressure warmup/latency/source change | Sửa geometry/gates/observer |
| G5 | Translation/return nhiều height, pure rotations, vertical motion | FitS/K/latency, chặn LOCAL_HOLD khi chưa đạt |
| G6 | Replay modes/slowspool/duplicates/reset/wrap/gap/AW/touchdown | Sửa architecture trước có lực đẩy |
| G7 | Attitude/thrust fixture, rate smallstep/current/c_hover/k_c | Sửa mechanics/filter/CG/plant |
| G8 | XYoff; zvelocity rồi height thấp→0.8–1m | Kiểm lag/residual/AW trước gain |
| G9 | Flow brake v_sp0, positionP0, perturb nhỏ | Kiểm sign/rotation/quality/tiltlag |
| G10 | Origin fixed, position error nhỏ, camera/time budget | Đo bias/drift, quyết định cần anchor |
| G11 | Fault bench rồi controlled trial, landing/contact/stop | Sửa health/transition, chưa full trial nếu fail |
| G12 | Nhiều lượt30s steady, video+log/metrics/conditions | Báo criterion fail và rollback gate |

Tuning theo log: rateP tăng từng bước tới tracking đủ nhanh, dừng trước ringing/noise; D chỉ nếu dynamics cần damping và noise cho phép; I sauP/D để bỏ static error mà không saturate. AngleP chậm hơn rate. Chốt observer lag trước velocity gains; zvelocityP→smallI→heightP. XYvelocityP→smallI sau sign/rotation; positionP cuối với speed/tilt/accel caps. Mỗi thử đổi một nhóm tham số, ghi hypothesis/before-after/logID/rise/overshoot/RMS/saturation/voltage/temp.

Đo c_hover từ steady ct≈1,vz≈0, không saturation, mean c_eff với height reference; battery khác đo lại. k_c bằng small collective perturbation và reference acceleration hoặc thrust standT(c): k_c=m/(dT_total/dc) quanh hover. Ghi thrust/current/mass/geometry/uncertainty. Tuning book phải dạy cách quyết định từ dữ liệu và khi quay lại gate trước, không chỉ câu “tune cho ổn định”. Measurement/acceptance là hướng dẫn và biểu mẫu trống, không điểm chờ viết sách.

## 11. Primary sources và evidence

Nguồn official đã mở ngày2026-10-01. Latest library source không tự là installed version:

- [MicoAir Micolink decoder](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/): payload/checksum/units.
- [MTF-01](https://micoair.com/optical_range_sensor_mtf-01/) và [MTF-01P](https://micoair.com/optical_range_sensor_mtf-01p/): tách variants/spec conditions.
- [PX4 Optical Flow](https://docs.px4.io/main/en/sensor/optical_flow): range/flow, rotation checks/offset. Trục PX4 khác sách, không copy signs.
- [ArduPilot flow testing](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html): fixture motion/gyro/scale verification.
- [PX4 EKF2 source/vision concepts](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf): quality/externally referenced pose; baseline không dùngEKF2.
- [TDK MPU datasheet](https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6000-datasheet1.pdf), [Bosch BMP388](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf), [BMP390](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf), [Espressif ESP32](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf): electrical/chipIDs; boardVIN cần xác minh.

Giới hạn truy cập register datasheet, source positions và net extraction ở [hardware audit§9](working/AUDIT_HARDWARE.md). Checkpoint docs không quyết định behavior source hiện tại.

## 12. Handoff tác giả sau freeze

Versionv1.0 đã frozen sau review chéo. Root có thể giao ba nhóm tác giả theo ownership bên dưới. Tác giả không tự đổi axes/units/mixer/observer/modes; gửi câu hỏi kiến trúc cho technical_lead. Sửa lỗi diễn giải/spacing được phép; thay đổi architecture cần chủ trì quyết định và cập nhật version/chương/hình bị ảnh hưởng.

Câu hỏi measurement còn mở, không ngăn viết sách: identity/voltage/ESC/thrust-current/mass/CG/geometry/c_hover/k_c/flowS-K-latency-noise/observer bandwidth/drift bound/anchor hardware/toolchain build. Viết conditional paths và phương pháp đo, không điền giá trị “bay được” giả.

### 12.1 Thuật ngữ và quyết định dùng chung

FLU proper rotation; roll phải xuống/pitch mũi xuống/yawCCW; rad/SI nội bộ; body originCG; h_bottom khác h_sensor/slant/ground-relative delta; observerz_CG/vz_CG và conversion bottom ở§6.1; omega_corrected dùng chung. LOCAL_HOLD có drift, ANCHORED_HOLD có điều kiện. Requested/allocated/final/effective là stages riêng; data_ok khác eligible; I contribution units thống nhất; motor_stop khácTRIPPED. Legacy adapter chỉ ở boundary, không dùng forward/right với matrix RH chưa đổi dấu.

Quyết định đã phân tích: giữ pinmap có điều kiện phần cứng; vẽ lại nguồn; strict IDs; flat launch target0.9m; quaternion common rates/ARMframe; per-stream timing và range alpha-beta/baro fallback; flow rotation test bắt buộc; unique odometry không harddeadband/clamp/firstlock reset; positionP/velocityPI/ratePID; final motor inverse AW; explicitARM/health/severity/immediate fatal stop; measurement config/raw logs và transport budget.

### 12.2 Ownership và đầu ra ba nhóm

| Nhóm | File được ghi độc quyền | Nội dung chương | Nguồn/hình/ví dụ |
|---|---|---|---|
| 1–5 |chapters/01_*.md đến05_*.md; figures/01_* đến05_* | Bài toán/old failures; vật lý/moment/axes/transforms/integration; feedback/PID/dt/filter/cascade/saturation; hardware thật; BOM/assembly/wiring | DESIGN§1–3,6–7; AUDIT phần cứng/main. System/layout/power/axes figures, ảnh repo chú thích rõ; không giả ảnh airframe |
| 6–9 |chapters/06_*.md đến09_*.md; figures/06_* đến09_*; examples/reference_core.py; examples/reference_selfcheck.py | Toolchain/module/time/data; IMU/MTF/BMP/calibration; estimator với ví dụ số; attitude/motor/modes/failsafe và một chu kỳ đầy đủ | DESIGN§3–9; AUDIT timing/control. Hình sensor flow/cascade/mixer/timeline/states; host runnable quaternion/observer/flow/allocator/AW, selfchecks |
| 10–13 |chapters/10_*.md đến13_*.md; figures/10_* đến13_*; examples/log_analysis.py; examples/sample_config.json; examples/measurement_forms.*; examples/illustrative_log.csv | Height80–100cm; XYlocal/anchor/observability; build/tuning/log/independent acceptance; troubleshooting/exercises/answers | DESIGN§1,4–10; AUDIT issues/log provenance. Plots response/lag/saturation/drift ghi minh họa, metric tools và blank forms |

Filename chapter NN_*.md, local figure link ../figures/name.svg tương thích build book. Hình SVG có nguồn editable, thêm PNG khiPDF cần. Phải có ít nhất các hình thật: toàn hệ thống, layout, nguồn/tín hiệu, axes/rotors, sensor flow, controller cascade, mixer, timeline, states và response plots. Group2 có thể composite hoặc subfigures cùng prefix để giữ ownership.

Công thức ASCII/Unicode inline code hoặc fenced text với biến được định nghĩa; **không LaTex/CDN**. Hình dùng màu trục thống nhất, viewtop ghi rõ, font đủ đọc, đánh số/chú thích và đoạn giải thích người đọc cần rút ra gì. Simulation plots ghi “minh họa — dữ liệu mô phỏng”; log thật ghi source/binary/measurement limitations.

Mỗi chủ đề quan trọng theo mạch: trực giác→cơ chế/công thức→ví dụ số minh họa→áp dụng drone→code/hình→thực hành đánh số→cách kiểm tra, dấu sai và cách dừng. Mỗi chương có câu tự kiểm tra/bài tập cùng đáp án/gợi ý. Phân biệt host runnable với pseudocode/firmware sketches. Root kiểm môi trường thực, không claim board compile từ Python.

Editor ghép13chương/mục lục/glossary/appendix/bibliography, kiểm links/images/font/formulas/PDF. Technical lead review math/estimators/z/XY/modes/mixer/examples trước xuất. Không ép số trang nhưng không bỏ tutorial/practices để gọi dàn ý là manual.

### 12.3 Checklist review v1.0

- Pin/power/identity có điều kiện đúng chứng cứ; artifact nguồn cũ không được dùng như lắp thật.
- R_BS thuộcSO(3); scalar legacy adapter riêng; gravity projection khác thrust acceleration.
- Body originCG, bottom/sensor/range/pressure datums và rates nhất quán.
- Range/flow pair cùng timestamp, per-state timeline, ARM frame quaternion, late/drop policy rõ.
- Flow có rotation/lever arm calibration; XY/yaw drift và anchor requirements công bố.
- Controller–allocator–AW cùng units; final output feedback; trim/feedforward không tạo residual giả.
- Health timers không trộn eligibility; transfer preserve observer; LAND idempotent; touchdown no-increase; KILL bypass queue.
- Timing/PWM/transport measured requirements và host-vs-board test limits ghi đúng.

