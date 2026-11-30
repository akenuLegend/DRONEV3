# Chương 11. Giữ vị trí ngang và giới hạn trôi

Drone đúng cao độ vẫn có thể trôi. Hãm cần biết vận tốc; quay về cần biết vị trí so với một mốc. MTF đo chuyển động ảnh, kết hợp khoảng cách tới sàn để suy vận tốc. Tích phân tạo vị trí tương đối (odometry), nhưng độ lệch, hệ số tỷ lệ, hướng yaw và khoảng mất mẫu làm nó khác vị trí thật. Chương này xây LOCAL_HOLD trong thời lượng có thể kiểm chứng; giữ theo mốc phòng lâu hơn cần nguồn mốc ngoài (anchor).

## 11.1. Đi 20 cm mà ước lượng chỉ đi 16 cm

Flow thô theo cm/s tại 1 m chưa phải vận tốc CG. Cần đổi đúng trục/hệ số tỷ lệ, dùng độ cao tại cùng mẫu và bù chuyển động quay:

```text
u = S_flow*(raw_flow−raw_bias)*0.01 / 1.0m        [1/s]
u_trans = u − K_rot*omega_B                       [1/s]
v_sensor_B_xy = h_sensor_sample*u_trans           [m/s]
v_CG_B_xy = v_sensor_B_xy − (omega_B cross r_sensor_B)_xy
```

S_flow là ma trận 2×2 gồm dấu đổi trục và hệ số tỷ lệ, vô thứ nguyên. K_rot là ma trận 2×3 có đơn vị 1/rad; omega [rad/s], h_sensor/r [m]. Dùng **độ cao cảm biến của chính mẫu**, không dùng độ cao đáy, giá trị đặt hoặc range EMA bị trễ. Nếu đầu ra đang dùng đã được chứng minh bù quay nội bộ thì K_rot có thể bằng 0 để tránh bù lần hai; repo chưa có bảo đảm ấy. Chưa xác minh bù quay thì chặn LOCAL_HOLD.

**Thực hành 11.1 — dấu, tỷ lệ và bù quay G5.** Chuẩn bị giá thử không cánh, ray/thước hoặc video đồng bộ; ghi điều kiện vân sàn/ánh sáng. Range/q/rates phải cùng thời điểm đo. Log cần flow thô x/y, trạng thái/chất lượng/số thứ tự, h_sensor, thời điểm hiệu dụng, gyro đã hiệu chỉnh, vận tốc tham chiếu tại CG và r_sensor. Gyro phải dùng cùng phép sửa độ lệch với bộ ước lượng tư thế.

1. Giữ cả khung đứng yên: đo độ lệch/nhiễu thô sau ổn định nhiệt; vận tốc tham chiếu và vận tốc quay phải trong dung sai đã đo. Không học chuyển động thật thành mức 0.
2. Tịnh tiến trước và trái, không quay; đo đường/thời gian/độ cao rồi đi-về. Khớp ánh xạ/hệ số tỷ lệ từ hai hướng độc lập, lặp ở nhiều độ cao. Sai theo tỉ lệ quãng đường thì kiểm tỷ lệ/độ cao; sai số sau đi-về tăng theo thời gian thì kiểm độ lệch.
3. Quay quanh gốc quang học để cảm biến không tịnh tiến; khớp K_rot từ vận tốc quay dương/âm trên từng trục. CG có thể chuyển quanh điểm quay, nên tham chiếu phải theo đúng điểm.
4. Quay quanh CG để kiểm cả K_rot và vector lệch cảm biến. Thêm nâng/hạ, nghiêng nhỏ để kiểm sự ghép giữa các chuyển động. Đánh giá bằng lượt **chưa dùng để khớp**, đồng bộ độ trễ trước khi so.
5. Sửa S_flow/K_rot/độ lệch/r_sensor trong calibration và driver/ánh xạ thời gian nếu cần; giữ hệ số XY và vùng chết. Sai tỷ lệ theo độ cao, vận tốc giả do quay, mất/tồn đọng mẫu hoặc mô hình 2D vượt ngân sách sai số thì dừng G5, giữ LOCAL_HOLD tắt. Kiểm lại ở độ cao/hướng/điều kiện chưa dùng để chỉnh.

Hai lượt không quay có r_j=(raw_j−bias)·0,01/1 m và b_j=v_ref_sensor_j/h_sensor, đều [1/s]. Ghép các vector thành cột: R_raw=[r_1 r_2], B_ref=[b_1 b_2], rồi S_flow=B_ref·inverse(R_raw). Hai hướng đồng tuyến không đủ; nhiều lượt dùng bình phương tối thiểu rồi kiểm bằng lượt độc lập, không chỉ nhìn phần dư trên dữ liệu dùng để khớp.

**Ví dụ tổng hợp có thể tính lại:** bias raw=(1,−2). Tại h_sensor=0,80 m, đi trước 0,20 m/s cho raw−bias=(0,20); đi trái 0,20 m/s cho (−25,0). B_ref=[[0.25,0],[0,0.25]], R_raw=[[0,−0.25],[0.20,0]], nên S_flow=[[0,1.25],[−1,0]]. Nếu chỉ đổi trục mà dùng scale=1, vận tốc trước thành 0,16 m/s, thấp 20%. Giữ đều 1 s sẽ ước lượng 0,16 m khi thước đo 0,20 m; tăng P vị trí không sửa đơn vị phép đo.

Đo mỗi cột K_rot bằng quay quanh gốc quang học cố định:
K_rot[:,j]=(u_plus−u_minus)/(omega_j_plus−omega_j_minus).
Ví dụ pitch ±0,4 rad/s cho u_x ±0,20 1/s → K_xq=0,5 1/rad. Đo cả hai thành phần flow cho roll/pitch/yaw, lặp vận tốc quay/độ cao. Ma trận cố định không mô tả được miền hoạt động thì thu hẹp miền hoặc xem lại mô hình.

**Phân biệt điểm quay:** r_sensor=(0.05,0,-0.02) m, pitch +0,4 rad/s cho omega×r=(-0.008,0,-0.020) m/s. Quay quanh gốc quang học: sau bù K_rot, v_sensor_xy≈0 nhưng v_CG_x=+0,008 m/s vì CG chuyển quanh điểm quay. Quay quanh CG: v_sensor_x=−0,008 m/s; phần chuyển động ảnh do quay là u_x=0,5·0,4=0,20 1/s, nên tổng u_x=−0,008/0,80+0,20=0,19 1/s. Trừ K_rot rồi nhân độ cao cho v_sensor_x=−0,008 m/s; trừ phần omega×r → v_CG_x≈0. Không kết luận mọi phép quay tại chỗ đều có vận tốc CG bằng 0.

![Hiệu chuẩn XY và giới hạn độ trôi](../figures/11_tuning_xy.svg)

*Hình 11.1. DỮ LIỆU MÔ PHỎNG. A: trước/sau S_flow trên lượt tịnh tiến chưa dùng để khớp. B: quay quanh CG, bù K_rot và vector lệch xóa vận tốc giả. C: độ lệch giả định 0,010→0,003 m/s kéo dài thời lượng cho phép nhưng vẫn có giới hạn. D: hai đường chồng nhau vì cùng độ lệch/phép đo; đây không là mô phỏng hai PID.*

[tuning_xy.csv](../examples/tuning_xy.csv) tái tạo bias=(1,−2), S_flow=[[0,1.25],[−1,0]], K_rot=[[0,0.5,0],[0.4,0,0]] bằng công cụ của sách. Các lượt tịnh tiến/quay dành riêng để kiểm có sai số gần 0 trong số học; check_static cố ý thêm độ lệch vận tốc 0,003 m/s sau hiệu chuẩn. Phần cứng thật còn nhiễu, độ không chắc và sai khác mô hình; khớp chính xác dữ liệu tổng hợp không chứng minh cảm biến thật.

## 11.2. Đổi sang W và lưu origin một lần

Hệ thân FLU quay theo drone; W giữ hướng mũi/trái tại ARM. Tư thế tính từ lúc boot chuyển sang W bằng phép biến đổi cố định cho cả quaternion và lịch sử trạng thái. Khi gần phẳng:

```text
[vx_W,vy_W] = [[cos(psi),−sin(psi)],[sin(psi),cos(psi)]] * [vx_B,vy_B]
p_new = p_old + 0.5*(v_prev_W+v_new_W)*dt_flow
```

psi [rad], p [m], v [m/s], dt [s]. Tích phân chỉ dùng hai mẫu mới hợp lệ liên tiếp và khoảng thời gian không vượt giới hạn mất mẫu đã kiểm. Ví dụ yaw +90°, vận tốc thân về trước 0,20 m/s → W(0,+0.20). Hai mẫu vận tốc y 0,18/0,20 m/s, dt 0,01 s cho Δy 0,0019 m. Dữ liệu cũ theo forward/right phải đổi right→left ở lớp giao tiếp. Trong vector/tuple dùng dấu chấm thập phân để phân biệt với dấu phẩy ngăn thành phần.

Origin p=(0,0) được lưu một lần tại ARM. Trên sàn không tích phân nhiễu; rời sàn mới khởi tạo thời gian odometry và tích phân với origin ấy, giả định drone không trượt trước lift. Bật hold giữ mục tiêu origin và tăng dần quyền điều khiển, không đặt lại p ở lần khóa đầu. Khoảng mất mẫu lớn làm dịch chuyển không biết được: p cũ chỉ phục vụ chẩn đoán, xy_estimate_ok=false. Flow trở lại không tự tìm được quãng đường đã mất. Chặn số ước lượng ở một giới hạn không tạo hàng rào vị trí thật.

**Phép kiểm đối chiếu G6:** dùng bài phát lại origin/chế độ ở [chương 9](09_dieu_khien_motor_modes.md), với trạng thái/sự kiện và chuyển động biết trước. Sau tịnh tiến, bật hold phải giữ dịch chuyển; yaw +90° và đi trước theo thân phải cho W y dương. Mất mẫu vượt cấu hình rồi nhận lại phải vẫn báo dịch chuyển chưa biết và chất lượng/giới hạn sai số xấu. Sai thì sửa navigation/modes/calibration, giữ hệ số; chặn thử giữ điểm tới khi phát lại và thử không cánh xác nhận lại.

![Luồng XY](../figures/11_xy_pipeline.svg)

*Hình 11.2. Flow/range/gyro cùng mẫu qua hiệu chuẩn rồi mới đổi hệ trục và tích phân odometry. Position P và velocity PI dùng trạng thái CG cùng origin ARM.*

## 11.3. Hãm vận tốc rồi quay về điểm

Khi drone đang đi trước, v_sp=0 tạo sai số âm, yêu cầu gia tốc về sau và pitch âm/mũi lên. Thử hãm trước giúp kiểm riêng vòng vận tốc, chưa bị độ trôi vị trí chi phối.

```text
v_sp_raw = K_pos_xy*(p_sp−p_W)
v_sp = norm_cap_and_slew(v_sp_raw)
a_W_raw = K_vp*(v_sp−v_W) + I_a + a_feedforward
a_level_B = Rz(−psi)*a_W_xy
A_req = g + az_CG_request > 0
theta_raw = atan2(a_forward,A_req)
phi_raw = −atan2(a_left,sqrt(A_req²+a_forward²))
```

Kpos/Kvp [1/s], Ki [1/s²], a/I [m/s²], góc [rad]. Thiết kế cơ sở giữ I vị trí=0. Giới hạn vận tốc/gia tốc theo độ dài vector; tổng góc nghiêng đề xuất 5° không phải 5° mỗi trục. Ví dụ v_before +0,15 m/s, sp 0, Kvp 2 1/s, I 0 → a_f −0,30 m/s²; khung phẳng az 0/yaw 0 → theta≈−1,75°. Gia tốc trái +0,30 m/s² cho phi≈−1,75°. Vector vận tốc (0.30,0.40) m/s có độ dài 0,50; giới hạn 0,20 phải đổi cả vector thành (0.12,0.16), không chặn từng trục riêng.

Hệ số P vận tốc/vị trí dự kiến lấy từ mô hình và đáp ứng đã đo như chương 10 §10.2, sau khi kiểm phép đổi gia tốc x/y thành góc. Các vòng tư thế/rate/cao độ là động học bên trong; không giả đáp ứng gia tốc→vận tốc lý tưởng khi chúng còn trễ hoặc mất quyền chấp hành. Phát lại Δa=ΔKvp·e_v và các giới hạn trước giá thử; không dùng hệ số ví dụ làm cấu hình gốc.

**Thực hành 11.2 — hãm rồi giữ điểm nhỏ G9.** Cần G5/G6/G7/G8 đạt, sàn/ánh sáng như lượt gốc, camera XY/tham chiếu cao độ, giới hạn sai lệch và đường dừng.

1. Phát lại chuỗi dấu vận tốc→gia tốc→góc nghiêng. Giữ P vị trí=0, thử v_sp=0 với nhiễu động nhỏ được tạo có kiểm soát; không đẩy tay gần cánh.
2. Chỉnh P vận tốc từ hệ số dự kiến đã kiểm hoặc cấu hình đã đạt trên giá thử. Chỉ thêm I nhỏ sau khi bám lệnh, nhiễu, bù quay và dự trữ tốt. So vận tốc **thật**, góc đã chấp nhận, yêu cầu thô và lệnh cuối.
3. Bật P vị trí nhỏ, p_sp tại origin, tăng dần tốc độ/gia tốc/góc nghiêng. Theo dõi cao độ đồng thời; yêu cầu nghiêng có thể làm thiếu quyền tạo lực đứng.
4. Vận tốc đã hiệu chỉnh không khớp tham chiếu thì hoàn tác và quay G5; tư thế trễ thì G7; mất cao độ/thiếu dự trữ thì G8 và mô hình lực. Flow xấu, mất mẫu, hết ngân sách sai số hoặc vượt vùng thử thì đưa về phẳng rồi LAND theo chính sách. Chỉ giữ thay đổi sau khi thử lặp và tham chiếu xác nhận.

AW ngang dùng góc đã chấp nhận sau giới hạn/tốc độ đổi và lệnh lực chung cuối:
A_eff=g+az_feedback;
af_feedback=A_eff·tan(theta_accepted);
al_feedback=−A_eff·tan(phi_accepted)/cos(theta_accepted);
a_W_feedback=Rz(psi)·a_level_feedback.
Đây là gia tốc suy theo khả năng **lệnh**, không phải gia tốc đo thật. Phần dư cùng m/s² được cộng mỗi dt_rate rồi vòng ngoài đọc một lần; bộ phân bổ làm thiếu quyền sửa roll/pitch hoặc lực chung thì chặn tích phân sai số theo chính sách. Yêu cầu 0,60 m/s², giá trị suy sau giới hạn 0,40 m/s² trong 20 ms cho tích phân phần dư −0,004 m/s; K_aw=4 1/s tháo I 0,016 m/s². Phát lại giới hạn giá trị/tốc độ đổi/mất flow trước bài có lực; không dùng theta_raw hoặc phần dư [µs] trong AW vận tốc.

## 11.4. Nội bộ báo giữ điểm tốt nhưng camera thấy trôi

Độ lệch nhỏ tích thành sai vị trí: e_position_bias≈b_velocity·t. Flow không đo x/y tuyệt đối; IMU sáu trục không đo yaw tuyệt đối. Tăng hệ số không bổ sung phép đo bị thiếu.

**Thực hành 11.3 — độ trôi và thời lượng G10.** Chuẩn bị giá thử/camera/lưới độc lập, log đứng yên và đi-về ở nhiều độ cao/điều kiện. Log vận tốc đã hiệu chỉnh, yaw, p_est/p_ref, khoảng mất mẫu, chất lượng và giới hạn sai số. Camera phải quy điểm đánh dấu về CG, có độ không chắc/đồng bộ thời gian; không lấy ước lượng làm sự thật tham chiếu.

1. Đo vận tốc dư khi đứng yên theo thời gian sau hiệu chuẩn; đi-về quãng đường biết trước theo hai hướng. Lỗi tăng theo đường gợi ý tỷ lệ, theo thời gian gợi ý độ lệch, theo yaw gợi ý bù quay/hệ trục/thời gian.
2. Chọn giới hạn độ lệch bảo thủ từ các lượt/điều kiện đã đo, không chỉ trung bình một lượt. Phân ngân sách sai số cho hình học/tham chiếu/nhiễu/tỷ lệ/yaw; chưa biết thì ghi chưa biết.
3. Tính thời lượng riêng độ lệch từ phần ngân sách còn lại. Ví dụ tổng 0,10 m, đã dành 0,03 m cho nguồn khác → còn 0,07 m. Độ lệch trước 0,010 m/s cho 7 s, sau 0,003 m/s cho 23,3 s; không tự dùng bài 30 s khi ngân sách chỉ cho 23,3 s.
4. Trong bài local đã đủ mốc kiểm tra, so camera/ước lượng ở thời lượng đã chọn. Tham chiếu trôi mà sai số nội bộ nhỏ thì giữ hệ số vị trí, sửa phép đo/mô hình hoặc giảm thời lượng; cần lâu hơn thì thêm anchor.
5. Hết ngân sách, mất dịch chuyển trong khoảng mất mẫu hoặc ra vùng đã đánh dấu thì LAND. Xác nhận hiệu chỉnh bằng điều kiện chưa dùng để chỉnh và nhiều lượt; chưa có giới hạn sai số thì chưa nghiệm thu local chặt.

Yaw sai 5° trộn vận tốc trước 0,20 m/s sang trục kia khoảng 0,0174 m/s. Để theo dõi sai số, B_p tăng với b_v_bound·dt; sigma_p² cộng sigma_v²·dt² chỉ là gần đúng, không phải hiệp phương sai tối ưu của EKF và chưa gồm tương quan/sai số hệ thống. Đừng thêm tích phân vào vòng điều khiển vị trí hoặc chặn p để “khóa độ trôi”.

Sửa calibration/navigation và điền số đo ở local_duration_radius_and_uncertainty_budget, flow_bias_bound_m_s, gyro_yaw_bias_bound_rad_s. Module modes/safety phải dùng chất lượng/ngân sách để giảm cấp điều khiển. Chỉ ARM phiên mới sau khi kiểm đã disarmed; phiên ấy tạo origin nhiệm vụ mới, không khôi phục điểm tuyệt đối cũ.

## 11.5. Bổ sung mốc ngoài có điều kiện

ANCHORED_HOLD cần x/y/yaw theo mốc phòng cố định, chẳng hạn camera đã hiệu chuẩn với marker và phép biến đổi giữa các hệ trục lắp đặt (extrinsics). Định vị quán tính–thị giác tương đối (VIO) vẫn có thể trôi; từ kế không đo x/y. Repo chưa có anchor thật, nên chỉ chọn đường truyền/chân/nguồn sau khi lập BOM và đo ngân sách đường truyền.

```text
ExternalPoseSample = {
  t_sample_us, frame_id, x_m, y_m, yaw_rad,
  covariance: [var_x_m2,var_y_m2,var_yaw_rad2], valid, tracking_quality
}
```

Pose của marker được quy về CG; T_WA đổi hệ trục phòng A sang W, cố định theo phiên. Chọn ANCHORED trước ARM cần hệ trục, extrinsics, thời gian và chất lượng đã kiểm. Lưu mục tiêu CG theo mốc phòng; sửa ước lượng không đặt lại mục tiêu.

Sửa từng trục tại đúng thời điểm pose:
innovation=p_anchor−p_est; K=P/(P+R);
p_corrected=p_est+K·innovation; P_corrected=(1−K)·P.
P/R [m²], K vô thứ nguyên. Minh họa P=0,04, R=0,01, estimate=0,20 m, anchor=0,10 m → K=0,8, corrected=0,12 m. Đây chưa là bộ ước lượng anchored đầy đủ. Phần dư yaw phải được đưa về khoảng góc quy ước, phương sai dùng rad²; phép sửa yaw phải nhân bên trái q/R và cập nhật/phát lại lịch sử liên quan, không sửa riêng scalar psi.

**Thực hành 11.4 — bổ sung anchor có điều kiện.** Cần anchor thật, mốc phòng/mẫu hiệu chuẩn, log thời gian/chất lượng; không cánh lúc setup.

1. Nhận dạng phần cứng/đường truyền; đo vùng phủ, tốc độ mẫu, độ trễ, điện áp, hiệu chuẩn camera/extrinsics và marker→CG.
2. Kiểm vị trí/hướng biết trước, khớp ánh xạ đồng hồ/độ không chắc và T_WA; xác nhận cùng đơn vị/hệ trục/phiên và cách lưu mục tiêu.
3. Phát lại pose trễ, ngoại lai, mất rồi nhận lại; ước lượng/q/vận tốc/lịch sử phải nhất quán, sửa trạng thái có giới hạn. Thiết kế cơ sở sắp thứ tự mẫu nhưng không quay lại toàn lịch sử; chưa có cơ chế phát lại lịch sử thì chỉ nhận trong miền độ trễ đã khai báo/đo.
4. Thử đầy đủ trên bàn rồi thử có lực trong vùng phủ đã xác minh. Anchor mất thì local tạm khi còn ngân sách, vượt thì LAND; không đổi origin/mục tiêu để che bước nhảy lúc nhận lại.

Sai hệ trục/thời gian/vùng phủ/khôi phục thì giữ phần bổ sung tắt và quay calibration/navigation. Mã host phục vụ học tập chưa cung cấp cơ chế khôi phục anchored hoàn chỉnh cho firmware.

## 11.6. Tự kiểm tra

1. Đổi flow bằng mục tiêu 0,90 m? **Dùng h_sensor cùng mẫu, không dùng mục tiêu.**
2. Quay quanh gốc quang học có vận tốc CG=0? **Không nhất thiết; cảm biến đứng yên nhưng CG=−omega×r. Quay quanh CG thì vận tốc CG đã bù gần 0.**
3. Yaw +90°, vận tốc thân trước 0,20 m/s thành W? **(0,+0.20), y trái ARM.**
4. Ngân sách còn 0,06 m, giới hạn độ lệch 0,004 m/s? **Riêng độ lệch cho 15 s; còn xét yaw và nguồn khác.**
5. Flow trở lại sau mất mẫu tự biết origin cũ? **Không biết dịch chuyển đã mất; cần chính sách/anchor, không đặt lại trạng thái để che sai số.**

Theo [DESIGN.md](../DESIGN.md) §4–6, §8–10; nguồn nguyên lý: [MicoAir decoder](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/), [ArduPilot flow fixture](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html), [PX4 optical flow](https://docs.px4.io/main/en/sensor/optical_flow). Các hệ trục khác không cung cấp dấu/hệ số cho FLU của sách.
