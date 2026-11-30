# Audit tổng hợp drone — chứng cứ và chẩn đoán

Ngày 2026-10-01. Chủ trì kỹ thuật: technical_lead, gpt-6.1-sol/xhigh. Hai khảo sát độc lập: audit_hardware và audit_control, cùng model/effort theo phân công. Không sửa firmware gốc, không nạp board, không chạy motor, không đo điện/PWM hoặc bay. Đây là khảo sát snapshot source và artifact, không chứng nhận binary từng bay.

**verified-code**: đọc/đối chiếu source hoặc artifact. **reported-log**: dòng telemetry được chép trong tài liệu cũ, không có capture đầy đủ hoặc ground truth. **proposed**: lựa chọn thiết kế mới. **needs measurement**: phần cứng thật/chất lượng/plant chưa xác nhận. Chi tiết granular được giữ trong [AUDIT_HARDWARE.md](working/AUDIT_HARDWARE.md) và [AUDIT_CONTROL.md](working/AUDIT_CONTROL.md); [DESIGN.md](DESIGN.md) là hợp đồng triển khai mới.

## 1. Phạm vi và bản đồ repo

Không có AGENTS.md trong workspace; root đã xác nhận user-level AGENTS trống. Workspace không phải Git repository, nên không có commit history để xác định thứ tự các bản. Không tự suy phiên bản .bak là bản đã bay. Bỏ qua các đầu ra mới của manual khi khảo sát firmware.

| Artifact | Đã đọc/khảo sát | Ý nghĩa và giới hạn |
|---|---|---|
| main/drone_espnow_final/drone_espnow_final.ino | Config, raw IMU, calibration, AHRS, PID, mixer, radio, modes, setup/loop | Attitude/rate feedback; collective hở vòng, không driver MTF/BMP/GPS |
| Cùng thư mục .ino.bak | Khác biệt cấu hình/throttle/arm/mixer và driver | Backup attitude, không một hold implementation khác |
| main/cali/cali.ino | Đường endpoint calibration và loop motor sweep | Utility 50Hz có tự sweep; không flight controller |
| main/PIN_MAPPING.md; esc.txt | Toàn bộ | Pin mapping dự kiến; esc.txt chỉ4/2/1/3 không chú giải |
| main/drone.fzz | Giải archive; XML parts, wires/net ở breadboard và schematic | Signal pin đối chiếu được; nguồn không hoàn chỉnh/đáng ngờ |
| main/BMP388.png; MTF01.png; sodo.png; ảnh pinout | Đã xem trực tiếp | Ảnh module/sơ đồ, không ảnh lắp airframe hoàn chỉnh |
| main/gitcode.odt | Text content.xml trích toàn bộ | Hướng dẫn Git, không dữ liệu drone |
| drone_alt_hold_1m/drone_alt_hold_1m.ino | Config, packets, sensor task/fusion, control/modes/safety/log/timing | Nguồn hành vi hold hiện tại |
| drone_alt_hold_1m/sender_1m/sender_1m.ino | Command, heartbeat, telemetry/status, LittleFS archive | Sender và log text, không decoder đầy đủ mọi trường |
| README.md; READ_DOCS.md | Toàn bộ và liên kết | Chứa giá trị/mô tả checkpoint cũ |
| docs/FLIGHT_CONTROL_ARCHITECTURE.md; SENSOR_FUSION_ANALYSIS.md; POSITION_HOLD_HEIGHT_NORMALIZATION.md | Luồng, units, gains, origin/fusion claims | Đã đối chiếu với source; nhiều mô tả không còn đúng |
| docs/TAKEOFF_LANDING_DESIGN.md; TILTED_TAKEOFF_DESIGN.md | State, ground/transfer, touchdown | Ý định và checkpoint; chưa thay behavior source |
| docs/ROBUSTNESS_AUDIT.md; FINAL_SYSTEM_AUDIT.md | Checks/claims và dependencies | PASS trong tài liệu không chứng minh build/bay hiện tại |
| docs/PARAMETER_HANDBOOK.md; TEST_PLAN.md | Parameters, observability, staged tests/tuning | Giữ phương pháp thử nhưng cần cập nhật source/version/units |
| docs/FLIGHT_ISSUES.md; FLIGHT_LOGS_ANALYSIS.md | Root causes và các dòng log lịch sử | Phân biệt hypothesis/claim với telemetry thực sự được trích |

Không tìm thấy raw CSV/binary flight capture độc lập hoặc diagnostic sketches được một số docs nhắc đến. Không có ảnh airframe để xác nhận orientation/motor/geometry thật. Đây là giới hạn chứng cứ, không điểm chờ hoàn thành thiết kế/sách.

## 2. Phần cứng: điều biết và điều chưa biết

### 2.1 Pin tín hiệu khớp, nguồn chưa dùng để lắp

**verified-code/artifact:** Main và hold có ESC26/13/14/27, MPU32/33, OLED/AUX21/22; hold thêm MTF TX→GPIO19 RX, RX←GPIO23 TX. Source: main sketch:51–74; hold sketch:40–70,2991. Fritzing nets cũng khớp các tín hiệu: [fritzing_nets.txt](working/hardware_sources/fritzing_nets.txt):9–36,59–60. Motor names FL/FR/BR/BL và CW/CCW là khai báo source, chưa đo vị trí/rotation trên drone.

GPS RX16/TX17/PPS4 nằm trong PIN_MAPPING/Fritzing nhưng không có driver main/hold; không là nguồn estimator hiện tại. Source search/driver map ở hardware audit§3. Sketch cali:12–15 đặt esc1..4=13/26/27/14; chỉ đổi tên thứ tự, cả bốn cùng writeAll. Không suy esc1=M1.

**verified-artifact:** Net nguồn Mini360 IN+ gắn ESP GND, IN− gắn VIN; OUT−/BMP GND/MTF supply chưa nối đúng common network; ESC power không có connected net. Source: fritzing_nets.txt:38–73 và connector definitions trích trong hardware audit§3.2. Có thể còn custom-part label issue; chưa biết airframe thật đấu gì. Không gọi đó là drone thật đang đảo cực. **proposed:** bảo toàn FZZ, vẽ mới schematic nguồn có điều kiện và kiểm continuity/DMM/ripple trước lắp.

Không có battery ADC/current/failsafe trong main/hold. Chưa biết cell count, full-charge voltage, chemistry, cánh/motor/KV/mass/ESC revision/thrust/current/buck rating. Không biến battery generic AA part, Littlebee20A part hoặc Mini360 tên chung thành BOM thật.

### 2.2 Danh tính sensor và rail

Ảnh main/BMP388.png thấy silkscreen **BMP390**; ảnh main/MTF01.png thấy **MTF-01V1.1**, không P. Code/library names BMP388/MTF01P không đủ xác nhận exact chip. Fritzing moduleId MPU6050_GY521 được xác nhận tại drone.fz:363 và fritzing_nets.txt:78. **needs measurement:** đọc WHO_AM_I/chipID, xác nhận board/model/firmware, regulator/pull-up/logic/VCC thật.

TDK chipMPU6050 VDD2.375–3.46V không là VIN mọi GY521. BMP388 chipID0x50, BMP3900x60; breakout có thể khác voltage do regulator. MTF family official5V supply/3V3LVTTL, nhưng variant/spec/cable phải xác nhận. Các GPIO ESP32 là3V3; không nối5V UART/I2C trực tiếp. Sources official và vị trí datasheet ở§8.

## 3. Phiên bản và luồng sensor→motor

| Bản | Dữ liệu / closed loop | Behavior đáng chú ý | Source |
|---|---|---|---|
| .bak | MPU→Madgwick→angleP→ratePID→mixer→ESC | Autoarm, throttle ASCII, fixedband, linkloss chủ yếu báo | .bak:199,245,699,1127,1195,1342 |
| main | Cùng attitude/rate, yaw relative hold | ENABLE_THROTTLE_PROFILE=1;1300→1470 rồi1470–1480 hở vòng; không height/XY sensors | main:33,130,1187,1199,1896 |
| hold | MTF/BMP task→h/vz/flow;hP→vzPI;XYodom/P→velocityPI→angles;MPU→attitude/rates→mixer | Explicit ARM/TAKEOFF/LAND/KILL, source hiện target0.80m/hover1495µs/configA41F1122 | hold:104,119,141,2497,3273,3321,3534,3742 |
| sender | Command packet/heartbeat/telemetry→text/LittleFS | Heartbeat200ms, commands repeated1.2s; FC target vẫn constant, không dynamic target packet | sender:22,26,251,281;hold:2433,2497,3605 |
| cali | ESC endpoint→autosweep | PWM50Hz, automatic1000–1400 loop; phải kiểm utility behavior trước dùng | cali:116,141,179 |

Main armConditions không yêu cầu link, đủ ổn định3s tự ARM (main:1047,1068); mất link chỉ report/giữ HOVER (main:1298). Nó không phải flight baseline mới. Nhận định “main giúp cất cánh” là mô tả bối cảnh, **chưa được xác minh bay**; chứng minh được là phản hồi attitude và collective hở vòng.

Hold là bổ sung hợp lý về sensors/cascade/explicit commands, nhưng vấn đề kiến trúc bên dưới có thể làm fail trước khi tuning PID có ý nghĩa.

## 4. Vấn đề trọng yếu được chứng minh

H:<line> là drone_alt_hold_1m/drone_alt_hold_1m.ino:<line>; M:<line> là main/drone_espnow_final/drone_espnow_final.ino:<line>. Vị trí theo snapshot ngày khảo sát.

| ID | Bằng chứng / ảnh hưởng | Quyết định |
|---|---|---|
| A01 — false flow-loss | H:3327–3341 trộn suppression vào flowOk và tăng timer; H:3763/3789 suppress suốt pre-liftoff; H:3257–3259 abort>1.5s. Ramp1050→1380 ở200µs/s cần1.65s trước lift gate H:3545–3553/3576–3583 | Tách data_ok/control_eligible/hold_active, lost-data timer theo measurement |
| A02 — origin | H:3278 origin sau calib; H:3564 resetliftoff; H:3358 resetfirsthold, trái README locked-calib-session | Một mission origin và log events, không reset khi bật hold |
| A03 — bias split | H:912 AHRS trừ online bias; H:3164–3202 rates/yaw chỉ boot bias | Common corrected gyro cho AHRS/rates/flow; heading vẫn relative |
| A04 — collective sacrifice | H:2049 scalePR; H:2066–2074 shiftbase; zPI H:3682 chỉ previous flags. Output collective có thể khác request | Final output inverse/residual cho AW, log authority loss |
| A05 — touchdown | H:3501 giảmcollective nhưng H:3794/3827 vẫn attitude/mixer có quyền tăngmotor. README claim monotonic không đúng; H:3519 mới directmotor ramp | Touchdown latch bỏ PID/boost/mixer, từng motor chỉ giảm |
| A06 — height datum | H:1818–1820 trừ groundRangeM, không fixed12cm như README. State là delta relative ground pose | Physical point/geometry/slant/clearance explicit, offsets đo |
| A07 — flow scale/time | H:1521 dùng rangeEma đã lọc; H:1295 received lúc drain, latesttilt không timestamp; H:1808 age theo drain | Same-frame height, clock/history, acquisition age/backlog |
| A08 — rotation | H:1475–1565 acceptFlow không gyro; protocol chưa cam kết internal compensation | Fixture translation/rotation/lever arm, chặn LOCAL_HOLD tới khi verified |
| A09 — yaw transform có điều kiện | +Ychipforward/+Zup→yawCCW; H:3291–3294 matrixRH với forward/right lại cho yawclockwise | Proper FLU/SO(3), right→left boundary, fixture dấu |
| A10 — repeated data | H:1691–1709 fusion correction nhiều lần cùngmeasurement; newRange chỉ alignment. H:3295 integrates cachedflow theo controlrate | Unique event update và sample dt, gap uncertainty |
| A11 — calibration | H:1483–1490 flow bias học1–4s chưa IMU stillness; H:1795 ítmẫu warningbias0 vẫn calibrated; IMUmean convergence không variance | Stationary/rawvariance/per-sensor valid flags, strict prearm |
| A12 — timing/logs | H:3835–3840 dt clamp; pollingnoDRDY;250Hzcontroller/PWM200Hz;10Hztelem/~2Hzhistoricalstatus không đủ tunefastrate | Rawdt/deadline/age/100–250Hz diagnostic với transport budget, loaded/PWM measurement |

A01 có **host trace đường chạy** từ constants source, float32, dt4ms, flowgood: khoảng1.508s, tick377, timer≈1.504s, throttle≈1350.8µs<1380, trước lift gate. Không phải firmware run hoặc simulator dynamics; timing thực phụ thuộc schedule/input. Lỗi logical suppression→loss chứng minh trực tiếp. Replay mới phải giữ flowgood trong ground spool>2s và không falseabort.

A09 phụ thuộc mounting đã nêu, không chứng minh module thật+Zup. Hai audit và chủ trì đối chiếu H:3186–3202/H:3291–3294 cùng main/sodo.png; yaw fixture quyết định phần cứng. Không sửa bằng đảo gyro tùy ý.

Các issue không quy chung PID. Thay gain trước sửa timer/origin/sign/measurementtime có thể che triệu chứng hoặc khuếch đại feedback sai.

## 5. Units, filters và data quality

MTF parser H:1246–1310 dùng additive checksum8, payload20,msg0x51. crc16Ccitt H:1214 phục vụ radio command, khôngMTF. Range rawmm; flow cm/s@1m, speed=raw·height theo [MicoAir decoder](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/). Tên badCrc gây hiểu nhầm. Metadata status/precision/sys/seq phải giữ; checksumvalid không nghĩa measurement credible.

IMU source accelg/gyrodeg/s, AHRS đổi rad/s, góc/setpointdegrees, controlleroutputµs. RatePID accumulator∫error dt unitsdegrees H:825, contributionki·integral H:827; telemetry iPitch là accumulator H:2667. Bound20×Ki0.40→I contributionmax8µs, không20µs. AltitudeIntegral đã gồmKi vàµs H:3690; positionIntegral đãKi vàdegrees H:3392. API mới lưu I contribution units rõ.

Range source chain median5→EMA0.06s→slope7sample→VzEMA0.10s→fusion filter (H:226–235/1438–1472/1691). Flow median5→EMA0.12s→harddeadband0.01..0.04m/s H:1518–1565. Nhiều lớp gây delay chưa đo step/phase lag. Deadband xóa chuyển động chậm thật, không tạo zero-drift. PT2gyro là haiPT1 nối tiếp cùng30Hz, không Butterworth30Hz toàn chuỗi (H:762/3047).

Gates range30–12000mm/strength10, flow acquire40/keep30/minheight50mm là heuristic source (H:243–259/1439/1495), không calibration certificate. MTF-01 original official flowworking>8cm; xét exactvariant/conditions/h_sensorphysical. [MTF-01](https://micoair.com/optical_range_sensor_mtf-01/), [MTF-01P](https://micoair.com/optical_range_sensor_mtf-01p/).

BMP callperformReading completiontimestamp/ODR50 declaration H:1583–1625/1903–1916; installedlibrary chưa pin. [Adafruit implementation](https://raw.githubusercontent.com/adafruit/Adafruit_BMP3XX/master/Adafruit_BMP3XX.cpp) có blocking/forcedmode; declaration50Hz không chứng minh50newsamples/s. Fusion90/10height,95/5velocity H:229–230 khácREADME30%BMPvelocity. Alignedbaro không referenceindependent của range.

## 6. Log, hypothesis và phạm vi kết luận

Chỉ có telemetry excerpts trong FLIGHT_LOGS_ANALYSIS.md, không fullcapture/currentbinary/referencevideo. AuditB parse63rows: H1400/1430µs, z_est−0.107..1.388m, vz_est−0.967..+0.893m/s. Đây là estimatoroutputs của historical reportedlogs, không worldtruth/maxheight đođộc lập. Currenthover1495/configA41F1122/target0.8/gain4.5 khác loggedtarget1.0/gócmax7°. Không map flight về currentsource bằng filename.

Các rows cho thấy oscillation/overshoot, flow quality loss, motorspread và landingfault trong **phiên được report**. Claim rootcausechắcchắn/mọilỗiđãfix/PASS không thay code/experiment. Causality cần full PIDterms/requests/final/rawsensor/time/thrust/reference. Saturation thấy được chưa chứng minh windup; strength thấp chưa xác định rangeerror; propwash/groundeffect/battery/CG/timingmiss là hypotheses cần đo.

Nguồn log: FLIGHT_LOGS_ANALYSIS.md:61–70/85–97/116–129/149–156/178–196. Details version/provenance ở auditcontrol§6–7. Root tìm thấy ArduinoCLI/libraries nhưng corelist AccessDenied; chưa build/nạp main/hold trong khảo sát, không claim compilePASS.

## 7. Giữ, sửa, thay và bổ sung

| Quyết định | Thành phần | Lý do |
|---|---|---|
| Giữ có điều kiện | Pins/2I2C/UART1/MPU/MTF/BMP/OLED/ESC | Tín hiệu khớp, cần verify exactchip/rail/rung/timing/plant |
| Giữ concept | Cascade/D-on-measurement/finitechecks/explicitARM-LAND/binaryradio | Có ích, không reuse uncheckedunits/gains/state |
| Sửa drivers | IDs/DRDY/timestamps/timealign/calvalid/status/seq/checksumnames | Dữ liệu parseđúng chưa fresh/credible |
| Sửa estimators | Commonbias/quaternionFLU/rangeobserver/uniqueodom/uncertainty | Axes/latency/drift/origin cần hợp đồng thống nhất |
| Sửa controllers | SI/trajectory/thrustmapping/AWfinaloutput | µs khôngforce, output khácrequest |
| Sửa modes | Healthvs eligibility/timers/origin/transfer/LAND-touchdown/faultseverity | A01/A02/A05 trước tuning |
| Thay tài liệu wiring | Powerschematic và axesfigure có labels/conditions | FZZ incomplete, ảnhvariant khác tên; giữ artifactgốc |
| Bổ sung | Batterymonitor/rawlogs/referencepractices | Thiếu voltagefailsafe/provenance/groundtruth |
| Bổ sung có điều kiện | AbsoluteXY/yawanchor | Flow không bound drift lâu dài/recover lostdisplacement |
| Không đưa nguyên | Mainautoarm/openloopprofile/cali autosweep/defaultgains | Không baseline mới hay thông số đã bay được |

DESIGN chọn localhold và optionalanchor, flatlaunch, properFLU, bodyoriginCG/derivedbottom, rangeprimary/barofallback, flowrotationverification, eventobserver/finalinverseAW. Tham số chưa biết được gắn needsmeasurement với method, không ngăn viết manual.

## 8. Primary references và giới hạn truy cập

Official sources đọc2026-10-01; chi tiết trong hardwareaudit§9:

- [TDK MPU6000/6050 specification rev3.4](https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6000-datasheet1.pdf): electrical/interface/axes, không VINmodule.
- [TDK registermap rev4.2](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Register-Map1.pdf): searchindex có nội dung, directopen thất bại; deepdriver bandwidth/delay cần verify official PDF.
- [Bosch BMP388](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf), [BMP390](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf): chipIDs/rails/accuracyconditions.
- [MTF-01](https://micoair.com/optical_range_sensor_mtf-01/), [MTF-01P](https://micoair.com/optical_range_sensor_mtf-01p/), [Micolink](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/), [manufacturer manual](https://github.com/micoair/MTF-01_USER_MANUAL/blob/main/README.md): units/variants; protocol coordinate/status images404, không khẳng định internalcompensation.
- [Espressif ESP32](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf): classicGPIO/strapping/electrical, không cloneboardVIN.
- [ArduPilot flowtesting](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html), [primary MAV backend](https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_OpticalFlow/AP_OpticalFlow_MAV.cpp), [PX4 flow](https://docs.px4.io/main/en/sensor/optical_flow): rotation/offset/measurement principles, không copy gains/axes vào sketch.

Chưa đủ officialmanual/revisionthật cho ESC/Minibuck/DevKitclone. Conditionalwiring và nhận dạng/đo thay genericresellerrating. [extract_fritzing_nets.py](working/hardware_sources/extract_fritzing_nets.py) tái tạo evidence; [gitcode_odt_text.txt](working/hardware_sources/gitcode_odt_text.txt) giữ textartifact. Trích xuất không thay schematic hoặc measurement.

## 9. Kết quả khảo sát và bàn giao

Hai audit độc lập và chủ trì đã đối chiếu source/hình trọng yếu. Lỗi kết luận bằng code tách khỏi giả thuyết bay. Không cần chờ bay để chốt architecture hoặc viết sách. DESIGNv1.0 đã frozen sau review chéo xhigh về trục/units/observability/timing/estimator–controller–mixer/failsafe; R01–R07 được giải quyết trong [DESIGN_REVIEW.md](working/DESIGN_REVIEW.md). Bàn giao tác giả chương1–5/6–9/10–13 theo DESIGN§12. Manual hướng dẫn measurement/tuning/acceptance do người dùng thực hiện, không có kết quả giả.

