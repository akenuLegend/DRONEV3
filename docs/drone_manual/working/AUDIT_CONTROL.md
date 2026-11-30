# Khảo sát B — điều khiển, thời gian, chế độ và log

Ngày khảo sát: 2026-10-01. Phạm vi: đọc source hiện có, so sánh `main`, `.bak`, `hold`, sender, sketch calibration và tài liệu liên quan. Không sửa firmware; không nạp, chạy motor hoặc thực hiện bay. Chỉ tạo báo cáo này. Model/effort theo phân công: `gpt-6.1-sol` / `xhigh`.

Quy ước bằng chứng: **CODE** = hành vi tìm thấy trực tiếp trong source; **LOG** = giá trị trong các dòng trích của báo cáo cũ, chưa có phép đo độc lập; **SUY LUẬN** = hệ quả của đường chạy/công thức; **CẦN ĐO** = chưa có dữ liệu xác nhận phần cứng. Các kết luận về source không chứng minh bản đó đã được nạp hoặc đã bay.

Để dẫn nguồn gọn, các ký hiệu sau luôn chỉ một file cụ thể:

- `H:<line>` = `drone_alt_hold_1m/drone_alt_hold_1m.ino:<line>`.
- `M:<line>` = `main/drone_espnow_final/drone_espnow_final.ino:<line>`.
- `B:<line>` = `main/drone_espnow_final/drone_espnow_final.ino.bak:<line>`.
- `S:<line>` = `drone_alt_hold_1m/sender_1m/sender_1m.ino:<line>`.
- `L:<line>` = `drone_alt_hold_1m/FLIGHT_LOGS_ANALYSIS.md:<line>`.

## 1. Kết luận kiến trúc cần xử lý trước tuning

### C01 — Bộ đếm mất flow tăng cả khi hold chủ động bị khóa; mặc định TAKEOFF có thể bị hủy trước liftoff

**CODE:** `updatePositionHold()` đặt `flowOk = !suppressHold && ...` rồi tăng `positionFlowLostS += dt` nếu `flowOk=false` (`H:3327`, `H:3331`). `runFlightControl()` truyền `groundTransition=true` trong toàn bộ TAKEOFF chưa xác nhận liftoff (`H:3763`, `H:3789`). `updateAltitudeSafety()` gọi `startLanding(true,"mat flow qua 1.5s")` nếu bộ đếm vượt 1,5 s khi TAKEOFF/ALT_HOLD (`H:3257`). Fresh flow thực tế không ngăn nhánh này.

**SUY LUẬN đã kiểm đường chạy trên host:** ARMED_IDLE bình thường ở 1050 µs (`H:3222`, `H:2544`). Ramp đầu 200 µs/s phải lên 1380 µs mới được phép đánh giá liftoff (`H:145`, `H:147`, `H:3545`, `H:3576`). Chỉ riêng tới mốc đã mất `(1380-1050)/200 = 1,65 s`; còn cần điều kiện liftoff liên tục 0,15 s (`H:151`, `H:3553`). Trong khi đó timer "mất flow" đã tăng do suppression từ tick đầu. Trace float32 với dt=4 ms, giữ flow khỏe và ground mode, tới tick 377 (~1,508 s) nhánh safety kích hoạt; ga mới ~1350,8 µs, chưa đạt gate 1380. Đây là mô hình đường chạy lấy hằng số source, không phải chạy firmware hoặc kiểm chứng bay. Nếu dt bị clamp/stall hay đầu vào khác, thời điểm chính xác thay đổi; lỗi trộn suppression với sensor loss vẫn tồn tại.

**Đề xuất:** tách `flow_measurement_valid`, `horizontal_hold_eligible`, `hold_active` và timer mất đo. Chỉ tăng mất flow vì measurement stale/bad trong chế độ có nhu cầu đo; không tăng do thấp hơn độ cao enable, ground suppression hay touchdown. Mô phỏng nguyên chuỗi ARM→TAKEOFF→liftoff với flow luôn khỏe phải nằm trong cổng kiểm tra trước tuning. Không sửa PID để che false failsafe này.

### C02 — Mốc vị trí hiện tại bị tạo lại ở ba thời điểm

**CODE:** tạo mốc sau calibration (`updateHorizontalOdometry`, `H:3278`), reset x/y và yaw reference khi liftoff (`altitudeThrottle`, `H:3562`), rồi reset x/y lần nữa khi hold khóa đầu tiên (`updatePositionHold`, `H:3356`). `POS_HOLD_MIN_ALT_M=0,25 m`, confirm=0,10 s (`H:278`, `H:263`). Vì vậy điểm bị giữ sau khóa đầu có thể khác điểm calibration và khác điểm liftoff.

Comment `H:3269`/`H:3866` và README `drone_alt_hold_1m/README.md:130` vẫn nói giữ mốc calibration cả phiên. `POSITION_HOLD_HEIGHT_NORMALIZATION.md:58` nói không âm thầm tạo mốc mới. Đây là mâu thuẫn được chứng minh giữa contract tài liệu và source; không phải bằng chứng lỗi sensor.

**Đề xuất:** DESIGN cần chọn rõ mốc mission, ví dụ capture khi người vận hành xác nhận TAKEOFF trên mặt phẳng; bảo toàn mốc khi enable/recover hold. Nếu deliberately recapture tại liftoff/first lock, phải ghi trạng thái và sự kiện; tuyệt đối không diễn giải odometry reset như drone đã quay về điểm cũ.

### C03 — Gyro rate và AHRS không dùng cùng phần bias trực tuyến

**CODE:** `estimateAttitude()` trừ bias khởi động từ gyro ở `H:3164`; Madgwick còn trừ `m->bx/by/bz` trong `madgwick_update` (`H:912`). Nhưng pitchRate, rollRate và yawRate lấy trực tiếp `gcx/gcy/gcz` trước phần online bias (`H:3188`, `H:3197`). `yawHeading` tích phân yawRate này (`H:3202`).

**SUY LUẬN:** rate feedback/yaw heading có thể còn bias mà AHRS đã học; không được mô tả toàn bộ state đã hưởng cùng online bias. Chưa có số đo để khẳng định độ drift hoặc đây là nguyên nhân chính của log lịch sử. Đề xuất một contract gyro đã hiệu chỉnh bias, dùng nhất quán cho propagation và rate control; lưu cả bias và residual để phân biệt estimator với controller.

### C04 — Normal mixer thay đổi collective; touchdown hiện tại vẫn có authority tư thế

**CODE:** `motor_mix()` scale PR, reserve yaw, rồi dịch `base` lên/xuống theo headroom (`H:2022`, `H:2049`, `H:2066`). Collective trung bình đầu ra có thể khác throttle yêu cầu. `altitudeThrottle()` chỉ nhận flags từ mixer tick trước (`H:3682`), không có requested-versus-achieved collective residual. Angle boost được áp trước mixer (`H:3827`).

**CODE:** `TOUCHDOWN_DETECTION` giảm collective nhưng vẫn chạy attitude PID/mixer (`touchdownThrottleCommand`, `H:3501`; `runFlightControl`, `H:3785`, `H:3794`, `H:3827`). Vì normal mixer có thể nâng base để giữ motor thấp không xuống dưới 1050, từng motor không được bảo đảm giảm đơn điệu trong pha này. Chỉ `MOTOR_RAMP_DOWN` mới nội suy trực tiếp từng motor (`H:3519`).

README `drone_alt_hold_1m/README.md:141` và `docs/TAKEOFF_LANDING_DESIGN.md:123` mô tả touchdown bỏ quyền mixer và từng motor chỉ giảm; contract đó không đúng source hiện tại. Chưa chứng minh source hiện tại gây nảy sàn; cần mô hình integrated estimator/controller/mixer và phép đo mặt đất. Thiết kế mới cần explicit touchdown latch và chính sách motor sau contact, không hứa monotonic output khi vẫn cho mixer quyền tăng.

## 2. Các phiên bản và luồng thật

| Bản | Luồng điều khiển được thấy | Khác biệt quan trọng | Bằng chứng |
|---|---|---|---|
| `.bak` | IMU→Madgwick→góc P→rate PID→mixer→PWM | Không đo z/x/y; auto-arm; throttle số ASCII; band cố định ±100 µs; scale đồng thời PRY; mất link chỉ báo | `B:199`, `B:245`, `B:699`, `B:1127`, `B:1195`, `B:1342` |
| `main` | Cùng cascade IMU/attitude; yaw angle hold thêm; throttle profile hở vòng | Profile bật thật `ENABLE_THROTTLE_PROFILE=1`; 1300→1470 trong 1 s rồi dao động1470–1480; PID output limit bị ghi theo throttle band | `M:33`, `M:130`, `M:1199`, `M:1288`, `M:1896` |
| `hold` | IMU/attitude độc lập + MTF/BMP task→state z/vz/flow→z P/vz PI và x/y P/velocity PI→attitude setpoint→mixer | Explicit ARM/TAKEOFF/LAND/KILL; source hiện tại ALT_TARGET=0,80m, hover1495, configA41F1122; có các lỗi đường chạy C01–C04 | `H:104`, `H:119`, `H:141`, `H:2497`, `H:3273`, `H:3321`, `H:3534`, `H:3742` |
| `sender_1m` | Serial command→binary ESP-NOW; telemetry→status text→LittleFS | Heartbeat200ms, action lặp1,2s; target80cm gửi trong packet nhưng FC dùng hằng ALT_TARGET, không nhận target động | `S:22`, `S:26`, `S:251`, `S:281`, `H:2433`, `H:2497`, `H:3605` |
| `cali` | ESC endpoint2000→1000 rồi tự lặp sweep1000–1400 | Utility hiệu chuẩn, không IMU/flight hold; thứ tự biến pin13/26/27/14 khác flight nhưng cùng tập chân | `main/cali/cali.ino:13`, `:116` (`setup`), `:136` (`allocateTimer`), `:179` (`loop`) |

`main` tự nói rõ throttle profile là vòng hở, không có cảm biến cao độ và không giữ được cao độ (`M:1187`). Vì vậy nhận định "main chỉ cất cánh" là mô tả chủ project chưa được xác minh bay; điều chứng minh được là main chỉ phản hồi attitude/rate và phát collective hở vòng.

**Main arming/link:** `armConditionsMet()` không yêu cầu link (`M:1047`); đủ bình ổn 3 s thì tự ARM (`M:1068`). `updateThrottleAndLink()` chỉ báo mất radio và giữ HOVER (`M:1298`), profile vẫn có thể tiếp tục. Đặt throttle≤1100 nhả profile vĩnh viễn nhưng chỉ giảm theo slew, không DISARM/KILL (`M:1204`, `M:1251`). ASCII `strtol` không kiểm hết phần đuôi, và refresh watchdog trước validate nội dung (`M:1138`, `M:1155`). Các hành vi này phải thay bằng command/state rõ trong thiết kế mới.

**Main PID/mixer:** anti-windup chỉ theo giới hạn PID (`M:522`) và I relax; yaw gate theo mixer clipping nhưng PR không nhận feedback scale/clamp (`M:1005`, `M:1906`). Hằng `RATE_OUT_LIMIT=120` bị thay bởi band khi band đổi (`M:1292`), không phải giới hạn thực bất biến. Hold đã sửa giới hạn PR=min(band,120), yaw=min(band,70) (`H:2627`). Không sao chép gain/bound từ bản cũ như bộ giá trị đã tune.

## 3. Trục, dấu, đơn vị và toán điều khiển

### Trục hiện hành, có điều kiện hình học

`MPU_MOUNT_Y_FORWARD=1` (`H:298`, `M:181`). Nếu chip thật +Y chỉ mũi và +Z hướng lên, hệ chip suy ra +X về phải. Source không thay thế phép kiểm tra hướng chip/motor thực.

| State/command source | Quy ước suy từ phương trình | Mixer khi command dương | Nguồn |
|---|---|---|---|
| pitch = atan2(gvy,...) | Góc nose-up, pitchRate=gx | M1/M2 trước tăng, M3/M4 sau giảm | `H:3186`, `H:3188`, `H:2038` |
| roll = atan2(-gvx,gvz) | Góc right-down, rollRate=gy | M1/M4 trái tăng, M2/M3 phải giảm | `H:3187`, `H:3189`, `H:2038` |
| yawRate=gz; heading tích phân | Positive CCW nhìn từ trên nếu +Z chip lên | CW M1/M3 tăng, CCW M2/M4 giảm; moment phản lực sẽ CCW nếu nhãn quay thật đúng | `H:3199`, `H:3202`, `H:2061`; nhãn motor `H:7` |

Bảng chỉ chứng minh công thức tự nhất quán với giả định hình học. Không kết luận mixer đã kiểm chứng từ comment `M:189` "da kiem chung bay that". Thiết kế FRD/NED với yaw dương CW phải có transform chip→body và đổi dấu yaw/mixer tương ứng; không giữ nguyên `MIX_YAW_SIGN` mà đổi tên hệ trục.

**Đơn vị:** acceleration raw g, gyro deg/s (`H:993`, `H:994`), quaternion propagation nhận rad/s (`H:3180`), góc/setpoint deg, controller output µs. `pid_compute()` lưu accumulator `integral=∫error dt` (`H:825`): với rate error deg/s thì accumulator có đơn vị deg; I contribution thật là `ki*integral` (`H:827`). `telemShared.iPitch/iRoll/iYaw` gửi accumulator chứ không gửi đóng góp µs (`H:2667`). Pitch/roll bound20deg×Ki0,40 chỉ cho I contribution tối đa8 µs, không phải20 µs. AltitudeIntegral đã gồm Ki và có đơn vịµs (`H:3690`, `H:2718`); positionIntegral đã gồm Ki và có đơn vịdeg (`H:3392`). Manual phải phân biệt ba cách lưu này.

**Rate controller giữ được:** D lấy trên measurement (`H:809`); conditional integration theo saturation PID và mixer tick trước (`H:814`); relax I khi angle error lớn (`H:890`); freeze I trong ground/transfer/touchdown (`H:3792`). Mixer chỉ cho biết clipped boolean nên không biết chiều residual; hiện tại chỉ cho I thu nhỏ khi clipped (`H:820`). Position I chỉ xét trần tilt riêng mỗi trục, không nhận việc attitude/mixer không đạt command (`H:3390`). Hệ mới cần anti-windup truyền từ giới hạn thực qua cascade.

**Angle controller:** `sqrt_controller()` tạo braking profile rate theo angle error, có giới hạn `|error|/dt` (`H:852`). `ANGLE_ACCEL_MAX` là tham số đường cong, không bảo đảm gia tốc góc đo hoặc chênh desired-rate giữa hai tick được slew. Không dạy rằng hằng này tự chứng minh gia tốc thực đã bị giới hạn.

**Altitude controller thật:** `z P → vz_sp` clamp và slew (`H:3663`), `vz PI → corr µs` (`H:3678`), cộng hover feed-forward và PWM slew (`H:3693`, `H:3733`). Không có D altitude hiện hành; `corr` không phải toàn bộ PID bốn motor. Trước lift, zsp theo measurement và integral=0 (`H:3586`); sau lift zsp tăng đơn điệu (`H:3605`). TAKEOFF dưới target cuối ép vz_sp không âm để không quay lại setpoint trung gian (`H:3670`). Landing reset integral và giữ throttle slew state hiện tại (`H:2360`). Những thay đổi này là cấu trúc source, không chứng minh đã dập oscillation lịch sử.

**Position controller thật:** tích phân flow body đã rotate theo yaw reference (`H:3289`), P position tạo velocity vector có norm cap (`H:3374`); rotate target về body (`H:3383`), velocity PI tạo tilt, quality và authorityScale giảm lệnh, slew góc (`H:3388`, `H:3403`). Trần3,5° clamp từng trục có thể tạo norm tilt xấp xỉ4,95° ở đường chéo; không mô tả là vector tilt cap3,5°. Trần velocity0,35m/s là vector cap thật. Optical flow/yaw tương đối không cung cấp vị trí tuyệt đối lâu dài; outage đóng băng x/y sau freshness window, không biết displacement trong outage (`H:3287`). Return-to-old-estimate không chứng minh return-to-old-physical-point.

## 4. Timing, lọc và data age

| Quan sát | Bằng chứng source | Ý nghĩa/giới hạn |
|---|---|---|
| Schedule IMU1000Hz, average4 sample→control250Hz | `H:107`, `H:1038`, `H:3902`; `M:145`, `M:1983` | Là nominal; không thấy log current binary xác nhận đạt nhịp |
| `nowUs` lấy trước I2C read | `H:3903`, `H:3916`, `H:3926` | dt giữa điểm bắt đầu sample thứ4, không timestamp sensor capture; không log tuổi IMU mẫu |
| dt thực unsigned delta rồi clamp0,5–50ms | `H:3835` | Timer/integration dùng dt clamp; stall>50ms bị coi50ms. `millis()` link/mission timer vẫn wall-time, nên không thống nhất khi overrun lớn |
| Late hơn một sample bỏ nhịp | `H:3906` | Tăng overruns, không có control deadline watchdog; không nên tự kết luận đã có deadline failsafe |
| `loopHz=ctrlCount` sau interval≥1s | `H:3884` | Không chia count cho interval thực; một interval quá1s có thể hiển thị sai average Hz. Chỉ đếm tick có imuMean, không execution deadline |
| Failure count50 ở1000Hz | `H:135`, `H:3920` | Nominal50ms, nhưng I2C timeout5ms và scheduling delay kéo dài wall-time; không phải timeout đúng50ms (`H:3019`) |
| Gyro PT2, accel PT1 | `H:3047`, `H:3049`, `H:3050`, `H:762` | PT2 là hai PT1 nối tiếp cùng cutoff30Hz, không phải Butterworth30Hz; cutoff toàn chuỗi khác tham số một stage. D low-pass25Hz thêm trễ (`H:809`) |
| Sensor task core0/prio2, radio nhận prioritymax, telemetryprio1 | `H:58`, `H:76`, `H:95`, `H:1895`, `H:2758` | Đa core không tự đảm bảo deadline; phải đo latency/backlog worst case với radio và BMP thật |
| Cached snapshot/seqlock, publish-stale100ms | `H:1856`, `H:3842`, `H:3845` | Giữ last coherent snapshot khi đọc collision; gate stale theo publishedMs, chưa thể phân biệt mọi measurement timestamp/fusion delay |
| Odometry tích phân cached velocity250Hz | `H:3295` | Zero-order hold theo dt control; không phát hiện displacement mà sensor bỏ lỡ. Age/freshness không tương đương end-to-end latency |
| Telemetry sat16 counters/maxima | `H:2639`, `H:2720` | Truncates/saturates65535; duration mất phân giải khi vượt65,535ms, counter không còn tăng sau saturation trong representation |

Sample-mean4 có thể giảm rung nhưng muốn coi là anti-alias đủ phải xác nhận sample clock thật và sensor ODR; boxcar không bảo vệ khỏi mọi tần số rung. Failsafe/tracking gain phụ thuộc tổng delay estimator→controller→PWM→plant, không chỉ `CONTROL_HZ`. Source chỉ đo startup I2C50 lần (`H:3027`); chưa có số đo motor-on/worst-case trong repo. TEST_PLAN `docs/TEST_PLAN.md:232` có hướng đo interference, phù hợp giữ lại sau khi cập nhật source/version/values.

## 5. Chế độ và failsafe hiện tại

| Trigger | Hành vi source hiện tại | Nguồn |
|---|---|---|
| Boot | Idle1000 trước task; không auto-arm | `H:2974`, `H:3120` |
| ARM | explicit request, đủ pre-arm2s; require link/IMU cal/MTF/BMP/flow/mốc/vibration finite | `H:2250`, `H:2299`, `H:2511` |
| ARMED_IDLE | spool1000→1050 trong0,4s, timeout15s DISARM | `H:3222`, `H:2611` |
| TAKEOFF | từ throttle hiện tại; ground gate1380; lift sustained0,15s; zsp tăng sau lift; hold z tolerance±0,08m,vz<0,15 trong0,6s | `H:2544`, `H:3545`, `H:3553`, `H:3623` |
| LAND/failsafe pre-lift | motor ramp direct; không gọi altitude PI airborne | `H:2369` |
| LAND khi đã lift | setpoint capture z hiện tại; có control+XY nếu đủ flow/range, touchdown riêng | `H:2360`, `H:3785`, `H:3477` |
| LAND lặp | idempotent; chỉ cho promotion LANDING→FAILSAFE | `H:2344` |
| DISARM | chấp nhận chỉ ARMED_IDLE hoặc DISARMED; airborne phải LAND/KILL | `H:2571` |
| KILL | TRIPPED và đặt tripStart tất cả1000, tick sau write idle | `H:2575`, `H:3210` |
| Trip do lỗi sensor/góc | TRIPPED giữ output đầu rồi ramp1,5s, không còn feedback attitude | `H:2238`, `H:3210` |
| Link timeout3s | ARMED_IDLE DISARM; TAKEOFF/HOLD landing failsafe; không auto-resume | `H:2592`, `H:2605` |
| Range stale>800ms / z>1,6m / flight>60s | landing failsafe | `H:3233`, `H:3237`, `H:3241` |
| Flow/tư thế/motion unsafe | radius≥1,2m hoặc speed≥0,7m/s sustained0,25s khi position active; flow timer nhánh riêng có lỗiC01 | `H:3245`, `H:3257` |
| Hạ cánh thiếu cả z sources | throttle giảm hở vòng25µs/s, blind timeout8s, landing total24s | `H:3643`, `H:3657`, `H:3264` |

**Cần thiết kế lại fault severity:** source phân biệt KILL hard-stop với các trip khác ramp1,5s; chữ TRIPPED không đồng nghĩa motor đã dừng. Không áp tự động một hành vi cho mọi fault. Manual phải nêu rõ việc người vận hành ngắt nguồn và điều kiện thử không cánh; lựa chọn landing khi mất RC chỉ hợp lý khi estimator/authority còn đủ.

## 6. Log: điều được thấy và điều không được chứng minh

### Log lịch sử

Chỉ tìm thấy các dòng telemetry trích trong `FLIGHT_LOGS_ANALYSIS.md`, không thấy full CSV/binary flight log tương ứng trong danh sách repo. Parser đọc trực tiếp báo cáo đếm **63 dòng có z/vz/H**; H chỉ1400 và1430µs, z ước lượng từ−0,107 tới1,388m, vz ước lượng từ−0,967 tới+0,893m/s. Ví dụ peak1,388 ở `L:153`; roll−156,7 ở `L:195`. Dấu vết này chứng minh báo cáo chứa các con số/oscillation source-reported của bản lịch sử; không chứng minh cao độ thật, vận tốc thật, nhân quả floor impact hay hiệu quả sửa mới.

Nhận định "rơi tự do", "kẹt sàn do ma sát", "hover1400 quá thấp", "Kp quá cao là gốc", "nilon còn dính" trong `L:74`, `L:155`, `L:226`, `L:279` cần coi là giả thuyết. PWM/corr/ước lượng z không đo thrust, acceleration thật, contact hoặc sensor optics. Đặc biệt `vz` m/s bị gọi là "trần gia tốc" ở `L:231`, là lỗi đơn vị trong báo cáo.

Các dòng còn cho thấy motor PWM spread lớn và saturation lặp (`L:62`, `L:64`), flow quality/age suy giảm (`L:124`), setpoint khác measurement và source transitions. Nhưng không có config/build ID, rate/I decomposition đầy đủ, timestamp sensor, innovation, saturation residual/collective achieved, pin voltage hoặc external truth để chốt root cause duy nhất. Nhận định "đã sửa hoàn toàn" ở `L:248`/`L:264` không được phép dùng như kết quả nghiệm thu.

### Logging hiện tại cũng còn hạn chế

**CODE:** FC publish packet248B/v5 ở10Hz (`H:94`, `H:550`), sender nhận vào `latest` (`S:422`) nhưng ghi text status mỗi500ms (`S:479`): capture thông thường chỉ2Hz, bỏ các sample giữa hai lần status. File mở/ghi/đóng đồng bộ (`S:149`), `beginLogSession` FILE_WRITE xóa phiên trước (`S:169`). Có cfg signature và timestamp mới (`H:2719`, `S:174`, `S:300`), đây là cải thiện so với báo cáo cũ nhưng signature vẫn manual constant, không tự chứng minh toàn bộ gains/hash.

Sender text in z/sp/vz/corr, PRY, outputPRY, motors, flow/position, altitudeI/vsp và timing (`S:300`); không lưu toàn bộ packet, raw sensors, innovation, attitude weighted I, saturation/motor feedback, gyro bias, supply hoặc reference truth. Log thiếu những field đó không đủ phân biệt bias/rung/delay/windup/authority.

**CODE:** `finishLogSessionIfTerminal()` đóng session ngay khi telemetry mode=TRIPPED (`S:184`), còn server cho tải log khi mode=TRIPPED (`S:206`). Ordinary trip còn ramp1,5s (`H:3210`). Vì vậy câu server "chỉ tải sau khi đã dừng motor" không được bảo đảm bởi mode check. Mẫu cuối ramp cũng có thể không nằm trong log. Cần explicit `motors_idle_confirmed`, log đến cuối dừng, và archive từng run thay vì xóa trước khi người học tải.

Sender transport: single pending-send được publish trước send (`S:267`); callback mất thì không retry mù (`S:254`), heartbeat cũng dừng→FC link failsafe. ARM/TAKEOFF trên sender có telemetry-fresh gate (`S:366`), LAND/KILL vẫn gửi action. Đây là hành vi vận hành có chủ ý; không có command ACK/application-result explicit để chắc action đã thi hành chỉ từ ESP-NOW send-success.

## 7. Đối chiếu tài liệu với source hiện tại

| Chủ đề | Tài liệu nói | Source hiện tại | Kết luận |
|---|---|---|---|
| Target | README0,50m (`README.md:9`), lịch sử1m (`L:8`) | 0,80m (`H:141`, `S:26`) | Docs là lịch sử; dùng source snapshot cho audit |
| Control rate | Báo cáo200Hz (`L:13`) | nominal250Hz (`H:107`) | Không chọn gain/dt từ prose200Hz |
| Hover/CG | Docs Task11 hover1430/CG−15 (`docs/FLIGHT_CONTROL_ARCHITECTURE.md:719`, `README.md:421`) |1495/−8 (`H:119`, `H:311`) | Không có phép đo trong repo xác nhận giá trị nào đúng plant |
| Ascent/slew | README zsp0,12m/s, ramp50/40µs/s (`README.md:103`) | zsp0,30, velocity cap+0,22/−0,15m/s, ramp200/90µs/s (`H:142`, `H:147`, `H:190`) | Nhiều checkpoint giá trị đã cũ |
| Flow confirmation / enable |0,20s /0,06m (`README.md:124`) |0,10s /0,25m (`H:263`, `H:278`) | Sớm/muộn enable cần explicit contract mới |
| Position PI/deadband |3,0/0,3;0,015..0,12m/s,3σ (`docs/POSITION_HOLD_HEIGHT_NORMALIZATION.md:38`, `:54`) |4,5/0,5;0,010..0,04m/s,2σ (`H:269`, `H:270`, `H:256`) | Không copy bảng doc thành parameter current |
| z velocity filtering |15 samples /BMP velocity30% (`README.md:95`) |7 samples /5% (`H:226`, `H:230`) | Delay/tuning không tính theo bảng cũ |
| Landing | Suppress XY, direct per-motor touchdown (`docs/TAKEOFF_LANDING_DESIGN.md:118`) | XY giữ trong landing có flow, touchdown collective+attitude mixer (`H:3785`, `H:3501`) | Những "invariants passed" model cũ không áp hiện hành |
| Provenance | cfgA41F1101 (`docs/TEST_PLAN.md:64`) | cfgA41F1122 (`H:104`) | Source và docs chưa được reconcile |

Các tài liệu `FINAL_SYSTEM_AUDIT.md:101`, `TAKEOFF_LANDING_DESIGN.md:220`, `TILTED_TAKEOFF_DESIGN.md:199` báo static/model/build PASS trên checkpoint cũ; bản thân tài liệu cũng ghi chưa bench/bay (`TAKEOFF_LANDING_DESIGN.md:236`, `TILTED_TAKEOFF_DESIGN.md:219`). Không thấy artifacts/check results để lặp xác minh binary hiện tại trong phần repo được khảo sát; audit này không nhận là đã build PASS current firmware.

## 8. Map giữ lại / đổi / thay cho DESIGN

| Thành phần | Giữ lại làm đầu vào | Đổi/viết mới và lý do | Source |
|---|---|---|---|
| Driver MPU/ESC/MTF/BMP | Hướng pin, bus, scale/config-readback, checksum parser để đối chiếu sensor audit | Driver interface có SI/body transform, timestamp capture/receive, health; PWM backend đo thật motor response | `H:996`, `H:1013`, `H:1060`, `H:1214`, `H:1937` |
| LPF/PID | dt-aware PT1, derivative-on-measurement, finite guard, I bounds | Đơn vị I contribution nhất quán; anti-windup từ actuator residual; cutoff/delay chọn từ đo | `H:758`, `H:799` |
| Attitude estimator | Quaternion propagation/accel trust weighting, boot calibration concept | Gyro bias contract nhất quán; explicit chip→body; yaw relative có validity/drift budget | `H:908`, `H:3132`, `H:3163` |
| State machine | Explicit ARM, pre-arm, idle timeout, KILL priority, LAND idempotence | Tách health/eligibility/suppression; sửa false flow loss C01; fault severity và motor-stop state | `H:2250`, `H:2343`, `H:2497`, `H:3230` |
| Takeoff trajectory | Gate liftoff, không tích I/zsp trên sàn, captured attitude transfer | Ground thresholds đo thay vì mặc định1380; tích hợp timeline toàn chuỗi; mission origin explicit | `H:3422`, `H:3534` |
| z cascade | P position→PI velocity, feed-forward concept, bounded velocity demand | Timestamp observer/latency; hover/thrust/battery characterization; achieved-collective anti-windup; gains cần đo | `H:3663`, `H:3682`, `H:3697` |
| XY cascade | Flow height normalization từ sensor audit, yaw-reference transform, vector velocity cap | Preserve mission origin; velocity damping mode riêng để tune; outage uncertainty/recovery policy; radial tilt bound if claimed | `H:3273`, `H:3321` |
| Mixer | Ma trận motor nominal và logic desaturation làm case tham chiếu | Allocation có output/residual rõ; thrust map/bounds đo; explicit ground/touchdown authority; kiểm signs bằng actuator test | `H:2022`, `H:2080`, `H:2127` |
| CG/trim | Tách angle trim và moment feed-forward | Cân CG cơ khí trước;−8us hiện hành là cấu hình chưa verified, không giá trị "bay được" | `H:311`, `H:2012`, `H:3817` |
| Sender/link | Binary/version/CRC/sequence, default heartbeat, KILL mailbox | Explicit ACK/result, bounded logging/HTTP task, tránh giả TRIPPED=stopped, run archive/provenance | `H:2403`, `H:2497`, `S:251`, `S:165` |
| Logging | Config identity, modes/phases, timing counters, all four motor command values | Full-rate trace cục bộ/diagnostic riêng, acquisition timestamps, raw/fused/residual, command ack, motor stop, battery và external reference | `H:2643`, `S:300` |
| Calibration utility | Hiểu endpoint procedure, tập chân ESC | Không reuse loop autosweep như motor test mode; chọn một motor rõ, timeout/stop và kiểm ESC datasheet | `main/cali/cali.ino:116`, `:179` |

## 9. Kiểm tra đã thực hiện và giới hạn bàn giao

- Đọc source control/main/hold/sender/cali và phần khác biệt `.bak`; tra function/line trực tiếp, không chạy firmware.
- Trace host float32 tối thiểu cho C01; kết quả false-flow-loss trước ground/lift gate như mục1. Không phải simulator plant đầy đủ.
- Parse báo cáo log UTF-8 lấy63 telemetry rows và envelope; không tạo log mới, không xác minh raw measurements bằng ground truth.
- Đối chiếu README, FLIGHT_LOGS_ANALYSIS, architecture revisions, takeoff/landing, tilted-takeoff, robustness/final audits, height normalization, test plan và các danh mục lỗi/gain. Những tài liệu checkpoint có giá trị về lịch sử/ý định; source hiện tại quyết định hành vi audit.
- Chưa build current sketches, chưa đo scheduling/load/stack, PWM waveform/thrust/battery, dấu thực, calibration/reference/delay, bench hoặc bay. Phần cứng thật và parser/fusion chi tiết chuyển cho khảo sát A. DESIGN có thể hoàn thành có điều kiện và phương pháp đo; không cần chờ người dùng bay mới viết sách.

Ưu tiên review DESIGN: (a) flow loss vs suppression; (b) mission origin và observable XY uncertainty; (c) yaw/body axes/gyro bias; (d) saturation z–attitude–mixer; (e) touchdown/fault motor semantics; (f) timestamps/deadline/log provenance; (g) mọi số tuning được gắn "đề xuất/cần đo", không biến model/static checks thành chứng nhận bay.
