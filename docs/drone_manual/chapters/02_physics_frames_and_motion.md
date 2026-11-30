# Chương 2. Lực, hệ trục và chuyển động mà code phải biểu diễn

Trong code, hai số `pitch=5` có thể mang hai ý nghĩa đối nghịch nếu một module coi dương là mũi lên, module kia coi dương là mũi xuống. Một số `height=0.9` cũng chưa có nghĩa khi chưa biết nó đo từ cảm biến, trọng tâm hay đáy. Chương này lập một ngôn ngữ vật lý duy nhất cho cả hệ thống. Khi chưa thống nhất ngôn ngữ ấy, không nên tuning bộ điều khiển.

## 2.1. Lực đẩy, trọng lực và trọng tâm

Trọng tâm (center of gravity, CG) là điểm mà ta có thể đặt lực trọng trường tổng hợp của vật. Hệ tọa độ gắn với thân (body frame) trong sách có gốc tại CG. Về chuyển động tịnh tiến, các lực cộng lại quyết định gia tốc CG; về chuyển động quay, khoảng cách từ lực tới CG quyết định moment lực (torque).

```text
m * a_W = R_WB * [0, 0, sum(F_i)] + [0, 0, −m*g] + F_other_W
```

`m` [kg]; `a_W` là gia tốc CG trong hệ trục W [m/s²]; `F_i` là lực motor thứ i [N], hướng `+z_B`; `R_WB` là ma trận body→world vô thứ nguyên; `g≈9,81 m/s²`; `F_other_W` là lực cản/gió/tương tác khác [N]. Công thức coi lực motor cùng song song z body và bỏ qua độ mềm khung khi mô hình hóa hướng lực. Hover đứng yên đòi hỏi tổng lực gần bằng trọng lực và moment tổng gần 0. “Bằng” ở đây là giá trị lực thật, không phải bốn xung PWM bằng một số nào đó.

**Ví dụ minh họa:** vật 0,60 kg, khung phẳng cần tổng lực xấp xỉ 5,886 N; nếu chia đều thì mỗi motor 1,4715 N. Khung nghiêng 10° chỉ còn `cos(10°)=0,9848` thành phần đứng, nên cùng lực sẽ thiếu đứng. Muốn giữ cao mà bỏ qua lực cản, tổng lực cần `5,886/0,9848≈5,977 N`. Đây là tăng lực, không phải tăng toàn bộ xung PWM thêm 1,54%; PWM→lực đẩy cần đo.

![Lực đứng và lực ngang khi nghiêng](../figures/02_forces_tilt.svg)

*Hình 2.1. Nhìn bên: nghiêng hướng lực đẩy về trước, đồng thời giảm phần lực đứng. Muốn giữ cao phải tăng tổng lực trong khả năng motor. Hình minh họa, không theo tỉ lệ; không suy phần trăm PWM từ phần trăm lực.*

Moment của một lực bằng tích có hướng (cross product): `tau = r × F`. `r` [m] đo từ CG tới nơi lực tác dụng; `tau` [N·m]. Với motor ở `(x_i,y_i,0)` và lực `(0,0,F_i)`:

```text
tau_x_i = y_i * F_i
tau_y_i = −x_i * F_i
```

Nếu arm trái có `y_i>0`, tăng lực đó tạo moment roll dương: bên phải xuống. Motor trước có `x_i>0`, tăng lực tạo pitch âm: mũi lên. Đây là cách suy mixer từ hình học, không phải thuộc lòng một danh sách dấu.

Động lực quay tổng quát là `J*d(omega)/dt + omega × (J*omega) = tau`, với `J` là tensor quán tính [kg·m²], `omega=[p,q,r]` [rad/s]. Gần đứng yên, nếu một trục ít ghép với trục khác, có thể hiểu `angular_acceleration≈tau/J_axis`. **Ví dụ minh họa:** moment 0,020 N·m trên trục có quán tính 0,010 kg·m² tạo khoảng 2 rad/s². Không thể suy đáp ứng góc thật của drone từ ví dụ nếu chưa biết khối lượng và phân bố khối lượng.

CG lệch làm bốn lực bằng nhau vẫn có moment. **Ví dụ minh họa:** tâm lực đẩy nằm trước CG 0,010 m, tổng lực 5,886 N thì moment pitch là `−0,010*5,886=−0,05886 N·m`. PID có thể dùng chênh lệch motor để cân, nhưng mất dự trữ điều khiển (headroom) và cần tích phân lâu dài. Với drone này, thiết kế cơ sở cân cơ khí trước; lệnh lệch cố định (trim) và thành phần bù biết trước (feedforward) của moment đều bằng 0. Không lấy một trim cũ để che pin đặt lệch.

**Thực hành 2.1 — tìm CG và ghi hình học.** Đầu vào: airframe chưa gắn cánh, cân khối lượng, thước, điểm đỡ/giá cân phù hợp, nguồn pin ngắt.

1. Gắn các thành phần ở vị trí dự kiến, gồm pin đúng khối lượng và dây; không cấp điện.
2. Cân toàn hệ thống, ghi khối lượng và độ chia cân.
3. Cân bằng khung trên giá đỡ theo hai hướng để tìm vị trí CG chiếu lên khung; giữ chắc để không rơi.
4. Dời pin gần tâm cần thiết rồi đo lại; đánh dấu CG và mũi.
5. Đo tọa độ tâm từng rotor so với CG và các lever arm cảm biến/đáy. Ghi mét, dấu theo FLU ở mục sau.

Mong đợi: CG gần tâm rotor, đo được arm mà không phải giả định khung đối xứng. Fail nếu chỉ cân khung trống hoặc quên pin/dây. Dừng nếu giá đỡ không giữ chắc hoặc có nguy cơ rơi; không dùng motor quay để “thử cân bằng”. Chương 4 dùng số đo này để đánh giá cơ khí và lực đẩy dự trữ.

## 2.2. Hệ FLU thuận tay phải và các dấu góc

Body B dùng quy ước FLU (Forward–Left–Up): **x về trước, y sang trái, z lên**. Hệ trục W cũng có z lên, nhưng x/y cố định theo hướng mũi/trái tại ARM. Drone quay trong phòng thì B quay theo drone; W giữ nguyên. Gốc B ở CG; origin x/y W là điểm lưu tại ARM theo điều kiện chương 1.

Hệ thuận tay phải (right-handed frame) có `x × y = z`. Xoay dương tuân quy tắc bàn tay phải quanh trục dương. Với quy ước này, roll dương `phi` làm phải xuống; pitch dương `theta` làm mũi xuống; yaw dương `psi` quay CCW nhìn từ trên, mũi sang trái. Góc dùng radian [rad] nội bộ; đổi độ tại UI/plot: `rad = deg*pi/180`. Ví dụ 5° bằng khoảng 0,08727 rad. Tốc độ body p/q/r dùng rad/s, không deg/s.

![Hệ trục và motor](../figures/02_axes_rotors.svg)

*Hình 2.2. Nhìn từ trên: +x đỏ hướng mũi, +y xanh lá hướng trái, +z xanh dương ra khỏi trang. Ánh xạ motor theo hợp đồng thiết kế/source, cần xác nhận từng GPIO và chiều rotor thật. CW/CCW của rotor được nhìn từ trên; phản lực yaw tác dụng lên khung có chiều ngược rotor.*

Roll/pitch/yaw là các góc Euler dùng để diễn giải tư thế, còn p/q/r là các thành phần vận tốc quay trong B. Khi roll/pitch nhỏ, các rate gần bằng đạo hàm góc. Ở góc lớn, p không chỉ đơn giản là `d(phi)/dt`; thứ tự quay và ghép trục có vai trò. Thiết kế dùng quaternion cho attitude/lịch sử trạng thái và dùng bộ điều khiển góc gần phẳng trong miền hoạt động nhỏ, không ghép một bộ điều khiển Euler gần phẳng với tuyên bố bay acrobatic.

Motor clockwise nhìn từ trên có động lượng quay hướng xuống; moment phản lực lên khung hướng lên, tạo yaw CCW dương. Muốn yaw dương, theo mô hình thiết kế cơ sở tăng cặp CW M1/M3 và giảm cặp CCW M2/M4. Thrust direction vẫn phải là lên: lắp đúng cánh với đúng chiều motor. Một motor quay đúng CW nhưng cánh lắp ngược không bảo đảm lực đúng.

**Thực hành 2.2 — kiểm trục trên giá thử.** Đầu vào: khung không cánh, giá thử cố định (fixture), marker trục, thước góc, logger/monitor IMU sau khi chương 6–7 đã build; motor bị vô hiệu hóa.

1. Đặt fixture trên bệ đã kiểm level bằng thước; đánh dấu x trước/y trái/z lên trên khung.
2. Hạ bên phải một góc nhỏ: roll phải tăng dương. Đưa về phẳng và chờ ổn định.
3. Hạ mũi: pitch phải tăng dương. Đưa về phẳng.
4. Nhìn từ trên, quay mũi sang trái: yaw/rate z phải tăng dương.
5. Kiểm cả góc và rate; log raw sensor cùng body rate đã hiệu chuẩn để truy ra ánh xạ.

Mong đợi: dấu đúng ở cả ba phép quay, zero không tự đổi sau từng phép. Fail nếu góc đúng nhưng rate ngược, hoặc chỉ một đường AHRS đúng còn PID input sai. Dừng và sửa mounting/ánh xạ khi bất kỳ dấu nào sai; không đảo dấu mixer hoặc gyro tùy ý để làm một đồ thị trông thuận mắt.

## 2.3. Ma trận quay làm gì?

Một vector vật lý không đổi khi ta đổi cách gọi trục; chỉ các thành phần số đổi. Ma trận quay (rotation matrix) mô tả phép đổi ấy. Sách dùng:

```text
v_W = R_WB * v_B
R_WB = Rz(psi) * Ry(theta) * Rx(phi)

Rx(phi)   = [[1,0,0], [0,cos(phi),−sin(phi)], [0,sin(phi),cos(phi)]]
Ry(theta) = [[cos(theta),0,sin(theta)], [0,1,0], [−sin(theta),0,cos(theta)]]
Rz(psi)   = [[cos(psi),−sin(psi),0], [sin(psi),cos(psi),0], [0,0,1]]
v_B = transpose(R_WB) * v_W
```

Mỗi ma trận vô thứ nguyên, nhận góc rad; vector giữ đơn vị của nó. Nhân bên phải thực hiện trước. Phép quay thuần (proper rotation) thỏa `R^T*R=I` và `det(R)=+1`; nó giữ độ dài và tính thuận tay. Ma trận lật một trục đơn lẻ có determinant −1 là phép phản xạ, không phải mô tả một cảm biến được xoay cứng trong không gian.

**Ví dụ minh họa:** tại ARM, W x hướng mũi ban đầu. Sau đó drone yaw +90°; vector body tiến trước `v_B=(1,0,0) m/s` thành `v_W=(0,+1,0) m/s`, tức đi về trái của mốc ban đầu. Nếu ánh xạ “trái” thành “phải” ở một module nhưng giữ matrix cũ, kết quả sẽ đổi nghĩa.

Với mounting có **chip +Y về mũi, chip +X sang phải và chip +Z lên**, thiết kế chốt:

```text
R_BS = [[0,1,0], [−1,0,0], [0,0,1]]
a_B = R_BS * calibrated_a_S
omega_B = R_BS * (gyro_S − bias_S)
p_B = gyroY_S; q_B = −gyroX_S; r_B = gyroZ_S
```

`S` là chip sensor; B là body. Đây là trường hợp có điều kiện, không bằng chứng sensor thật đã lắp hướng đó. Áp cùng phép quay thuần cho accel và gyro đã hiệu chuẩn. Optical flow có ánh xạ có dấu riêng vì dịch chuyển ảnh có thể trái hướng thân.

Scalar adapter legacy chỉ để hiểu dữ liệu cũ: `roll_new=roll_old`, `pitch_new=−pitch_old`, `yaw_new=yaw_old`, `v_left_new=−v_right_old` nếu các định nghĩa legacy đúng như audit. Adapter này **không** là phép quay dữ liệu thô `diag(1,−1,1)`. Không đổi riêng một dấu scalar của dữ liệu IMU thô rồi gọi nó là mounting matrix.

Mã giả dưới đây cho thấy nơi đổi đơn vị/ánh xạ; nó không chứa thuật toán attitude hoàn chỉnh:

```text
gyro_S_rad_s = raw_to_deg_s(raw_gyro) * (pi/180)
accel_S_m_s2 = raw_to_g(raw_accel) * g
omega_B = R_BS * (gyro_S_rad_s − bias_S_rad_s)
a_B = R_BS * accel_calibrate(accel_S_m_s2)
publish(sample_time, omega_B, a_B)
```

Tất cả module tư thế, rate PID và bù flow nhận cùng `omega_B`. Đổi deg→rad nhiều lần hoặc dùng bias riêng ở nhiều module dễ tạo sai số hệ số 57,3 hay độ trôi chậm.

**Thực hành 2.3 — kiểm matrix bằng số.** Đầu vào: Python/máy tính tay, chưa cấp điện.

1. Nhân `R_BS` với chip vector `(0,1,0)`; kết quả phải là body `(1,0,0)`.
2. Nhân với `(1,0,0)`; kết quả phải là `(0,−1,0)`.
3. Kiểm các cột có norm 1, trực giao và cột 1 cross cột 2 bằng cột 3.
4. Nhân `Rz(+pi/2)` với `(1,0,0)`; kiểm kết quả `(0,1,0)`.
5. Thử `diag(1,−1,1)` và so determinant: giải thích vì sao nó không thay thế được `R_BS`.

Mong đợi: matrix giữ norm và thuận tay. Fail nếu yaw +90° body trước thành world phải. Dừng việc nối bộ điều khiển khi toán giá thử chưa qua; bài này không cần đầu ra motor.

## 2.4. Gia tốc kế không trả thẳng gia tốc thế giới

Gia tốc kế đo lực riêng (specific force): gia tốc không do trọng trường trong hệ cảm biến. Với quy ước sách, đứng yên phẳng đọc gần `(0,0,+g)` trong body. Nếu thả rơi lý tưởng, nó đọc gần 0 dù vật đang gia tốc xuống do trọng trường. Vì vậy lấy `accel_z` tích phân thẳng thành tốc độ sẽ sai ngay cả trên bàn.

```text
f_B = specific force đã calibration [m/s²]
a_W = R_WB*f_B + [0,0,−g]
```

Quan hệ bỏ qua bias/scale/rung và cần tư thế cùng thời điểm phép đo. Đứng yên nghiêng có `f_B = R_WB^T*[0,0,g]`. Với góc nhỏ: `f_x≈−g*theta`, `f_y≈+g*phi`. Đây là **phép chiếu trọng lực trong phép đo tĩnh**, khác quan hệ gia tốc do hướng lực đẩy: `a_forward≈+g*theta`, `a_left≈−g*phi` gần hover và góc nhỏ.

**Ví dụ minh họa:** pitch +5° mũi xuống, vật được giữ đứng yên bằng tay/giá thử thì `f_x≈−9,81*0,08727=−0,856 m/s²`. Trong bay gần hover, pitch cùng chiều làm lực đẩy có thành phần trước khoảng `+0,856 m/s²`. Không được thấy accel x âm trên bàn rồi đảo bộ điều khiển ngang; đó là hai tình huống vật lý khác nhau.

Sai tư thế 1° có thể làm phép chiếu trọng lực sai gần `g*sin(1°)≈0,171 m/s²`. Tích phân 5 s cho sai số vận tốc gần 0,86 m/s và vị trí gần 2,14 m nếu lỗi gần không đổi. Đây là lý do thiết kế cơ sở không tuyên bố giải quyết x/y chỉ bằng tích phân gia tốc hai lần. Chương 8 ưu tiên flow đã kiểm chuyển động quay và range cho hover nhỏ.

**Thực hành 2.4 — kiểm specific force.** Đầu vào: logger accel SI, giá thử không cánh, motor vô hiệu, đã qua hiệu chuẩn sáu mặt.

1. Ghi accel khi phẳng đứng yên: z gần +g, x/y gần 0 theo nhiễu đã đo.
2. Hạ mũi góc nhỏ biết trước; kiểm x chuyển âm, không gọi số đó là gia tốc drone đi lùi.
3. Dùng attitude cùng dấu thời gian chuyển `f_B` sang W và trừ gravity; trung bình `a_W` phải gần 0 khi giá thử vẫn đứng yên.
4. So raw và giá trị SI đã đổi ở từng mặt; ghi sai số/độ lệch thay vì chỉ nhìn số làm tròn.

Fail nếu magnitude lệch lớn, một mặt đảo dấu hoặc conversion để lại gần 1g khi phẳng. Dừng hiệu chuẩn và sửa unit/matrix trước khi thêm tích phân; không thử thả rơi thiết bị để làm bài.

## 2.5. Ba mốc cao và lever arm

MTF range là chiều dài dọc tia tới bề mặt. Trên sàn phẳng ngang, sensor hướng theo `−z_B`, `ct=R_WB[2,2]=cos(phi)*cos(theta)`:

```text
h_sensor = range_m * ct
z_CG_measure = h_sensor − e_z^T * R_WB * r_sensor_B
h_bottom = z_CG + e_z^T * R_WB * r_bottom_B
vz_bottom = vz_CG + e_z^T * R_WB * (omega_B cross r_bottom_B)
```

`e_z=(0,0,1)`; range/h/z [m]; `r_sensor_B` là optical origin−CG [m], `r_bottom_B` là điểm đáy−CG [m]. `vz` [m/s]. Lever arm là vector offset từ mốc này tới mốc khác. Observer lưu z/vz tại CG; hiển thị và sai số độ cao dùng đáy. Không đổi định nghĩa giữa hai vòng.

Nếu optical origin cao hơn điểm đáy đúng dọc body z một khoảng `d_sb` [m], quan hệ gọn là `h_bottom=(range−d_sb)*ct`. **Ví dụ minh họa:** range 1,04 m, `d_sb=0,08 m`, khung phẳng cho đáy 0,96 m. Nghiêng roll 5° và pitch 5° cho `ct≈0,9924`, đáy gần 0,953 m. Số `d_sb=0,08` chỉ minh họa; phải đo trên airframe. Beam gặp chân đáp hay sàn nghiêng làm mô hình này không còn đúng.

![Các mốc cao](../figures/02_height_datums.svg)

*Hình 2.3. Range, h_sensor, z_CG và h_bottom dùng những điểm khác nhau. Hình không theo tỉ lệ; điểm chuẩn đáy chưa chắc chạm sàn cùng chân đáp. Người học cần đo cả h_bottom_ground và các offset thay vì tự trừ một giá trị 12 cm từ tài liệu cũ.*

Khi quay, một điểm lệch CG có vận tốc `omega × r`. Nếu sensor nằm trước CG 0,05 m và yaw rate 1 rad/s, điểm đó có thành phần vận tốc trái 0,05 m/s dù CG không tịnh tiến. Chương 7–8 dùng lever arm cùng dấu thời gian để quy velocity sensor về CG; đây là hiệu ứng hình học riêng, ngoài chuyển động ảnh do camera quay.

**Thực hành 2.5 — kiểm mốc cao bằng thước.** Đầu vào: thước/thước cặp, giá thử nhiều height/góc, logger range và attitude; không cánh, motor không chạy.

1. Đánh dấu điểm chuẩn đáy; đo `r_sensor_B`, `r_bottom_B`, `d_sb` nếu hai điểm cùng trục z.
2. Đặt trên sàn chuẩn, đo `h_bottom_ground` thật. Không mặc định bằng 0.
3. Nâng giá thử tới ít nhất ba khoảng hở đáy đo bằng thước; ghi raw range, góc và độ cao đã đổi.
4. Giữ mỗi height, nghiêng nhỏ quanh roll/pitch trong miền hoạt động; dùng công thức và so thước.
5. Kiểm tia không gặp chân đáp/dây và ghi sai số theo height/góc, chưa dùng kết quả đã lọc để che outlier thô.

Mong đợi: h_bottom đã đổi khớp thước trong dung sai đã đo. Fail nếu offset thay đổi giữa các height, dấu tilt correction sai hoặc range đang nhìn vật khác. Dừng và sửa hình học, mounting và gates trước ARM tự động. Sàn không ngang cần mô hình khác, không thuộc thiết kế cơ sở v1.0.

## 2.6. Tích phân là cộng chuyển động, cùng lúc cũng cộng sai số

Vận tốc là tốc độ thay đổi vị trí; gia tốc là tốc độ thay đổi vận tốc. Trong dữ liệu rời rạc, tích phân là cộng diện tích dưới đồ thị. Ước lượng dịch chuyển bằng cách cộng vận tốc theo thời gian gọi là odometry. Với các mẫu vận tốc hợp lệ liên tiếp, quy tắc hình thang (trapezoidal integration) dùng:

```text
p_next = p + 0.5*(v_prev + v_new)*dt_flow
```

`p` [m], v [m/s], `dt_flow` [s] lấy từ thời điểm mẫu của hai mẫu, không từ một timer điều khiển bất kỳ. Giả định interval không có khoảng mất mẫu quá lớn và hai velocity đã cùng hệ trục/mốc CG. **Ví dụ minh họa:** v trước 0,10, v mới 0,14 m/s, dt 0,01 s thì tăng vị trí 0,0012 m. Với dt thật 0,015 s, vẫn dùng 0,010 sẽ thiếu 1/3 chuyển động.

Một mẫu flow 100 Hz có thể được điều khiển 250 Hz đọc nhiều lần. Đọc lặp không tạo phép đo mới. Thiết kế tích phân theo sự kiện mẫu mới; interval quá lớn đánh dấu phần dịch chuyển chưa quan sát và không tự “nối đường thẳng” không giới hạn. Đóng băng estimate trong dropout chỉ giữ con số cũ; không chứng minh drone đã đứng yên. Clamp position về một bán kính cũng không tạo geofence đo độc lập.

Nhiễu ngẫu nhiên khác bias hệ thống. Nhiễu có trung bình gần 0 có thể giảm khi lọc/lấy trung bình với chi phí độ trễ; độ lệch nhỏ nhưng cùng hướng tích lũy thành độ trôi. **Ví dụ minh họa:** hệ số velocity lớn hơn thật 5%, quãng đường thật 1 m thành 1,05 m; đi-về có thể triệt một phần lỗi trong đường đối xứng, nhưng một bài đứng im 30 s lại bị độ lệch/yaw chi phối. Mỗi dạng cần một phép thử riêng: đứng yên, tịnh tiến dài, đi-về, quay tại chỗ và dropout.

**Thực hành 2.6 — tính odometry trên giấy.** Đầu vào: bảng mẫu `(t_ms,vx_m_s)` là `(0,0.10)`, `(10,0.14)`, `(20,0.10)`, `(320,0.10)`; giới hạn khoảng mất mẫu để tích phân giả định 30 ms để học.

1. Đổi ms→s, tính increment hai interval đầu bằng hình thang.
2. Cộng với p0=0; kết quả ở 20 ms phải là 0,0024 m.
3. Nhận diện khoảng mất mẫu 300 ms; không dùng mẫu cuối như chứng cứ biết quãng đường khoảng mất mẫu.
4. Ghi `xy_estimate_ok=false` và một event mất quan sát; bàn luận vì sao vẫn giữ số p cũ chỉ là phục vụ chẩn đoán.

Fail nếu dùng dt điều khiển 4 ms cho mọi mẫu flow hoặc cộng 0,03 m qua khoảng mất mẫu rồi gọi đó là phép đo. Dừng bài ở tính/phát lại; giới hạn 30 ms là số giả định của bài, không thay hồ sơ cấu hình flight.

## 2.7. Tự kiểm tra và đáp án

1. Motor trước tăng lực tạo pitch dấu nào? **Đáp án:** âm, vì `tau_y=−xF`; mũi lên. Mixer v1.0 phải giữ dấu này.
2. `Rz(+90°)*(1,0,0)` cho gì? **Đáp án:** `(0,1,0)`, sang trái W tại ARM.
3. Đứng yên mũi xuống, accel body x âm có chứng minh drone đang đi lùi? **Đáp án:** không; đó có thể là gravity projection của specific force.
4. Lỗi accel không đổi 0,02 m/s² sau 10 s tạo lỗi vị trí bao nhiêu nếu tích phân hai lần từ zero? **Đáp án:** `0.5*0,02*10²=1 m`, theo mô hình lỗi hằng.
5. Range 0,98 m, optical origin cao hơn điểm đáy 0,06 m, phẳng. h_bottom bao nhiêu? **Đáp án:** 0,92 m; không phải 0,98 m và chưa phải z_CG.
6. Vì sao không đổi riêng dấu gyro để khớp một mixer? **Đáp án:** gyro phải biểu diễn chuyển động thật trong cùng hệ body frame thuận tay với accel/attitude/flow. Mixer được suy từ lực/moment và wiring; chữa một đường bằng dấu tùy ý làm các đường khác sai.

Nguồn hợp đồng toán là [DESIGN.md](../DESIGN.md) §3–6; điều kiện mounting và lỗi legacy được đối chiếu trong [AUDIT_HARDWARE.md](../working/AUDIT_HARDWARE.md) §4–7. Các công thức trên là mô hình thiết kế cơ sở trong miền hoạt động nhỏ, chưa thay thế đo airframe, nhiễu, độ trễ và lực đẩy.
