# Chương 7. Cảm biến: phép đo, đơn vị và độ tin cậy

Cảm biến trả số trong một hệ trục, tại một thời điểm và điều kiện hoạt động. IMU đo quay/lực riêng; MTF đo khoảng cách/chuyển động ảnh; BMP3xx đo áp suất. Kiểm danh tính/rail theo §4.1–4.3 và chân §5.3, không suy chip từ tên thư viện.

![Luồng dữ liệu cảm biến](../figures/07_sensor_dataflow.svg)

*Hình 7.1. Parser kiểm khung tin, calibration đổi đơn vị/trục, estimator suy trạng thái. Checksum đúng, phép đo đáng tin và điều khiển đủ điều kiện là ba quyết định riêng.*

## 7.1. IMU: vận tốc quay và lực riêng

Theo §2.4, accelerometer đo lực riêng: `a_W=R_WB*f_B+[0,0,−g]`. Phẳng đứng yên đọc gần `(0,0,+g)` m/s², chưa phải đang gia tốc lên. Trong AHRS, tên `a_B` chỉ lực riêng đã hiệu chuẩn.

Gyro đổi đúng một lần từ raw sang rad/s. Với đúng MPU6050 và readback dải ±500 deg/s, scale là 65,5 LSB/(deg/s); ±4 g là 8192 LSB/g theo [TDK register map §4.17/4.19](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Register-Map1.pdf). Raw gyro 3275 cho 50 deg/s≈0,87266 rad/s trước bias; accel z=8192 cho 1 g≈9,81 m/s². ID/config/byte order/dấu phải đúng; chip ID lạ chưa bảo đảm register tương thích.

Đọc burst 14 byte cho accel/nhiệt/gyro; timeout/short-read làm mẫu invalid. DRDY/FIFO giúp xác định mẫu mới nếu triển khai. Poll 1 kHz chưa chứng minh 1000 mẫu mới/s. Ghi acquisition time, mẫu lặp/gap/clip; map accel và gyro bằng cùng `R_BS` ở §2.3.

Gyro bias 0,01 rad/s tích 30 s thành khoảng 17,2° yaw drift. Đo mean/std sau ổn định nhiệt; accel sáu mặt để fit bias/scale. Một `omega_corrected` chung tới AHRS/PID/flow. Bias chỉ cập nhật chậm lúc DISARMED, motor dừng và stillness được xác nhận; freeze khi bay. Đổi nhiệt/mount/dải đo cần kiểm hiệu lực calibration. Clip/rung/norm/dt gap có cờ riêng.

Với mô hình scale chéo bằng 0, tính từng trục từ hai mặt: m_plus/m_minus [m/s²] là trung bình SI danh định khi trục sensor ấy lần lượt hướng lên/xuống. `b=(m_plus+m_minus)/2`, `s=2*g/(m_plus−m_minus)`, `f_corr=s*(f_nominal−b)`; b [m/s²], s vô thứ nguyên. Ví dụ m_plus=10,01 và m_minus=−9,61 cho b=0,20 m/s², s=1,00. Làm cả ba trục, rồi áp R_BS; kiểm một tư thế khác không dùng để fit. Giả định axes/fixture đúng và scale từng trục đủ; ghép chéo lớn cần calibration model/review riêng. Gyro bias là mean stationary, kèm kiểm std/stillness/nhiệt.

**Thực hành 7.1 — đơn vị và sáu mặt.** Đầu vào: không cánh, bệ/thước góc, raw+SI log.

1. Đọc WHO_AM_I và readback dải/filter/sample config, lưu nhiệt/build ID.
2. Sau warmup, ghi mean/std gyro/accel khi đứng yên; không clip/gap.
3. Đặt từng trục lên/xuống, fit bias/scale rồi map R_BS; kiểm vector gravity trong B.
4. Quay roll+ phải xuống, pitch+ mũi xuống, yaw+ CCW nhìn trên; body rates/góc đúng dấu.
5. So rates đã trừ bias ở cả AHRS/PID/flow.

Đạt khi phẳng gần `(0,0,+g)`, các quay ± đúng và noise/bias trong budget. Sai nếu q_B âm khi pitch+, magnitude sai hệ số hoặc gyro còn deg/s. Dừng motor, sửa driver/map/config trước gắn cánh; không đổi mixer để che dấu.

## 7.2. MTF: khoảng cách và tốc độ ảnh

Range là khoảng cách dọc tia tới bề mặt; nghiêng trên sàn ngang làm tia dài hơn chiều cao đứng. Optical flow là chuyển động vân ảnh; tịnh tiến, quay, height và mounting cùng ảnh hưởng nó. Sàn trơn/bóng/tối, vật đi qua hoặc lens bị che có thể làm dữ liệu xấu. Range và flow có chất lượng riêng trong cùng packet. MTF-01/01P có điều kiện khác: chọn gates theo variant thật.

### Khung tin và checksum

Micolink 0x51 có payload 20 byte little-endian, khung đã khảo sát 27 byte. Parser tìm header, kiểm type/length, thu đủ byte, kiểm sum8 rồi giải mã/publish. Không bắt đầu lại vì payload chứa pattern header. Khung thiếu có timeout; khung lỗi tìm lại ranh giới. Kiểm length trước copy vào struct nhỏ. Nguồn layout: [MicoAir decoder](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/).

| Offset payload | Trường/kiểu | Ý nghĩa |
|---|---|---|
| 0–3 | `time_ms`, uint32 | đồng hồ sensor, unwrap/map |
| 4–7 | `distance`, uint32 | mm; 0 là unavailable |
| 8/9/10/11 | strength/precision/distance-status/reserved, byte | metadata range |
| 12–13/14–15 | `flow_x/flow_y`, int16 | có dấu, cm/s tại 1 m |
| 16/17/18–19 | quality/flow-status/reserved | metadata flow riêng |

Distance bytes `E8 03 00 00` cho 1000 mm; flow `EC FF` cho −20 khi đọc int16, chưa phải 65516. Header 6+payload 20+checksum 1=27 byte. Đổi SI sau decode đúng dấu/endian.

Checksum là cộng byte modulo 256 trên vùng protocol quy định:

```text
sum8 = (byte0 + byte1 + ... + byte_before_checksum) mod 256
```

Ví dụ `[0x10,0x20,0xF0]` cho sum8=0x20. Hai byte đổi +1/−1 có thể giữ sum; checksum chưa chứng minh measurement đúng. Parser dùng coverage/order đúng revision, giữ dev/sys/seq/time/status/precision. Radio command dùng CRC16 và xác thực peer/session/type/length/seq riêng (§9.6).

### Đổi đơn vị, ghép range và bù quay

Range mm nhân 0,001 ra m. Flow raw là cm/s tại height 1 m; chuyển thành optical rate rồi nhân chiều cao tại sensor:

```text
u = S_flow * (raw_flow - raw_bias) * 0.01 / 1.0m  [1/s]
v_sensor_xy = h_sensor * u_trans                  [m/s]
```

S_flow là ma trận 2×2 đổi trục có dấu/scale; raw bias cùng đơn vị raw. `u_trans` đã trừ quay. Ví dụ raw=30, map=+1, bias=0 cho u=0,30/s; h_sensor=0,50 m cho v=0,15 m/s. Dùng setpoint 0,90 m thay height thật sẽ phóng đại 80%; dùng h_bottom cũng sai scale khi sensor cao hơn đáy. Chương 8 dùng range cùng khung tin và q/rates history cùng sample time.

Không xóa flow nhỏ bằng vùng chết cứng trước odometry: xóa 0,02 m/s trong 30 s xóa 0,6 m chuyển động. Một LPF theo mẫu mới `alpha=1−exp(−dt/tau_v)` được chọn từ noise/lag; thêm filter không tự chữa drift.

Gates kiểm status/quality/strength, range/tilt, tuổi mẫu và phần dư so dự đoán (innovation). Quality 40/strength 10 trong source cũ chưa là calibration. Median3 tùy chọn phải tính delay; ba khung cùng nhảy chưa chứng minh mặt sàn đã đổi.

Flow cần đo static bias, translation nhiều height để fit S_flow, rồi quay quanh optical origin để fit K_rot. Chỉ đặt K_rot=0 khi đã chứng minh module bù quay nội bộ. Chưa kiểm thì `flow_rotation_verified=false`, LOCAL_HOLD bị chặn.

**Thực hành 7.2 — range đúng mốc.** Đầu vào: thước/bệ nhiều height/góc, MTF nhận dạng và lever arms đã đo; không cánh.

1. Đo raw range/status/strength/time ở nhiều khoảng hở thật trên sàn ngang.
2. Fit offset/scale; dùng geometry sensor/CG/bottom, không zero groundRange tùy ý.
3. Nghiêng nhỏ biết trước, so `range*cos(phi)*cos(theta)` với height sensor bằng thước.
4. Đưa vật vào beam có kiểm soát; kiểm flags/reject, không đổi reference sàn.

Đạt khi sai số/latency trong budget ở nhiều góc. Sai nếu slant gọi là h_bottom hoặc offset thay đổi theo bệ. Dừng khi ngoài envelope; sửa geometry/gates trước observer.

**Thực hành 7.3 — flow tịnh tiến và quay.** Đầu vào: ray/thước/fixture, sàn có texture đủ sáng, raw flow/range/q/rates log; không cánh.

1. Sau warmup giữ stationary, ghi bias/noise; IMU xác nhận stillness.
2. Đi trước/sau, trái/phải với quãng đường/thời gian biết trước ở ít nhất ba h_sensor; fit S_flow và kiểm lượt đi-về.
3. Quay quanh optical origin cố định, đồng bộ rates/time, fit K_rot. Sau bù ảnh quay, `u_trans` và `v_sensor_B_xy` gần 0 theo budget. Lever arm khác 0 thì `v_CG_B_xy=−(omega_B×r_sensor_B)_xy`: CG thật dịch quanh điểm quay; không ép CG về 0.
4. Quay quanh CG cố định; sau bù quay **và** lever arm, v_CG_xy gần 0. Nâng/hạ thẳng để đo ghép chuyển động đứng và envelope tilt/vz của model 2D.
5. Lưu calibration ID, sàn/ánh sáng/height/rates và error budget; chỉ bật rotation_verified sau đạt.

Đạt khi đúng direction/scale/return và đúng điểm cố định ở phép quay. Sai nếu đi trước thành velocity trái, phần dư tại điểm cố định còn tỷ lệ omega hoặc error tăng theo height. Dừng, giữ LOCAL_HOLD chặn; sửa axis/time/K/lever arm trước position gain.

## 7.3. BMP3xx: áp suất thành độ cao tương đối

Áp suất giảm khi lên cao; barometer chưa đo khoảng cách tới sàn. Nhiệt/luồng cánh làm sai tín hiệu nhỏ gần mặt đất. Sau warmup lấy P0 tại mốc biết trước:

```text
h_baro = -(R_air*T_K/g) * ln(P/P0)
R_air ≈287.05 J/(kg·K); T_K = temperature_C +273.15
P và P0 cùng đơn vị, thường Pa; h_baro [m]
```

Ví dụ T=298,15 K, P0=101325 Pa, P=101313 Pa cho h≈1,03 m. Chênh 12 Pa đã gần 1 m; noise vài Pa đáng kể với mục tiêu centimet. Pa/hPa phải đổi cả hai phía nhất quán.

Kiểm ID BMP388=0x50/BMP390=0x60, rail/address/SDO/CSB. `performReading()` có thể chờ conversion tùy library/config; ODR 50 Hz chưa chứng minh 50 mẫu mới/s. Log conversion/read time/seq. BMP chạy Core0 AUX, không chặn IMU.

Range tốt/ổn định thì align baro về z_CG:

```text
b_next = b + alpha_align*(z_CG_range - h_baro_CG - b)
z_CG_baro_aligned = h_baro_CG + b
```

b [m]; h_baro_CG đã đổi datum. Update offset trên mẫu mới, freeze khi bất đồng/transient/range xấu. Baro đã align chưa là phép đo độc lập để correction observer lần hai. Mất range: offset frozen, confidence đủ mới hỗ trợ LAND tạm. Baro không đo clearance tại sensor để scale flow; XY tắt theo policy.

**Thực hành 7.4 — pressure và fallback.** Đầu vào: bệ/thước, BMP+MTF không cánh, log/nhiệt/đồng hồ.

1. Warmup, ghi Pa/°C/P0/ID/library/config và cadence mẫu mới.
2. Đưa bệ lên/xuống known height; so noise/lag/offset với thước.
3. Align z_CG khi range tốt, replay range loss: b frozen, source fallback rõ.
4. Recover range có confirm/blend không bước nhảy output; BMP xấu/range tốt thì vẫn giữ range.

Đạt khi unit/datum/source đúng và hết budget thì hạ cấp rõ. Sai nếu hPa gọi Pa, cached BMP thành mẫu mới hoặc baro được dùng scale flow. Dừng source replay, giữ stop; sửa time/datum/driver trước có lực.

## 7.4. Đọc log cảm biến thành quyết định

Xem raw/status → sample time/age → calibration/trục → residual → state/source → eligibility. Flow tốt nhưng height thấp chưa là mất dữ liệu (§9.5). Quay tại chỗ mà v xuất hiện: đổi tốc độ/điểm quay để tách K_rot, time map và lever arm; bảng module cần sửa ở chương 13.

## 7.5. Tự kiểm tra và đáp án

1. Phẳng đứng yên, accelZ≈g là gia tốc lên g? **Không; lực riêng chống gravity, a_W≈0.**
2. Raw flow=20, h_sensor=0,75 m, bias=0/map+1/no rotation: velocity? **0,20/s×0,75 m=0,15 m/s.**
3. Sum8 đúng chứng minh range đúng sàn? **Chưa; status/geometry/strength/age/innovation còn phải qua.**
4. Vì sao quay trước LOCAL_HOLD? **Ảnh quay bị hiểu thành translation sẽ tạo tilt sai khi đổi tư thế.**
5. Range mất, lấy baro 0,9 m scale flow? **Không; baro relative altitude chưa đo clearance. Tắt XY/LAND có điều kiện.**
6. Aligned baro là reference độc lập nghiệm thu range? **Không; offset đã học từ range. Dùng thước/video độc lập.**
