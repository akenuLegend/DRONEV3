# Chương 10. Giữ khoảng hở đáy 80–100 cm

Giữ cao độ cần đo đúng điểm đáy, biết vận tốc đứng và đổi yêu cầu gia tốc thành lực đẩy mà motor có thể tạo ra. Cùng một xung PWM có thể cho lực khác khi điện áp pin giảm; khi drone nghiêng, phần lực hướng lên cũng giảm. Vì vậy hãy kiểm hình học, bộ quan sát và mô hình lực đẩy trước khi chỉnh hệ số điều khiển.

Trước ARM, chọn giá trị đặt trong 0,80–1,00 m; bài tích hợp dùng 0,90 m. Đây là miền mục tiêu, không phải dung sai. Tiêu chí nghiệm thu đề xuất cho đoạn đã ổn định 30 s là RMS sai số cao độ ≤0,05 m và p95 sai số tuyệt đối ≤0,10 m, đo bằng tham chiếu độc lập. Thời gian thử thực tế còn phải nằm trong ngân sách độ trôi ở chương 11.

## 10.1. Nội bộ đúng 0,90 m nhưng đáy thấp 8 cm

Nếu vòng kín so khoảng cách thô với 0,90 m, cảm biến cao hơn đáy 8 cm sẽ khiến đáy chỉ ở 0,82 m. Tăng P vẫn không sửa được vì sai số mà bộ điều khiển nhìn thấy bằng 0. Cần sửa mốc đo trước.

Với sàn ngang và tia cảm biến theo −z_B, dùng tư thế và vận tốc quay tại cùng thời điểm đo hiệu dụng để tính:

```text
ct = R_WB[2,2] = cos(phi)*cos(theta)
h_sensor = range_m*ct
z_CG_measure = h_sensor − e_z^T*R_WB*r_sensor_B
h_bottom = z_CG + e_z^T*R_WB*r_bottom_B
v_rot_bottom = e_z^T*R_WB*(omega_B cross r_bottom_B)
vz_bottom = vz_CG + v_rot_bottom
```

Các khoảng cách và vector r dùng mét; vận tốc quay dùng rad/s, vận tốc tịnh tiến dùng m/s; e_z=(0,0,1). Trong FLU, r_sensor_B đi từ CG tới gốc quang học của cảm biến, r_bottom_B đi từ CG tới điểm đáy. Nếu hướng tia lệch so với thân, dùng công thức vector tổng quát ở chương 8 §8.2. Lấy giá trị 0 khi đặt trên sàn không tự xác định được các khoảng lệch này.

**Thực hành 10.1 — hình học và bộ quan sát G4.** Chuẩn bị giá thử không cánh, thước đứng hoặc video đồng bộ và sàn phẳng. Log cần khoảng cách thô, trạng thái/số thứ tự mẫu, t_sample/receive, q/rates tại thời điểm đo, các vector lệch và h_bottom từ tham chiếu. Ví dụ tổng hợp dùng r_sensor_z=−0,02 m, r_bottom_z=−0,10 m: range 0,98 m → z_CG 1,00 m → khoảng hở đáy 0,90 m.

1. Đánh dấu điểm đáy, đo h_bottom_ground và các vector lệch từ CG. Giữ ba độ cao trong miền hoạt động, so thước với khoảng cách thô và khoảng hở đáy đã đổi.
2. Sai số gần hằng theo độ cao gợi ý lỗi khoảng lệch hoặc mốc tham chiếu; sai theo tỉ lệ gợi ý lỗi đơn vị hoặc hệ số tỷ lệ. Giữ độ cao rồi nghiêng nhỏ để kiểm hướng tia và phép chiếu cosine. Sửa hiệu chuẩn/hình học, giữ PID.
3. Khi hình học đúng, di chuyển giá thử với tham chiếu đồng bộ. Phát lại **cùng dữ liệu thô** qua vài băng thông bộ quan sát; giữ điều kiện nhận mẫu và thời gian mẫu cố định. So nhiễu đứng yên, sai số khi chuyển động và độ trễ, không chỉ độ mượt.
4. Thử mẫu lặp, mẫu mất và mẫu đến muộn; mỗi phép đo chỉ cập nhật một lần. Khoảng mất mẫu vượt giới hạn cấu hình phải dẫn tới đánh giá sức khỏe và quy trình nhận lại dữ liệu; không cắt dt thành một khoảng ngắn giả.
5. Kiểm ở độ cao/góc chưa dùng để chỉnh. Nếu sai số lệch còn đổi theo góc, hoặc tuổi mẫu/dữ liệu tồn đọng chưa rõ, dừng G4 và giữ vòng cao độ tự động tắt. Hoàn tác thay đổi bộ lọc; sửa cách lắp, driver hoặc ghép thời gian trước.

Bộ quan sát alpha-beta lưu z/vz tại CG:

```text
dt_m = t_sample_new − t_h
prediction = z_CG + vz_CG*dt_m
residual = z_CG_measure − prediction
lambda = exp(−omega_z*dt_m)
alpha = 1 − lambda²; beta = (1 − lambda)²
z_CG = prediction + alpha*residual
vz_CG = vz_CG + beta/dt_m*residual
```

omega_z [1/s], alpha/beta vô thứ nguyên. Ví dụ z=1,000 m, vz=0,020 m/s, dt=0,010 s, phép đo=1,0102 m, omega_z=10 1/s: dự đoán=1,0002 m, phần dư=0,0100 m, alpha≈0,18127, beta≈0,009056; sau cập nhật z≈1,002013 m, vz≈0,029056 m/s. Tăng băng thông làm giảm trễ nhưng truyền thêm nhiễu. Điều kiện kiểm phần dư không được liên tục loại chuyển động có gia tốc thật chỉ vì nó khác mô hình vận tốc không đổi.

![Kiểm mốc đáy, bộ quan sát và lực đẩy](../figures/10_tuning_height_thrust.svg)

*Hình 10.1. MINH HỌA — dữ liệu giá thử tổng hợp. A: sửa hình học xóa sai lệch 8 cm. B: cùng dữ liệu thô qua hai omega_z, tham chiếu làm rõ độ trễ. C–D: khớp lực đẩy tại đúng điện áp thay đổi cả lệnh hover và độ dốc. Các đường không chứng minh hệ số điều khiển hoặc mô hình khung thật đã được kiểm khi bay.*

Trong [tuning_height.csv](../examples/tuning_height.csv), tham chiếu giữ 0,90 m tới 1 s rồi dao động ±0,04 m tại 0,7 Hz; nhiễu thô là 0,003·sin(2π·17t) m, dt=0,01 s. Dùng raw range làm khoảng hở đáy cho sai số trung bình 0,080 m; sau sửa hình học, sai số trung bình của phép đo thô gần 0. Phát lại toàn 0–7 s với omega_z 4 và 20 cho RMS sai số lần lượt khoảng 0,013453/0,001263 m. Đây là so sánh trên cùng tín hiệu tổng hợp, chưa chọn băng thông cho drone; dữ liệu thật còn cần kiểm nhiễu đứng yên, độ không chắc và sai số đồng bộ.

**Sửa ở đâu:** hình học trong calibration/manifest, thời điểm đo trong mtf_driver, omega và điều kiện nhận mẫu trong navigation. Các trường mẫu tương ứng là r_sensor_B_m, r_bottom_B_m, observer_omega_z_s_inv và latency_clock_map_and_uncertainty. Chỉ giữ thay đổi sau khi phép kiểm độc lập ở nhiều độ cao/góc đạt; không chép số minh họa vào cấu hình.

## 10.2. Từ độ cao tới vận tốc rồi gia tốc

Vòng cao độ P yêu cầu tốc độ lên/xuống; vòng vận tốc PI yêu cầu gia tốc CG. Giới hạn giá trị và tốc độ đổi giúp quỹ đạo đặt nằm trong khả năng chấp hành.

```text
vz_bottom_sp_raw = K_pos_z*(h_bottom_sp − h_bottom)
vz_bottom_sp = asymmetric_limit_and_slew(vz_bottom_sp_raw)
vz_CG_sp = vz_bottom_sp − v_rot_bottom
e_v = vz_CG_sp − vz_CG
az_raw = K_vp*e_v + I_a + az_feedforward
```

K_pos_z/K_vp [1/s], Ki của vòng vận tốc [1/s²], I/az [m/s²]. Tốc độ lên/xuống có giới hạn riêng; giới hạn đổi vận tốc bằng acceleration limit×dt_outer. Ví dụ minh họa: mục tiêu đáy 0,90 m, đo được 0,84 m, K_pos=1,5 1/s → vz_bottom_sp=0,09 m/s. v_rot_bottom=0,01 m/s → vz_CG_sp=0,08 m/s; vz_CG=0,02 m/s, K_vp=2 1/s và I=0,02 m/s² → az_raw=0,14 m/s². Đây là bài tính, không phải bộ hệ số ban đầu.

**Hệ số đầu tiên đến từ đâu?** Sau hiệu chuẩn lực đẩy và đo đáp ứng thực, nếu gần hover, gia tốc thật bám yêu cầu với hệ số gần 1, có thể dùng mô hình lý tưởng vdot≈az_request. Với vòng vận tốc chỉ P, vdot=K_vp·(v_sp−v), nên hằng số thời gian dự kiến tau_v≈1/K_vp. Quan hệ này tạo **hệ số dự kiến để kiểm trên máy tính** từ tau_target bạn chọn theo đáp ứng, độ trễ, bộ lọc và PWM đã đo. Phát lại cả độ trễ L và độ không chắc, rồi thử trên giá có giới hạn và đường dừng đã xác minh. Mô hình lý tưởng chưa gồm trễ motor, lực cản, nhiễu và các giới hạn; hệ cơ điện không gần mô hình này thì phải khớp mô hình riêng. Tần số chạy danh định 250/50 Hz không phải băng thông đã đo.

Khi vòng vận tốc đã nhanh và ổn trong miền thử, hdot≈K_pos_z·(h_sp−h), nên tau_h≈1/K_pos_z gợi ý hệ số cho vòng cao độ chậm hơn. Hướng dẫn tách băng thông 3–5 lần trong DESIGN hỗ trợ chọn vùng thử, không bảo đảm ổn định. Một bước đổi P vận tốc làm yêu cầu gia tốc đổi Δaz=ΔK_vp·e_v; dùng miền sai số đã đo để kiểm giới hạn, dự trữ và tốc độ đổi trước thử. Không suy bộ hệ số bay chỉ từ khối lượng hoặc số ví dụ.

**Thực hành 10.2 — vận tốc trước, cao độ sau G8.** Cần G4/G6/G7 đạt, tư thế được điều khiển tốt, XY tắt, tham chiếu cao độ đồng bộ, miền thử và đường dừng rõ.

1. Kiểm dấu bằng phát lại, sau đó thử hệ số P dự kiến với v_sp nhỏ có giới hạn. So vz tham chiếu/ước lượng, az_raw, c_eff và phần dư.
2. Chỉ thêm I khi bám lệnh, độ trễ và dự trữ đã tốt nhưng còn sai lệch lúc ổn định. Thiếu lực hoặc sụt áp kéo dài cần quay lại kiểm hệ cơ điện, không tăng Ki.
3. Vòng vận tốc đã kiểm thì bật P cao độ; tăng dần giá trị đặt từ độ cao hiện tại, mở rộng miền thử theo từng mốc tới 0,80–1,00 m.
4. Mỗi lượt chỉ đổi một nhóm. Nếu tham chiếu dao động/vượt miền thử, nguồn đo/điện áp xấu hoặc đầu ra cuối thiếu kéo dài, dừng theo chính sách và hoàn tác. Dữ liệu chỉ ra độ trễ thì quay G4; tư thế/dự trữ thì quay G7. Lặp cấu hình gốc để xác nhận trước bước tiếp.

## 10.3. Đo c_hover và k_c từ giá đo lực đẩy

Phần bù biết trước (feedforward) tạo lực nền để PI chỉ sửa phần nhỏ. c_hover(V) là lệnh lực đẩy chung hiệu dụng cân mg khi gần phẳng tại điện áp đã đo. k_c=dc/daz_CG [µs/(m/s²)] là độ dốc cục bộ quanh hover.

**Thực hành 10.3 — giá đo lực đẩy G7.** Chuẩn bị giá có bảo vệ và gá đúng tải, đúng motor/ESC/cánh, cân toàn bộ khối lượng, logger lực/dòng/điện áp và đường dừng đã kiểm. Số dưới là **tổng lực bốn motor** tại cùng lệnh chung, không phải lực một motor. Nếu đo riêng, cộng bốn đường cong tại cùng xung/điện áp và tính cả độ không chắc, sai khác motor. Không nhân bốn lực của một motor bất kỳ rồi coi là khung thật đã xác minh. Cân trả kgf phải đổi T_N=9,80665·T_kgf; số gram trên cân chưa tự là N.

1. Ghi cánh/khối lượng/Vbat/nhiệt độ, đo điểm 0 và hệ số tỷ lệ của phép đo lực. Đo ít nhất ba điểm gần mg ở điện áp cố định; lấy cả chiều tăng/giảm sau khi đã ổn định. Không khớp độ dốc từ giai đoạn motor đang tăng tốc.
2. Khớp T_total=slope·c+intercept [N]. Hover nằm **trong** khoảng đo thì c_hover=(m·g−intercept)/slope, k_c=m/slope. Độ dốc/điện áp/lực không đáng tin thì dừng; không ngoại suy hover ngoài các điểm đo.
3. Lặp tại các điện áp cần dùng. Ghi độ không chắc, chênh lệch khi tăng/giảm lệnh, dòng/nhiệt/dự trữ và khoảng đo. Mô hình phi tuyến rõ thì thu hẹp khoảng hoặc xem lại cách đổi lệnh thành lực.
4. Đưa đường cong đã đo vào board_config/manifest và phép đổi lệnh lực chung trong controllers; giữ vòng rate, bộ quan sát và các hệ số ở lượt này. Đổi cánh/khối lượng/nguồn phải đánh giá lại.
5. Kiểm điểm lực chưa dùng để khớp, rồi kiểm trạng thái ổn định bằng tham chiếu sau các mốc thử. Giá rung, điện áp sụt, dòng hoặc nhiệt vượt định mức thì dừng/ngắt và quay nguồn/cơ khí. Khớp sai thì hoàn tác đường cong, không tăng I để bù.

| Dataset tổng hợp, m=0,60 kg | c [µs] | T_total [N] | Kết quả fit |
|---|---|---|---|
| Vbat 11,4 V | 1440 / 1450 / 1460 | 5,586 / 5,886 / 6,186 | slope=0,030 N/µs; c_hover=1450 µs; k_c=20 |
| Vbat 10,8 V | 1452 / 1462 / 1472 | 5,616 / 5,886 / 6,156 | slope=0,027 N/µs; c_hover=1462 µs; k_c≈22,22 |

Dùng g=9,81 m/s² cho bài: mg=5,886 N. Ở 11,4 V, ΔT=0,60 N khi Δc=20 µs, nên k_c=0,60/0,030=20 µs/(m/s²). Khung phẳng, az_request=0,14 m/s² → c_raw=1452,8 µs. Cùng yêu cầu tại 10,8 V cho 1465,11 µs. Các số tổng hợp nằm trong [tuning_thrust.csv](../examples/tuning_thrust.csv); không phải số đo motor của bạn.

```text
c_raw = c_hover + k_c*((g+az_request)/ct − g)
az_feedback = ct*(g+(c_eff−c_hover)/k_c) − g
```

Bù lực khi nghiêng chỉ dùng lúc đã rời sàn, ct đủ lớn và góc/gia tốc trong giới hạn; không chia toàn xung 1000–2000 theo cos. az_feedback là **gia tốc suy từ lệnh cuối theo mô hình**, không phải gia tốc đo thật. Cấu hình mẫu cần số đo ở c_hover_vs_voltage_us, k_c_us_per_m_s2 và thrust_current_thermal_headroom; phép khớp trên máy tính chưa xác minh độ trễ động của motor.

## 10.4. Chống tích phân quá mức, chuyển chế độ và mất nguồn đo

Vòng đứng lấy c_eff bằng phép suy ngược **đầu ra cuối** sau phân bổ, giới hạn và giới hạn tốc độ đổi. Phần dư gia tốc được cộng với đúng đơn vị:

```text
residual_integral = sum((az_feedback−az_raw_held)*dt_rate)    [m/s]
I_a_next = clip(I_a + K_vi*e_v*dt_outer + K_aw*residual_integral, ±Imax)
```

K_aw [1/s], I [m/s²]. Vòng ngoài đọc và xóa tổng phần dư đúng một lần. Khi mất quyền chấp hành, chặn tích phân sai số theo chính sách; nhánh tính ngược vẫn có thể tháo I. Ví dụ az_raw=0,30 m/s², gia tốc suy được=0,10 m/s² trong 20 ms: residual_integral=−0,004 m/s; K_aw=4 1/s cho ΔI=−0,016 m/s². Không nhân dt_outer ở từng nhịp vòng trong.

![Vòng đứng](../figures/10_height_loop.svg)

*Hình 10.2. Bộ quan sát làm việc tại CG, vòng cao độ so điểm đáy; giá trị đặt vận tốc chuyển về CG trước PI. Lệnh lực chung cuối trả gia tốc suy đúng đơn vị cho AW.*

Khởi tạo đóng góp I (preload) từ đầu ra hiện tại giúp chuyển chế độ êm:
I_preload=clip(az_from_current_output−K_vp·e_v−az_feedforward, ±Imax).
Ví dụ c_eff=1452 µs, c_hover=1450 µs, k_c=20 µs/(m/s²), ct=1 → az_current=0,10 m/s²; K_vp=2 1/s, e_v=0,03 m/s → I_preload=0,04 m/s². Mô hình hệ cơ điện và điện áp phải hợp lệ; vẫn giữ giới hạn và chuyển dần quyền điều khiển.

**Phép kiểm đối chiếu G6/G11:** dùng bài phát lại/thử không cánh đầy đủ ở [chương 9](09_dieu_khien_motor_modes.md), với trạng thái/chế độ/WHY, nguồn đo/độ tin cậy/tuổi mẫu, yêu cầu/đầu ra cuối và sự kiện. Kiểm thêm vòng đứng: rời sàn vẫn giữ q/z/vz; preload và tăng dần lệnh; phần lực mất do phân bổ/tốc độ đổi được phản hồi bằng đơn vị gia tốc. Các điều kiện chung phải giữ là sức khỏe dữ liệu khác quyền sử dụng, origin lưu một lần, LAND lặp không khởi động lại, mỗi motor chỉ giảm sau touchdown và KILL đi qua đường riêng, bỏ giới hạn đổi thông thường. Sai thì chặn bài có lực, sửa modes/safety hoặc allocator/output; mã host không thay máy trạng thái đầy đủ trên firmware.

| Nguồn đo/lỗi thử riêng | Hành vi phải xác nhận |
|---|---|
| Range tốt, BMP xấu | Tiếp tục dùng range theo chính sách; không bỏ range tốt |
| Mất range, baro đã căn mốc đủ tin cậy | Giữ cố định khoảng bù, tắt XY, LAND tạm; không tiếp nhiệm vụ |
| Mất range, baro trước đó không đồng thuận | Mẫu baro mới chưa đủ chứng minh nguồn dự phòng dùng được |
| Mất cả hai nguồn cao độ | Dự đoán ngắn/hạ không có phép đo chỉ trong giới hạn đã kiểm |
| Mất IMU/giá trị không hữu hạn | Dừng ngay và chốt lỗi; mất tư thế không phải LAND có kiểm soát |
| Range trở lại | Xác nhận rồi chuyển dần; không nhảy lệnh hoặc đặt lại origin tùy tiện |

Giới hạn tuổi mẫu và thời gian chờ đề xuất trong DESIGN phải được đo khi hệ thống chịu đầy đủ tải trước khi chọn cấu hình thật. Baro đã căn mốc không là tham chiếu độc lập; mất range cũng mất hình học để đổi flow thành vận tốc. Dừng thử tự động nếu chính sách mất dữ liệu chưa kiểm. Thử lỗi có lực chỉ sau phát lại/thử bàn và trong miền đã xác minh.

## 10.5. Tự kiểm tra

1. Cảm biến cao hơn điểm đáy 8 cm, range 0,90 m khi phẳng thì khoảng hở đáy bao nhiêu? **0,82 m; sửa hình học, không tăng P.**
2. Độ dốc 0,025 N/µs, khối lượng 0,50 kg cho k_c? **20 µs/(m/s²), cục bộ tại điện áp/khoảng đo.**
3. Rời sàn có đặt vz=0? **Không; giữ bộ quan sát, khởi tạo thời gian odometry rồi preload/chuyển dần lệnh.**
4. Bộ quan sát càng mượt càng tốt? **Phải so cả nhiễu thô và độ trễ so với tham chiếu chuyển động.**
5. K_vp=1/tau có cấp hệ số bay không? **Chỉ tạo hệ số dự kiến trên mô hình lý tưởng đã đối chiếu hệ cơ điện; còn cần kiểm độ trễ/độ không chắc và giá thử.**

Theo [DESIGN.md](../DESIGN.md) §4–6, §8–10. [Công cụ trên máy tính](../examples/tuning_workbench.py) dùng CSV đã giải mã/đồng bộ; cách chạy với dữ liệu của bạn ở chương 12.
