# Chương 8. Ước lượng trạng thái từ mẫu mới

Bộ ước lượng biến các mẫu có nhiễu/trễ thành trạng thái nhất quán và độ tin cậy. Baseline dùng bộ lọc bổ sung (complementary filter) bằng quaternion cho tư thế, observer alpha-beta tại CG cho z/vz, range chính/baro dự phòng và flow cho vận tốc/vị trí tương đối. Gyro/flow chưa biết yaw/vị trí phòng tuyệt đối; p giữ trong RAM sau mất dữ liệu chưa chứng minh drone đứng yên. Kernel host ở [reference_core.py](../examples/reference_core.py), giới hạn triển khai ở §6.7.

## 8.1. Tư thế là phép quay, không phải ba dấu độc lập

Theo §2.2–2.4, `v_W=R_WB*v_B`, `R^T*R=I`, `det(R)=+1`, body origin tại CG. Giữ riêng hai quan hệ dấu: chiếu gravity trên accelerometer tĩnh và gia tốc ngang do thrust.

### Quaternion với thành phần scalar đứng trước

q=(w,x,y,z) là bốn số biểu diễn phép quay, norm=1. Quay θ quanh trục đơn vị n: `q=(cos(θ/2),n*sin(θ/2))`. Quaternion tránh điểm kỳ dị của Euler; body rates chưa luôn bằng đạo hàm các góc Euler. Phép nhân ⊗ ghép quay theo thứ tự. Với q body→world và omega_B [rad/s]:

```text
q_dot = 0.5 * q ⊗ [0, omega_B]
q_next = normalize(q + q_dot*dt)
```

Từ identity, yaw rate=1 rad/s trong dt=4 ms cho q chưa normalize≈(1,0,0,0.002), yaw≈0,004 rad=0,229°. Đây là bước Euler integration nhỏ. q không hữu hạn hoặc normalize thất bại là fatal attitude fault. Các hàm qnormal/qmatrix/qmul/attitude_step kiểm math, chưa xử lý clock/deadline.

### Hiệu chỉnh bằng hướng trọng lực

Gyro nhanh nhưng bias tích dần; accelerometer giúp biết hướng đứng khi gia tốc động không chi phối. `g_pred_B=R^T*[0,0,1]`, `a_unit=a_B/norm(a_B)`:

```text
epsilon = cross(a_unit, g_pred_B)
omega_fused = omega_corrected + k_att*w_acc*epsilon
q_next = normalize(q + 0.5*(q ⊗ [0,omega_fused])*dt)
```

k_att [1/s], w_acc∈[0,1], epsilon vô thứ nguyên. Nếu estimated roll=+0,10 rad nhưng thật phẳng, epsilon_x≈−0,10; k_att=2/s sửa p≈−0,20 rad/s về level. Đảo cross thì estimate chạy xa level.

Giảm w_acc khi clip/norm/rung/maneuver không phù hợp. Norm≈g chưa chứng minh không có gia tốc ngang; correction quá nhanh có thể coi gia tốc thrust là nghiêng. Chọn k_att/gates từ fixture có góc tham chiếu và noise/lag, không gán gain Madgwick cũ sang thuật toán mới. Gravity chưa cung cấp yaw tuyệt đối hoặc cho phép học gyroZ khi bay.

**Thực hành 8.1 — quaternion và frame ARM.** Đầu vào: host selfcheck; board không cánh/fixture có góc tham chiếu khi triển khai.

1. Chạy selfcheck; kiểm SO3, dấu correction, ARM yaw.
2. Quay fixture ±roll/pitch/yaw biết trước; so q→Euler, gyro và correction khi về level.
3. Boot ở heading 60°, ARM: lưu psi_arm và áp `q_WB=q_z(−psi_arm)⊗q_EB` cho snapshot **và toàn history** cùng phiên.
4. Heading_W tại ARM≈0, roll/pitch/ct và gyro_B không đổi. ARM phiên mới tạo frame/session/origin mới.

Đạt khi phép quay proper, correction đúng và mọi vector cùng W. Sai nếu chỉ scalar yaw=0 mà q còn 60°. Dừng output, sửa transform/history trước navigation.

## 8.2. Height: observer tại CG, mục tiêu tại điểm đáy

Mô hình thrust tác dụng tại CG; observer lưu z_CG/vz_CG. Điểm đáy còn chuyển động do quay, nên phải đổi cả height và velocity.

![Các mốc cao](../figures/08_height_geometry.svg)

*Hình 8.1. Sensor aligned trên sàn ngang. Range, height sensor, CG và đáy khác nhau; lever arm được quay bằng R_WB.*

Beam body-down, `ct=R[2,2]=cos(phi)*cos(theta)`; range/r_sensor_B/r_bottom_B [m], lever arms từ CG:

```text
h_sensor = range_m*ct
z_CG_measure = h_sensor - (R_WB*r_sensor_B)_z
h_bottom = z_CG + (R_WB*r_bottom_B)_z
v_rot_bottom = (R_WB*(omega_B cross r_bottom_B))_z
vz_bottom = vz_CG + v_rot_bottom
```

**Ví dụ geometry:** sensor z=−0,03 m, bottom z=−0,15 m, range=1,02 m. Phẳng: z_CG=1,05 m, h_bottom=0,90 m. Pitch 10°: h_sensor≈1,00450 m, z_CG≈1,03405 m, bottom≈0,88633 m. Case aligned đúng là `(range−0.12)*ct`, không chiếu rồi trừ 0,12. Các offset chỉ minh họa, phải đo airframe.

Pitch rate=+0,4 rad/s tại pitch 10° cho v_rot_bottom=`0.15*0.4*sin(10°)`≈+0,01042 m/s. CG đứng yên nhưng đáy đang lên. Inner dùng `vz_CG_sp=vz_bottom_sp−v_rot_bottom`; baseline chưa thêm angular-acceleration feedforward, sai số còn lại xử lý bằng phản hồi trong envelope nhỏ. Không lấy đạo hàm height rồi bù lever arm hai lần.

Beam khác body-down: `h_sensor=−range*e_z^T*R*b_B`, rồi trừ sensor lever arm. Sàn baseline ngang; tia gặp vật khác/tilt ngoài envelope/extrinsics sai phải reject và sửa geometry.

### Alpha-beta: đo vị trí, suy vận tốc

Dự đoán theo vận tốc vừa biết, rồi dùng residual sửa một phần vị trí và một phần vận tốc; tránh đạo hàm raw range khuếch đại noise. Mẫu mới có dt_m=t_sample−t_h>0, h_measure=z_CG_measure:

```text
h_pred = h + vz*dt_m
residual = h_measure - h_pred
lambda = exp(-omega_z*dt_m)
alpha = 1-lambda²
beta = (1-lambda)²
h_next = h_pred + alpha*residual
vz_next = vz + (beta/dt_m)*residual
```

h [m], vz [m/s], omega_z [1/s], alpha/beta vô thứ nguyên. Với dt cố định, hai cực sai số đều lambda; omega_z lớn sửa nhanh hơn nhưng theo noise mạnh hơn. Chọn từ noise tĩnh/lag chuyển động; đây là observer vận tốc hằng, chưa là Kalman tối ưu.

Ví dụ h=1,000 m, vz=0, dt=20 ms, h_measure=1,010 m, omega_z=8/s: lambda≈0,852144, alpha≈0,273851, beta≈0,0218615, residual=0,010 m. H_next≈1,002739 m, vz_next≈0,010931 m/s. dt đổi thì tính lại coefficients, không chỉ đổi một mẫu số.

Mẫu lặp (dt=0)/muộn bị loại; gap vượt budget làm invalid, cần reacquire/reinitialize rõ và blend output. Prediction `h_now=h+vz*age` chỉ đọc trong coast limit, không tiến t_h. Thiếu history bracket thì reject. Gate residual phải tính động lực thật, không loại mọi chuyển động để giữ estimate đẹp.

### Range chính và baro dự phòng cùng datum

Range tốt cập nhật observer tại CG; BMP chỉ align/monitor, chưa correction độc lập lần hai. Mất range: coast ngắn, aligned baro đủ confidence mới LAND tạm với offset frozen. Range recover có confirm/state-output blend. TAKEOFF_TRANSFER preload controller, giữ q/z/vz; không reset velocity của observer còn valid lúc rời sàn/đổi nguồn.

**Thực hành 8.2 — observer/đổi nguồn.** Đầu vào: host code, replay time/status/noise; bệ/thước khi triển khai, output stop.

1. Dùng `AlphaBeta(8., .10)`, initialize 1 m tại 0 s, update 1,01 m tại 0,02 s; so số trên.
2. Duplicate 0,02 s/late 0,01 s không đổi h/v/t; gap 0,50 s làm invalid.
3. Fixture log raw z_measure/residual/h/v/dt/source cùng reference; chọn bandwidth từ noise/lag trước height PID.
4. Replay range loss/baro good/recover; offset frozen, WHY/confirm/blend đúng, vz không reset ở transfer.

Đạt khi toán/time/gap đúng, source đổi êm trong budget. Sai nếu cached range correction mỗi control tick hoặc v spike khi đổi datum. Dừng replay/output; sửa timestamp/datum/filter trước chương 10.

## 8.3. Flow: từ ảnh tới vận tốc CG

Chuỗi: bias/trục raw → bù quay → scale bằng **h_sensor cùng khung tin** → bù lever arm → gates/LPF → quay vào W.

```text
u = S_flow*(raw_flow-raw_bias)*0.01/1.0m        [1/s]
u_trans = u-K_rot*omega_B                     [1/s]
v_sensor_B_xy = h_sensor_sample*u_trans       [m/s]
v_CG_B_xy = v_sensor_B_xy-(omega_B×r_sensor_B)_xy
v_W_xy = Rz(psi_W)*v_CG_B_xy                  [m/s]
```

S_flow 2×2 đổi trục/scale; K_rot 2×3 sao cho K_rot*omega là optical rate [1/s], rad vô thứ nguyên. Đo calibration; rates/q từ history tại thời điểm mẫu, chưa dùng gyro hiện tại lúc đọc hết UART. Module đã chứng minh bù quay thì K_rot=0 tránh bù hai lần; lever arm vẫn phải đổi sensor→CG.

**Ví dụ synthetic:** S=identity, bias=0, h_sensor=1,02 m; omega=(0;0,4;0) rad/s, r_sensor=(0;0;−0,03) m; K_rot dòng x=(0;0,5;0), dòng y=0. CG đi trước 0,30 m/s; sensor lever velocity x=−0,012 nên sensor translation=0,288 m/s. Optical translation=0,282353/s, rotation=0,20/s; raw_x≈48,2353 cm/s@1 m.

Tính lại: raw→u=0,482353/s; trừ quay→0,282353/s; nhân height→0,288 m/s; trừ lever −0,012→CG=0,300 m/s. Yaw_W=90° đưa body forward thành world-left: v_W≈(0;0,300) m/s. Scale bằng bottom 0,90 m sẽ cho CG≈0,266118 m/s, thiếu khoảng 11,3%. Không copy K minh họa vào config.

Model 2D gần phẳng bỏ ghép chuyển động đứng/phối cảnh; đo sai số tilt×vz/yaw drift trong envelope. Tilt tổng ban đầu 5° là đề xuất. Nếu model chưa đạt thì sửa projection hoặc thêm anchor, chưa tăng gain che sai số.

LPF sau velocity SI đã bù dùng `alpha_v=1−exp(−dt/tau_v)` theo sample mới. `flow_velocity` chỉ làm math transformation; gates/LPF/history/parser production cần triển khai riêng.

## 8.4. Odometry: cộng một lần và công khai phần chưa quan sát

ARM lưu W và p=(0,0) một lần. Trên sàn không tích noise; liftoff mở odometry, khởi tạo timestamp/velocity đủ điều kiện, không nối qua interval ground chưa quan sát. Origin giả định không trượt trước liftoff; muốn đo trượt cần mốc ngoài. Vào hold không reset p.

Hai mẫu mới hợp lệ:

```text
p_next = p + 0.5*(v_prev+v_new)*dt_flow      [m]
```

v_prev=(0,10;0), v_new=(0,14;0) m/s, dt=10 ms cho Δp=(0,0012;0) m. Seq/time lặp không cộng thêm. Gap vượt integration_gap_max: không nối thẳng hai đầu; đặt xy_estimate_ok=false và LAND/policy. Flow fresh trở lại chưa lấy lại displacement đã mất.

Không clamp p hoặc reset p_sp để làm error nhỏ. Giữ target theo origin; estimate relative chưa là geofence độc lập.

### Noise, drift hệ thống và thời lượng local

Bias velocity 0,005 m/s trong 30 s tạo khoảng 0,15 m drift. Cận chẩn đoán đơn giản:

```text
sigma_p² += sigma_v²*dt²
B_p += b_v_bound*dt
yaw_bias_bound ≈ b_gyro_z_bound*elapsed
```

sigma_p² [m²], sigma_v² [m²/s²], B_p [m]. LPF làm noise tương quan; bias/scale chưa độc lập, nên đây chưa là covariance EKF tối ưu. Ví dụ noise độc lập sigma_v=0,02 m/s, dt=0,01 s trong 3000 mẫu cho sigma_p≈0,01095 m; bias bound=0,003 m/s lại cho B_p=0,09 m. Chưa đo bias bound thì báo unknown, chưa nghiệm thu chặt.

LOCAL_HOLD chỉ trong duration/budget đã đo. Anchor cần pose phòng x/y/yaw, T_WA, marker→CG, timestamps/covariance và correction history/quaternion theo chương 11. Magnetometer chưa tạo x/y reference; host chưa có anchored estimator.

**Thực hành 8.3 — odometry/outage.** Đầu vào: host tests; fixture/thước/video độc lập khi triển khai; output stop.

1. v=0,3 m/s tại 1,00/1,02 s cho Δp=0,006 m; duplicate không cộng.
2. Mẫu 1,50 s với gap limit 0,10 s minh họa: giữ p để chẩn đoán nhưng invalid; mẫu 1,51 s không tự phục hồi p.
3. Đi-về nhiều height/rates/ánh sáng; so p với thước/video, đo bias/scale/drift budget.
4. Replay outage/queue overflow khi đang dịch; WHY/bounds/XYoff/LAND rõ.

Đạt khi tích mẫu duy nhất/gap đúng và dự báo được duration local. Sai nếu hold trên p invalid, reset/clamp để pass. Dừng output; sửa time/quality/model hoặc thêm anchor trước đòi hold lâu.

## 8.5. Theo dõi một snapshot

MTF tại 2,000 s có range/flow valid: lấy q/rates history cùng lúc, cập nhật t_h và t_xy riêng. BMP 2,005 s chỉ alignment khi range primary. Control 2,012 s đọc prediction z với age=12 ms; measurement timelines vẫn 2,000 s. Rate dùng gyro mới từ IMU ngay, chưa bắt IMU đợi nav.

Snapshot giữ q/rates, z_CG/vz_CG, h_bottom/vz_bottom, p/v_W, source/ages/bounds/data_ok/eligibility/WHY. Flow khỏe nhưng ground/height chưa eligible thì XY tắt, loss timer không tăng. Kiểm validity lẫn khả năng chấp hành; không bỏ metadata khi đọc một số height.

## 8.6. Tự kiểm tra và đáp án

1. Nhân body-rate phía nào? **q⊗[0,omega_B] cho body→world; đổi convention phải đổi toàn contract.**
2. ARM yaw_E=60°, chỉ psi=0 đủ? **Chưa; left-transform q/R và history cùng phiên.**
3. Sensor cao hơn đáy 0,12 m, range=1,02 m, phẳng: bottom? **0,90 m; z_CG còn tùy lever arm sensor.**
4. Vì sao velocity observer tại CG? **Thrust model tại CG; đáy thêm vận tốc quay, phải đổi setpoint trước inner PI.**
5. Duplicate update? **Không; dt≤0 không sửa h/v/t.**
6. Bias 0,004 m/s trong 25 s? **Khoảng 0,10 m drift dù noise ngẫu nhiên nhỏ.**
7. Flow trở lại sau gap 0,5 s khôi phục p? **Không; displacement mất quan sát, XY invalid cần disarmed/anchor reacquire.**
