# Chương 3. Phản hồi, PID và giới hạn của lệnh điều khiển

Hở vòng gửi lệnh dự tính; vòng kín đo kết quả rồi sửa lệnh. Khi pin, tải hoặc gió thay đổi, phản hồi giúp giảm sai lệch. Nhưng phản hồi sai dấu hoặc quá trễ có thể làm chuyển động tệ hơn. Học cơ chế trước khi đổi hệ số điều khiển (gain).

## 3.1. Sai số và phản hồi âm

Giá trị đặt (setpoint) là mục tiêu; phép đo là giá trị đo/ước lượng. Chọn:

```text
e = x_sp − x
u_P = Kp*e
```

Phản hồi âm nghĩa là lệnh làm sai số giảm; không có nghĩa Kp phải âm. `e` cùng đơn vị x, `u` cùng đơn vị đầu ra, `Kp` có đơn vị u/x. **Ví dụ:** height mục tiêu 0,90 m, đo 0,82 m, `K_pos_z=1,5 1/s` cho vận tốc lên 0,12 m/s. Đầu ra chưa phải PWM. Đổi error thành `height−setpoint` sẽ yêu cầu đi xuống khi đang thấp.

**Thực hành 3.1 — kiểm chiều sửa.** Đầu vào: giấy/phát lại bộ điều khiển, motor vô hiệu.

1. Height thấp/cao hơn target 0,05 m: velocity yêu cầu phải lên/xuống.
2. Drone trước origin 0,10 m: velocity yêu cầu phải về sau.
3. Đang trôi trước nhưng `v_sp=0`: gia tốc về sau, pitch âm/mũi lên gần phẳng.
4. Roll đo lớn hơn giá trị đặt: rate giá trị đặt âm.

Đạt khi lệnh có xu hướng giảm error. Sai nếu dùng hệ số âm hoặc đảo gyro để che ánh xạ. Dừng tích hợp khi dấu chưa đúng; sửa trục/đơn vị trước tuning.

## 3.2. P, I và D qua trực giác và một tick

**P** sửa theo sai số hiện tại. P lớn thường phản ứng nhanh hơn, nhưng cũng dễ vọt/rung khi hệ có trễ. Nếu cần lệnh bền vững chống tải lệch, P có thể phải giữ một sai số khác 0 để tạo lệnh đó.

**I** cộng sai số theo thời gian, tạo phần lệnh bền vững kể cả khi P giảm. Khi motor không làm theo được mà I vẫn cộng, I “ghi nợ” demand lớn; lúc giới hạn hết, drone có thể vượt mục tiêu. **D** chống thay đổi phép đo nhanh, giúp hãm dao động nhưng khuếch đại nhiễu. Nó cần dt và lọc đúng.

Rate PID lưu **đóng góp I vào lệnh**:

```text
e_rate = omega_sp − omega
d_measure = LPF((omega − omega_prev)/dt_rate)
u_raw = Kp*e_rate + I_u − Kd*d_measure
I_u_next = I_u + Ki*e_rate*dt_rate    (chưa có anti-windup)
```

`omega` [rad/s], dt [s], `u_raw/I_u` [µs] là lệnh moment thay thế, chưa phải moment [N·m]. Kp [µs/(rad/s)], Ki [µs/rad], Kd [µs/(rad/s²)]. D trên phép đo tránh xung D do bước giá trị đặt (derivative kick); nhiễu phép đo vẫn tạo xung D.

**Ví dụ minh họa:** sp=0,20, đo=0,10 rad/s; Kp=100, Ki=20, Kd=5 theo đơn vị trên; I=3 µs, đạo hàm đã lọc 0,40 rad/s². P=10 µs, D=−2 µs, tổng=11 µs. dt=0,004 s cho I tăng 0,008 µs. Đây là phép tính học, chưa là hệ số bay.

Đổi input deg/s→rad/s phải đổi hệ số: `Kp_rad=Kp_deg*180/pi`. Ví dụ 1 µs/(deg/s) tương đương 57,30 µs/(rad/s). Ki/Kd cũng đổi theo định nghĩa input/time. Bộ tích lũy legacy `∫error dt` và I contribution không cùng đại lượng (§13.3).

Vòng vận tốc dùng PI với I [m/s²]:

```text
e_v = v_sp − v_measure
a_raw = K_vp*e_v + I_a + a_feedforward
I_a_next = I_a + K_vi*e_v*dt_outer
```

v [m/s], a [m/s²], K_vp [1/s], K_vi [1/s²]. Vòng vị trí chỉ P trong thiết kế cơ sở. Feedforward là phần bù từ quỹ đạo đã giới hạn, không đạo hàm vị trí nhiễu tùy ý.

**Thực hành 3.2 — kiểm tick PID.** Đầu vào: số trên/máy tính tay, không nối ESC.

1. Tính P/I/D và ghi đơn vị: tổng 11 µs, I tăng 0,008 µs.
2. Đổi giá trị đặt nhưng giữ phép đo: P đổi, D phép đo không tự đổi.
3. Measurement tăng 0,004 rad/s trong 4 ms: đạo hàm chưa lọc 1 rad/s². Trong 8 ms: 0,5 rad/s²; error không đổi thì I increment gấp đôi.

Sai nếu I bị nhân Ki hai lần hoặc ms bị dùng như s. Dừng chỉnh hệ số khi đơn vị chưa khớp; kiểm tính toán chưa thay thử đáp ứng.

## 3.3. dt thật và mẫu mới

250 Hz danh định có period 4 ms; 100 Hz có 10 ms. Lịch chạy có dao động thời gian (jitter), driver có thể chờ và chip có thể trả mẫu cũ. Đếm lần gọi hàm chưa chứng minh số phép đo độc lập.

PID dùng dt bộ điều khiển; bộ lọc dùng dt mẫu; odometry dùng thời gian giữa hai flow mẫu mới. Một interval chỉ có một nơi sở hữu tích phân. Không chạy bù nhiều PID bằng cùng mẫu rồi coi là vòng kín nhanh hơn.

**Ví dụ:** chênh rate 0,008 rad/s trong 8 ms cho đạo hàm 1 rad/s². Dùng 4 ms sẽ thành 2 rad/s² và I chỉ cộng nửa thời gian thật. Clamp dt không lấy lại chu kỳ đã mất: log dt/age/hạn xử lý, áp chính sách sức khỏe khi ngoài miền hợp lệ.

Ba mốc cần tách: `t_sample` khi phép đo có hiệu lực, `t_receive` khi nhận, `t_publish` khi công bố. Tuổi mẫu `now−t_sample` tính cả dữ liệu tồn trong hàng đợi; publish mới không làm phép đo mới.

**Thực hành 3.3 — trục thời gian.** Đầu vào: mẫu giả đo 1,000 s, nhận 1,006 s, publish 1,020 s; điều khiển 1,024 s.

1. Tính tuổi vật lý 24 ms, tuổi publication 4 ms.
2. Ngưỡng tuổi mẫu minh họa 15 ms: mẫu đã quá cũ. Chưa kết luận 6 ms đầu chỉ là trễ truyền trên dây khi chưa đo độ trễ bên trong sensor.
3. Phát lại mẫu ID ở nhiều tick; bộ lọc/navigation chỉ correction một lần.

Đạt khi dữ liệu cũ vẫn bị phát hiện dù bản chụp trạng thái mới. Sai nếu age=4 ms được nhận. Dừng automatic hold khi ánh xạ thời gian/age chưa đạt; sửa tồn đọng thay vì nới mốc kiểm tra vô hạn.

## 3.4. Lọc giảm nhiễu nhưng thêm trễ

Bộ lọc thông thấp (low-pass filter, LPF) giảm biến thiên nhanh. EMA/PT1 theo mẫu mới:

```text
alpha = 1 − exp(−dt_sample/tau)
y_new = y_old + alpha*(x_new − y_old)
```

x/y cùng đơn vị; tau [s], alpha vô thứ nguyên. Với bước lý tưởng, một PT1 đạt khoảng 63,2% sau tau, 95% sau 3tau. **Ví dụ:** tau=0,10 s, 100 Hz cho alpha≈0,09516. Lên 200 Hz mà giữ alpha sẽ giảm tau hiệu dụng gần một nửa; tính theo dt giữ hành vi lọc gần ổn định.

Hai PT1 giống nhau nối tiếp có đáp ứng `1−(1+t/tau)*exp(−t/tau)`: sau tau chỉ 26,4%, sau 3tau khoảng 80,1%. Đường mượt hơn nhưng có thể vẫn báo chưa tới khi drone đã đi qua target. Độ trễ L tại tần số f gây pha gần `−2*pi*f*L` rad; 30 ms ở 5 Hz là −54°, chưa tính hệ cơ điện/bộ lọc. Do đó đo nhiễu lẫn độ trễ trước tăng hệ số.

Source hold cũ chồng median/EMA/slope/bộ lọc; thiết kế mới dùng các mốc kiểm tra, median3 tùy chọn, bộ quan sát đứng và một LPF flow sau bù. Chọn từ thô nhiễu/rung và độ trễ; D không được nhận thô nhiễu chỉ để giảm độ trễ.

**Thực hành 3.4 — nhìn trade-off.** Đầu vào: host step 0→1, dt=10 ms; hoặc giá thử/thước đồng bộ, không lực motor.

1. Chạy một EMA tau=0,10 s; ghi đầu ra tại 0,10/0,30/0,50 s.
2. Nối hai EMA, so thời gian đạt 90% và độ mượt.
3. Với log thật, so reference và estimate sau đồng bộ; ghi nhiễu thô, độ trễ và cấu hình.

Đạt khi thấy tăng tau/nối bộ lọc chậm hơn. Sai nếu chỉ chọn đường “đẹp” hoặc dùng variance đã lọc để chứng minh thô sạch. Dừng tuning vòng ngoài khi độ trễ chưa biết hoặc vượt ngân sách.

## 3.5. Vòng nối tầng chia yêu cầu khó thành yêu cầu gần motor

Điều khiển nối tầng (cascade): muốn tới điểm thì chọn velocity; muốn đổi velocity thì chọn acceleration; acceleration ngang chọn góc nghiêng; góc chọn rate; rate chọn chênh motor. Vòng đứng chọn acceleration CG rồi lực đẩy chung (collective).

![Cascade và phản hồi output](../figures/03_cascade_aw.svg)

*Hình 3.1. Nhánh ngang/tư thế và phản hồi lệnh cuối cho AW. Nhánh đứng dùng height→velocity→az→collective trước cùng bộ phân bổ. Phản hồi lệnh chưa thay phép đo vật lý.*

```text
XY: position P → velocity PI → a_xy → angles → angle P → rate PID
Z: bottom height P → bottom velocity sp → CG velocity PI → az_CG → collective
Motor allocator/output → final inverse → residual / anti-windup
```

**Ví dụ:** ở trước origin 0,10 m, K_pos_xy=1/s cho vx_sp=−0,10 m/s. Đang trôi trước 0,05 m/s, K_vp=2/s, I=0 cho ax=−0,30 m/s². Yaw=0, az=0, gần hover: pitch≈ax/g=−1,75°, mũi lên để hãm. Tổng tilt ban đầu 5° là đề xuất; cap mỗi trục 5° vẫn có thể cho tổng lớn hơn 5°.

Vòng trong phải ổn và theo được lệnh trước khi vòng ngoài tăng mạnh. Nhịp 250 Hz chưa phải băng thông đáp ứng 250 Hz. Quy tắc inner nhanh hơn outer khoảng 3–5 lần chỉ là điểm phân tích ban đầu; đo đáp ứng có sensor/PWM/cơ khí. Trình tự tuning ở chương 12.

**Thực hành 3.5 — theo một yêu cầu.** Đầu vào: ví dụ trên/host phát lại, motor vô hiệu.

1. Tính position→velocity→acceleration→pitch và ghi từng đơn vị.
2. Đổi yaw +90°: quay a_W về hướng mũi hiện tại trước đổi góc, không coi x_W luôn là mũi.
3. Áp cap norm velocity/tổng tilt và giới hạn tốc độ đổi; log yêu cầu/được chấp nhận riêng.
4. Nếu rate không theo được angle step, giảm demand hoặc quay lại vòng trong.

Đạt khi mỗi stage có dấu/giới hạn riêng. Sai nếu nhân mét thẳng ra xung mà không biết model. Dừng tích hợp vòng ngoài khi vòng trong chưa đạt.

## 3.6. Bão hòa và chống tích phân bão hòa

Bão hòa (saturation): lệnh vượt giới hạn motor, tilt, velocity hoặc giới hạn tốc độ đổi. Clamp giữ đầu ra trong dải nhưng error vẫn có thể làm I tăng. Chống tích phân bão hòa (anti-windup, AW) dùng phần dư **lệnh thực hiện được − lệnh yêu cầu** để tháo phần I đó:

```text
I_u_next = clip(I_u + (Ki*e_rate + Kaw*(u_eff − u_raw))*dt_rate, ±Imax_u)
I_a_next = clip(I_a + (K_vi*e_v + K_aw*(a_feedback − a_raw))*dt_outer, ±Imax_a)
```

Kaw/K_aw [1/s]; rate I/u [µs], velocity I/a [m/s²]. Đây là back-calculation. Giới hạn I là bảo vệ thêm; phần dư cho biết thiếu bao nhiêu. **Ví dụ:** u_raw=30, u_eff=12 µs, Ki*e=2 µs/s, Kaw=5/s, dt=4 ms cho I đổi −0,352 µs, dù error còn dương.

AW phải đọc đầu ra **sau** phân bổ/làm tròn/giới hạn tốc độ đổi/pha chuyển tiếp. Pulse phần dư phải đổi bằng mô hình lực đẩy trước đưa vào velocity I. Error I thuộc dt vòng ngoài; phần dư giữa hai nhịp tích theo dt_rate và được nhận một lần. Trên sàn I=0. Chi tiết cuối suy ngược, bù lực và AW nhiều nhịp nằm ở §9.3–9.4; chế độ/dừng ở §9.5–9.6.

**Thực hành 3.6 — phát lại saturation.** Đầu vào: bộ điều khiển/bộ phân bổ host, giới hạn minh họa ghi rõ; không nối motor.

1. Giữ error làm u_raw vượt giới hạn, log I/thô/cuối/suy ngược/phần dư.
2. So chỉ chặn giới hạn I với AW; trả giá trị đặt về 0, so demand còn giữ.
3. Thêm giới hạn tốc độ đổi: AW phải nhận cuối sau giới hạn tốc độ đổi. Kiểm tích phần dư qua 20 ms không bị cộng nhiều lần.
4. Phát lại trên sàn/chạm sàn/KILL: I không tăng trên sàn; chạm sàn từng motor chỉ giảm; KILL bỏ qua giới hạn tốc độ đổi.

Đạt khi I phục hồi phù hợp phần dư và thời gian chỉ cộng một lần. Sai nếu dùng yêu cầu làm hiệu dụng hoặc motor tăng sau chạm sàn. Dừng thử có lực khi các bất biến chưa qua; hệ số bài chưa là cấu hình bay.

## 3.7. Tự kiểm tra và đáp án

1. P height ra velocity: Kp đơn vị gì? **1/s.** P rate ra µs: **µs/(rad/s).**
2. D trên phép đo loại mọi nhiễu? **Không; tránh kick giá trị đặt nhưng nhiễu và dt sai vẫn bị khuếch đại.**
3. Sample vừa publish có thể cũ? **Có; age tính từ thời điểm hiệu dụng của mẫu.**
4. Kp cũ 0,8 µs/(deg/s) sang SI? **45,84 µs/(rad/s), nếu cùng định nghĩa bộ điều khiển.**
5. Cap roll/pitch mỗi trục 5° giữ tổng ≤5°? **Không; phải cap tổng hướng lực đẩy.**
6. Output chạm giới hạn mà I vẫn windup vì sao? **I chưa biết đầu ra không làm theo; dùng phần dư cuối đúng đơn vị.**
7. Outer 50 Hz, inner 250 Hz: velocity I cộng 5 lần dt20 ms? **Không; error integral thuộc outer, phần dư inner dùng dt_rate rồi nhận một lần.**

Nguồn: [DESIGN §6–7, §9](../DESIGN.md); legacy đơn vị/bộ lọc/mixer ở [AUDIT §4–5](../AUDIT.md).
