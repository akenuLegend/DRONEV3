# Review chéo thiết kế — Khảo sát B

Ngày: 2026-10-01. Reviewer: `audit_control`, `gpt-6.1-sol` / `xhigh`. Đầu vào đã đọc: toàn bộ `DESIGN.md` draft v0.9; `working/AUDIT_HARDWARE.md`, `working/AUDIT_CONTROL.md`; source main/hold/sender/cali đã khảo sát. Chỉ ghi file review này; không sửa DESIGN hoặc firmware.

**Kết luận cuối: PASS — design analysis, cho phép freeze để viết sách.** Đã đọc lại sửa R01–R06 trên đĩa, cùng clarification R07 về reorder navigation không trì hoãn IMU. Không còn blocker về frame, dấu, datum, unit, timeline, AW hay mode trong baseline đã mô tả. Các số đo/gain/ESC/nguồn/latency/anchor vẫn là needs measurement; không cần chờ bay để viết sách. Đây là PASS thiết kế/phương trình, không kiểm chứng build ESP32, hardware hoặc bay.

Bản review: DESIGN draft v0.9 sau amendment, SHA256 `F6441D581A0E1E62EA2A49D63D1FD9EED211BFFD6C1F6B7E759780C6E1BAC9C8`. Đổi nhãn thành v1.0 và polish văn bản sau review được phép nếu không thay hợp đồng kỹ thuật; thay phương trình/kiến trúc cần review lại phần ảnh hưởng.

## 1. Những phần đã kiểm và nhất quán

| Phần | Kết luận kiểm tra | Locator |
|---|---|---|
| Hardware/pins/power | Các chân active khớp source; nguồn được vẽ có điều kiện theo module/board/cell thật, không dùng netlist sai làm wiring chắc chắn; BMP3xx/MTF variants/chip dispatch được phân biệt | DESIGN §2; AUDIT_HARDWARE §3, §4, §5; hold source `drone_alt_hold_1m.ino:40`, `:46`, `:52`, `:55` |
| FLU/SO(3) | x trước/y trái/z lên là thuận tay; R_BS=[[0,1,0],[-1,0,0],[0,0,1]] có det+1 và orthogonal; cùng phép quay áp accel/gyro; pitch+ nose-down, roll+ right-down, yaw+CCW nhất quán với RzRyRx | DESIGN §3 |
| Static gravity / translational thrust | a_B/g=R^T e_z có near-level a_x≈−gθ,a_y≈+gφ; horizontal thrust acceleration lại a_f≈+gθ,a_l≈−gφ. Thiết kế phân biệt hai đại lượng, không dùng accel gravity như horizontal world acceleration | DESIGN §3, §6.2 |
| Complementary quaternion | epsilon=cross(a_unit,g_pred) có dấu hồi phục; q tensor omega là body-rate propagation của body→world. Yaw không thành absolute heading từ gravity | DESIGN §4.2 |
| Sensor geometry | Formula h_bottom=−range·e_z^T R b−e_z^T R r_SB đúng geometry đo range tới plane ngang; aligned case=(range−d_sb)ct. Needs measurement được nêu rõ | DESIGN §4.3 |
| Flow | Scale theo sensor height, không bottom height/target; range cùng frame, gyro rotation compensation cần fixture; lever-arm trừ omega×r_sensor; near-level approximation có giới hạn tilt/vz | DESIGN §4.4; AUDIT_HARDWARE §5–6 |
| Alpha-beta | α=1−λ²,β=(1−λ)² cho constant-dt error matrix trace2λ,detλ²; đúng double poleλ, không tự Kalman optimal | DESIGN §5.2 |
| XY / yaw observability | Relative flow/gyro không đo position/yaw tuyệt đối; gap lớn invalidates XY, không first-lock rebase hay đóng băng số rồi tuyên bố recover physical point | DESIGN §1.1, §5.3, §8; source `drone_alt_hold_1m.ino:3356`, `:3562` là counterexamples được tránh |
| Acceleration→attitude | θ=atan2(a_f,A),φ=−atan2(a_l,sqrt(A²+a_f²)); inverse a_f=A tanθ,a_l=−A tanφ/cosθ đúng, ví dụ forward acceleration cho nose-down dương | DESIGN §6.2 |
| Mixer moment signs | FLU τx=yF,τy=−xF; front motor increase tạo pitch âm, CW rotor reaction CCW tạo yaw dương; matrix và inverse đúng | DESIGN §7.1 |
| Mixer allocation | Scale RP span trước, intersect yaw feasible intervals, collective interval rồi final clamps/slew. Đây là policy implementable, tránh sai thứ tự saturation | DESIGN §7.2 |
| Mode safety | Explicit ARM, idempotent LAND ý định, hard KILL/fatal stop, touchdown monotonic per-motor, measured fault thresholds; không giữ ramp1.5s khi IMU mất | DESIGN §8; AUDIT_CONTROL C01/C04 và §5 |
| Health vs eligibility | Lost-data timer không tăng vì ground suppression/low height; tránh false flow-loss C01 | DESIGN §8.1; source `drone_alt_hold_1m.ino:3327`, `:3257`, `:3789` |
| Validation boundary | Không lấy claims build/model/bay lịch sử làm current acceptance; gains/plant/supply/delay cần đo; host examples khác firmware | DESIGN §1.2, §9.2, §10, §12 |

Các check host độc lập đã chạy, không ghi firmware: R_BS det/orthogonality; alpha-beta trace/determinant ở dt5/10/20/40ms; 10.000 case acceleration-angle forward/inverse; 10.000 case mixer/inverse; correction-cross sign với estimated roll dương và actual level; thêm 10.000 case geometry CG↔đáy và identity derivative rotational lever-arm sau R03. Các check algebra **PASS**; không phải mô phỏng plant hoặc thiết kế đã bay.

## 2. Issue yêu cầu sửa trước freeze

### R01 — Timeline state/stream và frame ARM chưa đủ xác định

**Mức:** blocker. **Locator bản đầu:** DESIGN §5.1 (lines201–203), §4.1, §1.1/§3.

Một `t_last` chung cộng rule `t_sample<=t_last` sẽ làm event range/flow cùng timestamp của một MTF frame loại lẫn nhau; delayed range/flow cũng có thể bị IMU/BMP khác tiến timeline trước. "Ordered events" cần finite reorder/watermark và late policy cụ thể. W aligned heading tại ARM nhưng q có từ boot cần transform đồng bộ, không zero scalar yaw rồi giữ quaternion/history khác frame.

**Phương án đã gửi/chủ trì chọn:** `t_h`, `t_xy`, `t_imu` riêng; per-stream sequence/time dedup; consume MTF paired-frame rồi update hai state riêng cùng timestamp; BMP alignment không tiến t_h khi range primary. Reorder watermark có finite lag đo/khởi điểm đề xuất; late-drop theo state liên quan, age vẫn gồm delay. Giữ q_EB continuous; capture ψ_arm, R_WB=Rz(−ψ_arm)R_EB; history/body vectors transform nhất quán. Queues overflow làm health/gap visible.

**CLOSED:** đã đọc bản sửa và polished §5.1, `DESIGN.md:203`, `:205`, `:207`, `:209`. Same-timestamp paired-frame, per-state/per-stream ordering và ARM q_E→W transform rõ. Literal newline đã sửa. Xem thêm R07.

### R02 — KILL chưa có đường bảo đảm vượt normal queue overflow

**Mức:** blocker. **Locator bản đầu:** DESIGN §4.1 line140 và §9.3 line408.

Callback chỉ enqueue vào bounded normal queue không thể bảo đảm KILL tới atomic mailbox nếu queue đã đầy. Không được hứa queue-independent KILL nhưng decoder chỉ nằm trong worker phía sau queue.

**Phương án đã gửi/chủ trì chọn:** callback check bounded fixed-small packet peer/len/magic/version/CRC/session/command; valid KILL release-store atomic latched slot riêng. Rate tick acquire-load trước control/allocator; pulse_stop bypass slew. Normal commands enqueue/counters riêng. Guarantee local tối đa next rate tick+jitter sau callback, không guarantee radio delivery; có đầu ngắt nguồn vật lý.

**CLOSED:** đã đọc §9.3, `DESIGN.md:443`, `:445`: callback đường KILL riêng, bounded validation, release/acquire latch, next-rate-tick stop bypass slew, radio-delay boundary và đầu ngắt vật lý rõ. Literal newline đã sửa.

### R03 — Height/vz điểm đáy khác vertical plant acceleration tại CG

**Mức:** blocker. **Locator bản đầu:** DESIGN §4.3, §5.1–5.2, §6.1/§6.3, §8 transfer/preload.

Observer ban đầu lưu h_bottom và derivative của điểm đáy. Nhưng thrust model k_c=m/(dT_total/dc) và az trong collective là gia tốc CG. Khi thân quay, derivative điểm đáy có thêm lever-arm term; cùng tên vz/az làm hai datum bị trộn. Đồng thời ground reference không mặc định zero nếu điểm chuẩn đáy nằm phía trên chân đáp contact.

**Phương án chủ trì chọn A:** body origin=CG; observer z_CG/vz_CG. Range measurement `z_CG=h_sensor−e_z^T R r_sensor_B`. Derived `h_bottom=z_CG+e_z^T R r_bottom_B`, `vz_bottom=vz_CG+e_z^T R(omega_B×r_bottom_B)`. Position P dùng bottom error tạo vz_bottom_sp; đổi `vz_CG_sp=vz_bottom_sp−rotational_bottom_velocity` trước inner PI. Baro align tới z_CG; snapshot/gains/preload/logger phải cùng datum. h_ground đo geometry/reference thật, không tùy ý đặt0.

**CLOSED:** đã đọc §5.1–5.2/§6.1, `DESIGN.md:203`, `:213`, `:250`, `:252`, `:264`. Observer tại CG, clearance/velocity đáy derived, target velocity conversion và baro datum cùng CG đã nhất quán. Check host geometry/velocity identity PASS.

### R04 — "Initobs" ở liftoff có thể reset một observer đang theo dõi chuyển động

**Mức:** required clarification. **Locator:** DESIGN §8 row TAKEOFF_TRANSFER bản đầu line326, §5.2 và §8 LAND.

"Initobs" mơ hồ có thể khiến author reset vz=0 khi drone đã leo, vừa thay source vừa đổi state. Liftoff chỉ nên mở authority/init controller, bảo toàn q/h/vz đang valid. XY origin giữ ARM nhưng integration cần timestamp/first sample rõ tại thời điểm enable; không nối trapezoid xuyên ground interval không được quan sát. LAND lặp phải giữ first landing timestamp, phase, target trajectory và integral/preload; không reset timeout.

**Phương án:** preserve running observer/q; preload PI từ output effective, initialize eligible odometry start time; giữ mission origin. LAND duplicate ACK trạng thái, không re-entry side effects.

**CLOSED:** đã đọc §8, `DESIGN.md:359`, `:366`, `:368`: preserve q/z/vz, init odometry timestamp/preload controller, không reset observer vz0; repeated LAND không reset phase/first timestamp/trajectory/I/sp.

### R05 — AW phải dùng actuator stage/units thống nhất, không biến feed-forward thành residual

**Mức:** blocker. **Locator:** DESIGN §6.1–6.4, §7.1 final inverse.

XY feedback ban đầu dùng A_req=g+az_request với accepted angles. Khi collective bị allocator hy sinh, nó không còn là acceleration proxy đạt được theo final command. Ngoài ra inverse sau trim/FF trừ trực tiếp PID u_raw sẽ tạo residual khác0 ngay cả khi allocator không saturate, nếu một moment feed-forward/trim có chủ ý chưa được trừ.

**Phương án chủ trì chọn:** baseline motor trim/momentFF=0 và cân CG trước. Nếu thêm FF: residual=`u_eff−u_request_total`, hoặc feedbackPID=`u_eff−knownFF` trước trừ PIDraw. XY inverse dùng A_eff=g+az_fb từ final collective cùng interval, accepted angles sau cap/slew; freeze XY I nếu persistent significant PR/collective residual từ saturation/slew. Nội dung phải gọi đây là model/proxy command, không gia tốc/thrust đo. z/rate/XY I dùng own actual dt và unit đúng; final inverse là sau round/clamp/slew/output blend.

**CLOSED:** đã đọc §6.1–6.4/§7, `DESIGN.md:268`, `:290`, `:296`, `:308`, `:311`, `:329`, `:341`. A_eff từ c_eff cuối; XY I freeze khi significant PR/collective residual, không claim directional authority từ boolean; baseline trim/FF0 và future FF subtraction rõ. Khi viết code, retained/interval feedback giữa outer50Hz và allocator250Hz phải dùng đúng own dt, không double-integrate.

### R06 — Anchor frame/yaw correction chưa đủ contract để viết chapter11/mã

**Mức:** required clarification cho extension, không ép chọn hardware chưa có. **Locator:** DESIGN §5.4 và §1.1/§8 final mode.

Frame_id đơn lẻ không xác định transform room frame→W. Pose marker phải chuyển về CG; yaw innovation phải áp vào quaternion/frame/historical velocity consistent, không chỉ sửa scalar ψ. "Capture p_sp khi entry" cần phù hợp finalmode chọn trước ARM và giữ điểm mission.

**Phương án gửi chủ trì:** known/calibrated T_WA, covariance diagonal units[m²,m²,rad²], anchor healthy trước ARM khi chọn ANCHORED. Capture p_sp từ pose CG tại ARM/fixed mission frame, giữ qua correction/recovery. Apply yaw innovation tại pose time vào R/q bằng proper left yaw rotation cùng frame và history/replay; nếu latency không trong budget thì reject/require replay riêng. Không tự gọi code local là runnable anchored estimator.

**CLOSED:** đã đọc §5.4, `DESIGN.md:238`, `:242`, `:244`: T_WA/covariance units, pose marker→CG, fresh anchor trước ARM, capture mission setpoint cố định, quaternion/history correction và latency/replay requirement rõ. Extension vẫn conditional, không giả hardware hoặc runnable anchored estimator đã có.

### R07 — Reorder navigation không được làm IMU luôn vượt fatal age

**Mức:** required clarification được phát hiện khi reread cuối. **Locator:** DESIGN §5.1 so với §8.2/§9.1.

Nếu giữ IMU trong reorder window10ms, quy tắc IMU age>8ms sẽ luôn fail. Bản cuối ghi rõ reorder chỉ dùng range/flow/BMP/anchor navigation events; Core1 IMU/q/rates/history update ngay theo acquisition timestamp, nav dùng history tại sample time.

**CLOSED:** `DESIGN.md:207`, `:376`, `:416`; hai chính sách timing không còn xung đột. Các số10/8ms là proposed, phải đo và cấu hình qua manifest.

## 3. Lưu ý implementation/test bắt buộc trong handoff

- Bound/rate/freshness numbers trong §8.2 là proposed, phải là manifest parameters và replay đúng; hết dữ liệu theo sample age/accepted validity, không reset timer từ publication hoặc packet invalid. Controller eligibility không được dùng làm measurement health.
- Cấp local cần đo bias, rotation compensation, height scale và floor/illumination. Gap lớn invalidate estimate; giữ một số p cuối không khôi phục physical displacement. Không nghiệm thu bằng chính odometry.
- Allocation residual theo final command là proxy PWM/moment, chưa actual RPM/thrust. PWM200Hz và controller250Hz có overwrite/latching delay; tính vào margin và đo backend. Cân CG/motor matching trước inverse local plant model.
- Distinguish `stop_commanded/PWM_at_stop` với rotor physical stopped nếu không có RPM sensing. Cho tải log cần motor-output stop state rõ, và thao tác gần cánh chờ spin-down quan sát thực; word FAULT/TRIPPED không chứng minh motor dừng.
- Source hardware pin map chỉ verify-code; photo/Fritzing part không xác nhận voltage/KV/cell/ESC200Hz. Board GPIO34 divider là proposed, đúng ratio và calibrated range theo battery full voltage thật.
- Test trước sách/mã: full healthy-flow slow-spool >2s; paired-frame same timestamp; reordered streams; sensor clock reboot/wrap; q_E→W ARM with nonzero yaw; source switch range/baro; all-cascade saturation/FF residual; duplicate LAND/KILL with full normal queue; touchdown each final motor monotonic. Build/bench/flight vẫn do người dùng thực hiện với gates của manual.

## 4. Kết luận và phạm vi PASS

Đã reread R01–R07 trên DESIGN cuối và kiểm không còn mâu thuẫn state/frame/unit/mode ảnh hưởng baseline. **PASS — design analysis.** Chủ trì/root có thể freeze v1.0 rồi giao tác giả theo ownership. Các note implementation/test ở mục3 phải vào handoff/code review; spacing và diễn đạt còn lại thuộc polish của chủ trì/biên tập, không ngăn freeze kỹ thuật.

PASS không có nghĩa firmware đã build, đã bay hoặc tham số đã tune. Tác giả viết theo bản frozen, giữ các flags needs measurement và conditional anchor; mã host chỉ minh họa các phép tính đã kiểm. Không tự thay firmware gốc hoặc đưa hằng source cũ thành bộ flight parameters được xác nhận.
