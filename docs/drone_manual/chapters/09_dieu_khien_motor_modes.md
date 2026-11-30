# Chương 9. Điều khiển tư thế, phân bổ motor và chế độ vận hành

Vòng góc chọn tốc độ quay (rate); rate PID chọn lệnh moment; bộ phân bổ (allocator) đổi lực đẩy chung/moment thành bốn lệnh ESC. Khi giới hạn tác động, lệnh cuối khác yêu cầu: PI cần biết phần chênh đó để không tích phần khả năng đã mất. Dùng FLU/đơn vị theo DESIGN v1.0; gains/pulse dưới đây minh họa, chưa là tuning bay.

## 9.1. Nối gia tốc, góc và tốc độ quay

Cascade đã học ở §3.5; ở đây nối với motor. Đo khả năng bám vòng trong trước tăng yêu cầu vòng ngoài; nominal 250/50 Hz chưa chứng minh băng thông gấp năm.

![Cascade và AW](../figures/09_cascade.svg)

*Hình 9.1. Yêu cầu đi xuống, residual từ inverse motor cuối đi về AW. Mỗi I cập nhật đúng dt của nó, sau round/clamp/slew/blend.*

Quay a_W_xy về hệ trục theo hướng mũi nhưng nằm ngang: `(a_f,a_l)=Rz(−psi_W)*a_W_xy`. Với A_req=g+az_CG_request>0:

```text
theta_raw = atan2(a_f, A_req)
phi_raw = -atan2(a_l, sqrt(A_req²+a_f²))
```

a [m/s²], góc [rad]. a_f=+0,30 m/s², A=9,81 cho pitch+≈1,75°, mũi xuống. Hãm trôi trước cần a_f<0, pitch âm/mũi lên. Gia tốc trái dương cần roll âm/phải lên. Cap **tổng** tilt rồi slew theo elapsed thật, chưa cap từng trục 5° để tổng thành 7,1°.

Angle P gần phẳng:

```text
rate_sp = limit_and_slew(K_angle*wrap(angle_sp-angle))
```

K_angle [1/s], rate [rad/s], yaw error wrap vào [−pi,pi]. Pitch error=−0,02 rad, K_angle=5/s cho q_sp=−0,10 rad/s. Body rates chỉ gần phẳng mới xấp xỉ Euler derivatives; envelope/extreme tilt theo safety policy.

## 9.2. Rate PID và đơn vị từng phần

So gyro đã bù bias với rate_sp, e=omega_sp−omega:

```text
d_measure = LPF((omega_measure-omega_prev)/dt_rate)
u_PID_raw = Kp*e + I_u - Kd*d_measure
```

u/I [µs proxy], Kp [µs/(rad/s)], Ki [µs/rad], Kd [µs/(rad/s²)]. D trên measurement; LPF dùng dt thật và reset history phù hợp khi đổi mode. Chọn D/cutoff từ noise/dynamics, chưa tăng D để chữa packet trễ.

Ví dụ sp=0,20, đo=0,10 rad/s, Kp=100, I=2 µs, derivative=1 rad/s², Kd=3 cho u=9 µs. Lưu I contribution, chưa nhầm `∫e dt` [rad]. Đổi deg/s→rad/s cần đổi gain (§3.2).

Sau inverse final, khi airborne/healthy:

```text
I_u_next = clip(I_u + (Ki*e + Kaw*(u_eff-u_total_request))*dt_rate,
                -Imax, +Imax)
```

Kaw [1/s], residual [µs]. Baseline trim/moment feedforward=0 sau cân CG. Nếu phiên bản sau có u_ff, total_request=PIDraw+u_ff; hoặc trừ u_ff khỏi effective trước so PIDraw. FF=10, PID=20, final=30 µs chưa bão hòa thì residual=0. AW chưa làm actuator mạnh hơn; residual lớn kéo dài cần giảm demand/LAND.

**Thực hành 9.1 — dấu và đơn vị.** Đầu vào: host replay, sau đó fixture không cánh; log góc/rates/terms/request, stop sẵn.

1. Feed error roll/pitch/yaw dương riêng: rate_sp cùng dấu FLU.
2. Rate_sp dương/đo 0: P dương; đo vượt sp thì P âm. Measurement tăng thì D âm.
3. Đổi sp giữ measurement: D không kick. Ép bounds rồi bỏ: kiểm AW từ final, I bounded/phục hồi.

Đạt khi dấu/đơn vị đúng; sai nếu trộn độ/radian hoặc đảo gyro để cứu map. Dừng output, sửa convention trước có lực.

### 9.2.1. Đổi P/D bằng chứng trước và sau

Trước khi có một hệ số để thử, cần đo đáp ứng. Trên giá thử **cho phép quay một trục**, fit gần điểm làm việc `dot(omega)≈k_omega*u_eff`, với k_omega [rad/s²/µs], u_eff [µs] từ suy ngược lệnh cuối. Ghi quán tính, tải và bậc tự do của giá thử, đồng bộ dữ liệu và sai số fit; giá thử khóa cứng không đo được slope quay. Nếu lực cản nhỏ hoặc đã được mô hình riêng, chỉ P cho hằng số thời gian gần `tau≈1/(k_omega*Kp)`. Từ tau mục tiêu chọn theo đáp ứng/độ trễ đã đo, tính **ứng viên** `Kp≈1/(k_omega*tau_target)`, rồi phát lại với độ trễ, bộ lọc, PWM, giới hạn và bất định. Ví dụ học: k_omega=0,3 rad/s²/µs, tau_target=0,10 s cho Kp≈33,3 µs/(rad/s); đây chưa là hệ số an toàn cho drone.

Nếu đã có cấu hình bench đạt, bắt đầu từ ID đó. Trước một bước đổi P, tính `delta_u=delta_Kp*e_rate` trên miền error của bài để kiểm dự trữ/giới hạn/slew. D chọn từ dao động sau bước và nhiễu đạo hàm; I thêm sau P/D để xử lý sai lệch kéo dài khi còn khả năng chấp hành. D đang bằng 0 thì phải ghi giá trị tăng có đơn vị, không ghi “tăng 20%”. Quy trình thực hiện và mốc kiểm tra xem chương 12.

![So sánh đáp ứng rate và nhiễu khi đổi P/D](../figures/09_rate_tuning.svg)

*Hình 9.2. Dữ liệu mô phỏng của mô hình một trục giả định. Phần trên thấy tăng P làm đáp ứng nhanh hơn nhưng vọt mục tiêu; hai phần dưới phóng to 120 ms thấy tăng D thêm biến động nhanh. Đây là lệnh moment sau giới hạn, chưa là xung/lực/rung motor đo thật.*

Case tính lại bằng [09_rate_case.py](../figures/09_rate_case.py), lưu đầy đủ [250 Hz traces](../figures/09_rate_traces.csv) và [metrics](../figures/09_rate_metrics.json). Mô hình `dot(omega)=0,3*u_applied−0,5*omega`, delay đầu ra 16 ms, dt=4 ms; bước 0→0,5 rad/s lúc 0,10 s; I=0, D trên phép đo với LPF tau=8 ms. Gyro nhiễu là `0,006*sin(2*pi*65*t)+0,003*sin(2*pi*100*t)` rad/s. Lệnh moment giới hạn ±80 µs. P [µs/(rad/s)], D [µs/(rad/s²)]. Toàn bộ hằng số là giả định để học, không fit airframe repo.

| Lượt chỉ đổi một hệ số | P; D | Thời gian tăng 10–90% [ms] | Vọt [%] | D RMS [µs] | RMS biến động lệnh cuối [µs] |
|---|---|---:|---:|---:|---:|
| A: trước chỉnh | 65; 0 | 68 | 0,0 | 0,00 | 0,32 |
| B: tăng P từ A | 125; 0 | 24 | 16,8 | 0,00 | 0,63 |
| C: thêm D nhỏ từ B | 125; 0,5 | 24 | 7,3 | 0,31 | 0,96 |
| D: tăng D từ C | 125; 2,0 | 68 | 0,7 | 1,36 | 2,06 |

Thời gian tăng đo lần vượt 10% và 90% mục tiêu, độ phân giải 4 ms; overshoot dùng peak toàn trace. D RMS và RMS biến động lệnh cuối (đã trừ trung bình) cùng cửa sổ 1,2–2,0 s. Cả bốn lượt có 0/500 mẫu bị giới hạn. B đổi P nhiều để hình thấy rõ; thực tế bước hệ số phải nhỏ và được guard theo phép đo. I=0 còn sai lệch tĩnh, chưa dùng bài này để đánh giá giữ góc lâu dài.

**Quyết định:** B nhanh nhưng dao động sau bước lớn; C giảm vọt với chi phí nhiễu vừa phải. D làm đường tốc độ quay ít vọt nhưng lệnh nhiễu nhanh hơn và thời gian tăng chậm lại; quay về C rồi kiểm nhiễu/cơ khí/bộ lọc trước chỉnh tiếp. C là lựa chọn trong bài học này, chưa là tuning khuyến nghị cho phần cứng.

Phân biệt ba dấu hiệu: **Ringing** là dao động sau bước; **nhiễu do D** là biến động nhanh vẫn còn ở cửa sổ ổn định và tăng theo Kd; **bão hòa** có chênh lệch request−final hoặc giới hạn góc/giới hạn tốc độ đổi rõ. Residual≈0 chỉ cho biết lệnh không bị limiter giảm, chưa loại thiếu lực thật, độ trễ hoặc lỗi hệ cơ điện. Nếu lệnh cuối đúng mà đáp ứng sai, đo nguồn/bộ lực/mount trước.

**Thực hành 9.2 — chọn một bước tuning có lý do.** Đầu vào: generator/CSV trên host; với phần cứng cần G0–G6 đã qua, giá thử có tải/quyền quay xác định cùng guard và đầu ngắt theo G7; kết quả bài này là bằng chứng để chốt G7; không bay tự do để tìm hệ số ban đầu.

1. Chạy generator, tính lại thời gian tăng/đỉnh và RMS đúng cửa sổ; giải thích vì sao không chọn D chỉ từ overshoot.
2. Với giá thử, giữ bước rate/điện áp/tải/bộ lọc giống nhau, ghi ID và gyro thô/P/I/D/final/residual/nhiệt độ ở nhịp log đủ nhanh.
3. Chỉ đổi một hệ số nhỏ đã kiểm dự trữ, so bám lệnh lẫn nhiễu và thời gian; trước thử ghi điều kiện quay về cấu hình cũ.
4. Quay về hệ số trước nếu nhiễu/nhiệt/dao động sau bước/phần dư tăng quá ngân sách; nếu dấu thời gian, nguồn hoặc dấu sai thì sửa module đó trước hệ số.

Đạt khi quyết định có số trước/sau và log đủ nhanh. Sai nếu lấy trạng thái 10 Hz đánh giá nhiễu nhanh hoặc đổi P/D/bộ lọc cùng lúc. Dừng bằng đường dừng/đầu ngắt khi giá thử lỏng, rung/nóng bất thường, chạm giới hạn hoặc mất dữ liệu; giữ phiên lỗi để chẩn đoán.

## 9.3. Mixer suy từ hình học

Motor tại (x_i,y_i), thrust+z_B tạo tau_x=y_iF_i, tau_y=−x_iF_i. Bên trái tăng tạo roll+; trước tăng tạo pitch−. Rotor CW nhìn từ trên tạo phản lực yaw CCW lên khung. Kiểm vị trí/rotation thật, không học thuộc dấu thay phép đo.

![Mixer FLU](../figures/09_mixer.svg)

*Hình 9.3. Nhìn từ trên, mũi ở đầu. Mapping đề xuất theo source; pitch+ tăng phía sau. Kiểm GPIO/vị trí/rotation thật ở §5.4.*

```text
m1 = c+r_u-p_u+y_u    FL/CW/GPIO26
m2 = c-r_u-p_u-y_u    FR/CCW/GPIO13
m3 = c-r_u+p_u+y_u    BR/CW/GPIO14
m4 = c+r_u+p_u-y_u    BL/CCW/GPIO27
```

c/r_u/p_u/y_u đều [µs], c chưa là tổng thrust [N]. c=1450, r=10, p=−20, y=5 cho m=(1485;1455;1425;1435) µs: trước tăng vì muốn mũi lên. Suy ngược:

```text
c_eff = (m1+m2+m3+m4)/4
r_eff = (m1-m2-m3+m4)/4
p_eff = (-m1-m2+m3+m4)/4
y_eff = (m1-m2+m3-m4)/4
```

Dùng **final** sau slew/blend; stage trước đó có thể che giới hạn. Host mix/inverse kiểm đại số, chưa đo moment hay phi tuyến PWM→thrust/motor mismatch.

## 9.4. Phân bổ khi thiếu dự trữ và AW từ lệnh cuối

Airborne ưu tiên roll/pitch, rồi yaw, rồi collective. Bounds [L,U] đã đo; L là minimum airborne, chưa nhất thiết pulse_stop. Chặn độc lập từng motor dễ làm mất moment không rõ.

1. Tạo rp=(r−p,−r−p,−r+p,r+p); nếu span(rp)>U−L thì scale r/p cùng tỷ lệ.
2. s=(+1,−1,+1,−1). Giao các interval yaw từ `−(U−L)≤rp_i−rp_j+(s_i−s_j)*y≤U−L`; clip yaw vào giao. Cặp cùng s đã thỏa RP span.
3. `c_low=max_i(L−rp_i−s_i*y)`, `c_high=min_i(U−rp_i−s_i*y)`; clip c vào interval khả thi.
4. Round/clamp, slew/blend theo dt thật; inverse final và log residual. Mất khả năng kéo dài thì giảm demand/LAND.

**Ví dụ:** L=1100, U=1800, c=1750, r=200, p=150, y=100 µs. rp=(50;−350;−50;350), span=700. Yaw 100 còn khả thi; offsets=(150;−450;50;250), c bị buộc thành 1550. Final=(1700;1100;1600;1800), inverse giữ r/p/y nhưng mất collective 200 µs. zPI chưa thể coi đã nhận 1750.

Slew cũng tạo residual: previous=1400 µs, slew=1000 µs/s, dt=4 ms thì mỗi motor chỉ đổi 4 µs dù allocated đòi 1700. Inverse dùng 1404. Phân biệt residual lượng tử hóa nhỏ với authority loss đáng kể bằng tolerance đã đo.

Ground khác: I=0, không tilt boost, giới hạn moment quanh ramp collective; chưa đẩy collective lên để cứu floor. TRANSFER blend từng motor từ ground sang airborne, inverse kết quả. TOUCHDOWN bỏ controller/mixer/boost, mỗi motor chỉ giảm. `allocate()` host chỉ là airborne kernel, chưa là ground/transfer backend.

### Phản hồi collective và XY cùng tầng

Quanh hover đã đo c_hover(V), k_c [µs/(m/s²)]:

```text
c_raw = c_hover + k_c*((g+az_CG_request)/ct-g)
az_fb = ct*(g+(c_eff-c_hover)/k_c)-g
A_eff = g+az_fb
af_fb = A_eff*tan(theta_accepted)
al_fb = -A_eff*tan(phi_accepted)/cos(theta_accepted)
```

ct từ q hiện tại; góc accepted sau cap/slew. az_fb/axy_fb là proxy từ mô hình lệnh, **chưa** là gia tốc đo. Chỉ dùng airborne trong envelope ct/az/thrust slope. XY dùng A_eff từ final collective, chưa dùng A_req khi collective bị giảm. Residual roll/pitch/collective đáng kể ở allocation/slew chặn cộng error I XY; một bool chưa cho biết đầy đủ hướng khả năng lực thật.

### Hai nhịp, mỗi khoảng thời gian cộng một lần

Rate PID 250 Hz cập nhật I sau final với dt_rate. Velocity PI 50 Hz giữ a_raw/e_v giữa tick ngoài. Mỗi interval rate cộng `residual_integral+=(a_fb−a_raw_held)*dt_rate` và lưu cờ mất khả năng chấp hành. Tick ngoài nhận/xóa tổng một lần:

```text
I_next = clip(I + Ki*e_v_held*dt_outer + Kaw*residual_integral, ±Imax)
```

Kvp [1/s], Ki [1/s²], Kaw [1/s], I_a [m/s²]. Mất khả năng thì bỏ phần Ki*e, AW vẫn có thể tháo I. Năm tick 4 ms, a_raw=1,0/a_fb=0,5 m/s² cho residual_integral=−0,01 m/s; Kaw=2/s sửa −0,02 m/s². Error=0,2 m/s, Ki=1/s², dt_outer=20 ms cho +0,004; I đổi −0,016 m/s². Khi authority loss chặn Ki, đổi −0,020. Nhân mỗi tick với dt_outer sẽ cộng thời gian gấp năm. `ResidualWindow` chỉ minh họa cộng/nhận, scheduler/gating còn triển khai riêng.

**Thực hành 9.3 — final inverse và saturation.** Đầu vào: host replay; board không cánh khi scope PWM, log request/allocated/final/inverse/residual.

1. Kiểm ví dụ mixer và allocator/slew; inverse phải từ final.
2. Replay FF biết trước: total=PIDraw+FF, không giới hạn thì residual≈0 trừ quantization.
3. Replay 5×4 ms rồi nhận tại 20 ms; so −0,016 hoặc −0,020 khi Ki bị chặn.
4. Scope từng GPIO; kiểm ESC nhận 200 Hz/3V3. PWM 5 ms và rate 4 ms thêm phase/delay/overwrite vào budget đáp ứng.

Đạt khi final bounds/slew/units khớp backend. Sai nếu I tăng mãi khi collective hụt hoặc lấy inverse trước slew. Dừng bằng stop/đầu ngắt, sửa backend/AW trước thử lực.

## 9.5. Chế độ vận hành quyết định quyền điều khiển

Máy trạng thái (state machine) định quyền PID/observer/output; thao tác khi vào state chỉ chạy một lần. Không bật mọi PID lúc ground hay sau touchdown.

![State machine](../figures/09_mode_state.svg)

*Hình 9.4. Các chuyển chính. LAND lặp không vào lại state; KILL/fatal bỏ mọi ramp; touchdown bỏ quyền tăng motor.*

| State | Hành vi/bất biến | Chuyển chính |
|---|---|---|
| BOOT/DISARMED | stop trước sensor/network; phiên mới; reset I; không tự ARM | ARM rõ→PREARM |
| PREARM | kiểm ID/axes/voltage/link/calibration/timing, flat/stationary; auto cần range/flow verified | xác nhận liên tục→ARMED_IDLE; xấu→DISARMED/WHY |
| ARMED_IDLE | lưu W/origin/h_ground một lần; spool giới hạn; I=0 | TAKEOFF rõ; timeout/LAND/linkloss→stop |
| TAKEOFF_GROUND | h_sp=bottom hiện tại, vz_sp=0, I=0, no boost; ramp/moment giới hạn | lift confirmed→TRANSFER; no lift/unsafe→abort |
| TAKEOFF_TRANSFER | giữ q/z/vz/origin; preload từ effective; mở odometry eligible | tăng dần h_sp/quyền điều khiển→ALT_HOLD |
| ALT_HOLD | height, level/yaw tương đối; XY khi eligible | chế độ chọn/health hoặc LAND |
| LOCAL_HOLD | p_sp origin cố định; velocity/position trong quality/duration/bounds | flow/gap/budget xấu→level dần+LAND |
| LAND | lưu bottom h_sp lần đầu; giảm cao có giới hạn/êm; XY damping khi khỏe | approach/touchdown guards→TOUCHDOWN |
| TOUCHDOWN | latch, không PID/boost/mixer; từng motor chỉ giảm | stop→DISARMED |
| FAULT_LATCH | KILL hợp lệ/fatal IMU/nonfinite/extreme: stop ngay | reset, phiên mới và kiểm rõ |

Lift/contact không chỉ một height threshold: dùng demand, range change/velocity, debounce/contact/geometry. Đo h_bottom_ground vì đáy có thể cao hơn chân đáp. Ramps/timeouts/thresholds cần đo. ANCHORED chỉ khi extension chương 11 được kiểm, chưa tự enable từ enum.

**Health khác eligibility:** flow_data_ok dựa status/age/quality/model verified; xy_control_eligible thêm airborne/height/mode/bounds. Spool 3 s với flow khỏe: loss timer=0 dù XY bị chặn. WHY_HEIGHT_NOT_ELIGIBLE khác WHY_FLOW_LOST. Production không reset timer từ heartbeat invalid hoặc publish mới của cached sample.

**LAND lặp:** lần đầu lưu timestamp/phase/trajectory/preload; lần sau chỉ ACK, chưa reset elapsed/I/target/phase. Có thể nâng severity, không khởi tạo lại đường hạ. Reset timeout mỗi packet có thể làm LAND không kết thúc.

**Touchdown chỉ giảm:** `stop≤final_i_next≤final_i_previous` từng motor. Latch bỏ đường PID/boost/mixer; collective giảm chưa bảo đảm từng motor giảm. `TeachingModes` kiểm bất biến, chưa mô phỏng dynamics contact.

## 9.6. Emergency và failsafe

Lệnh thường qua queue hữu hạn. Callback KILL kiểm packet nhỏ với peer/length/magic/version/CRC/session/command, rồi release-store atomic kill_latched riêng. Rate tick acquire-load **trước** PID/allocator; stop bỏ slew. Queue thường đầy chưa làm rơi KILL. Sau callback hợp lệ, stop chậm nhất một period 4 ms+jitter đã đo; radio delivery/delay chưa được bảo đảm, cần đầu ngắt vật lý. Heartbeat/lệnh thường không xóa latch.

Host `TeachingModes` giả định packet đã validate/bool Python. Board phải dùng đúng callback API, validation bounded, memory ordering và scope latency; host PASS chưa chứng minh thời gian thực.

Threshold đề xuất ban đầu: heartbeat 20 Hz/linkloss 0,5 s; range/flow fresh 50 ms, invalid 0,10 s thì LAND, reacquire 0,2 s; coast≤0,10 s; IMU age>8 ms fatal. Chốt sau đo loaded schedule, chưa nới để che backlog. Reorder nav 10 ms không trì hoãn IMU.

| Lỗi | Ground | Airborne |
|---|---|---|
| Link loss | abort/stop | LAND nếu height/attitude còn tốt; không tự resume |
| Flow loss/gap/scale xấu | chặn auto-flight | chặn cộng error I XY, level dần rồi LAND |
| Range loss | chặn TAKEOFF | XYoff; aligned baro đủ confidence mới LAND tạm |
| BMP xấu/range tốt | báo giảm chất lượng | giữ range; policy có thể LAND |
| Cả hai nguồn height mất | abort | coast ngắn; blind descent giới hạn chỉ khi attitude/path đã thử; hết budget stop |
| IMU mất/nonfinite | stop/latch | stop ngay/latch vì chưa biết tư thế để hạ có điều khiển |
| Battery low/sag | chặn ARM | LAND theo ngưỡng chemistry/cell/load đã đo |
| Saturation/tilt kéo dài | abort | giảm demand/LAND nếu còn điều khiển; extreme fatal stop |
| Deadline miss | chặn prearm | một miss giữ I; lặp thì LAND nếu state còn tốt; fatal age stop |
| KILL | stop ngay | stop ngay, mất thrust có thể rơi; operator chủ ý |

Không giữ lastPWM vô hạn hoặc gọi ramp khi mất IMU là hạ có điều khiển. PWM_at_stop xác nhận lệnh điện, chưa chứng minh rotor dừng; chờ/quan sát spin-down trước lại gần.

**Thực hành 9.4 — replay mode trước có lực.** Đầu vào: host rồi firmware không cánh; event log session/seq/state/phase/WHY/time/final4.

1. Flow khỏe, ground spool>2 s: XY chặn nhưng không FLOW_LOST.
2. Lặp ARM/TAKEOFF, phiên cũ: không duplicate entry. LAND lặp giữ first timestamp/trajectory/I.
3. Queue thường đầy, valid KILL vẫn tới slot: scope next-tick stop bỏ slew. CRC/session sai chưa là KILL hợp lệ.
4. Touchdown với attitude demand cố tăng: từng motor chỉ giảm; LAND lặp không mở mixer.
5. Replay loss/deadline/nonfinite/reset/wrap ở output stop; kiểm WHY/severity/latch/config gates.

Đạt khi invariant/time/output đúng và KILL latency board được đo. Sai nếu flow khỏe abort, LAND reset timer hoặc output tăng sau touchdown. Dừng bằng stop/nguồn lực, sửa safety path trước bay.

## 9.7. Theo dõi một chu kỳ đầy đủ

Ví dụ hover gần phẳng, LOCAL_HOLD khỏe: h_bottom=0,90 m, vz_CG=0, p_W=(0,0), q identity, gyro=(0,0,0), target origin; v_W=(+0,30;−0,10) m/s. I/D history/trim/FF=0. Gain học: Kvp_xy=1/s, Kangle=5/s, Kp_rate=100 µs/(rad/s), Ki_rate=20 µs/rad, Kaw_rate=2/s, c_hover=1450 µs, k_c=20 µs/(m/s²), bounds 1100–1800 µs. Caps/slew chưa tác động; dt_rate=4 ms, dt_outer=20 ms.

| Stage | Kết quả | Kiểm |
|---|---|---|
| Safety/snapshot | KILL=false; data/eligibility/bounds tốt | safety trước control, snapshot nhất quán |
| XY PI | e_v=(−0,30;+0,10) → a_W=(−0,30;+0,10) m/s² | velocity/accel caps |
| Z | h_sp=h_bottom, v_rot=0 → az_req=0 | velocity inner tại CG |
| Gia tốc→góc | phi≈−0,010189 rad (−0,584°), theta≈−0,030572 rad (−1,752°) | tổng tilt dưới 5° đề xuất |
| Angle P | p_sp≈−0,050943; q_sp≈−0,152858 rad/s | rate/slew caps |
| Rate/collective | r≈−5,0943; p≈−15,2858; y=0; c=1450 µs | ct=1, proxy units |
| Mixer/round | allocated≈(1460,191;1470,380;1439,809;1429,620) → final=(1460;1470;1440;1430) µs | inverse sau round |
| Inverse | c=1450, r=−5, p=−15, y=0 µs | residual r≈+0,0943, p≈+0,2858 µs trong tolerance lượng tử hóa |
| AW | Iroll≈−0,003321; Ipitch≈−0,009943 µs; az_fb=0, A_eff=9,81 | af_fb=−0,30/al_fb=+0,10 nên XY residual=0; outer nhận window một lần |
| Output/log | final4 + time/terms/inverse/WHY | PWM 200 Hz có thể chưa phát xung mới |

Flow mất: bỏ nhánh LOCAL_HOLD khỏe, chặn error I XY/hạ cấp LAND. KILL: bỏ control/allocator, stop ngay. Final mất collective/roll-pitch đáng kể: inverse stage mới và authority bit chặn Ki XY. Log mode/health/final cùng lúc để giải thích đúng nhánh.

## 9.8. Tự kiểm tra và đáp án

1. Pitch+ tăng motor nào? **Sau M3/M4; trước tăng tạo pitch−.**
2. c_req=1750, inverse final=1550: zAW dùng gì? **1550 để suy az_fb bằng mô hình local đúng.**
3. Năm residual tick dùng dt nào? **dt_rate mỗi tick; outer nhận tổng một lần, error Ki dùng dt_outer.**
4. FF10+PID20, final30 không limit: residual? **0.**
5. LAND lần hai capture target mới? **Không; giữ timestamp/phase/trajectory/I, ACK hoặc tăng severity.**
6. Collective giảm đủ chứng minh touchdown? **Không; từng final_i chỉ giảm, bỏ mixer.**
7. Queue đầy được rơi KILL? **Không; slot atomic riêng, next tick bỏ slew. Radio delivery vẫn có giới hạn.**
8. Ground chưa height eligible, flow khỏe: timer loss tăng? **Không; health riêng eligibility.**
