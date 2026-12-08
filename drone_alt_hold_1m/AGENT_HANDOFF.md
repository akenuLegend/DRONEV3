# Bàn giao dự án drone_alt_hold_1m

Cập nhật ngày 2026-12-08, firmware cấu hình `0xA41F1220`.

File này dành cho agent mới tiếp nhận dự án. Nó tóm tắt mục tiêu, cách làm việc
với người dùng, quy ước dấu đã kiểm chứng, cách debug đã dùng, lịch sử các chuyến
bay và việc còn mở. Chi tiết của từng cấu hình nằm trong [docs/HISTORY.md](docs/HISTORY.md).
Mọi đường dẫn bên dưới tính từ thư mục `drone_alt_hold_1m/`, trừ khi ghi khác.

## 1. Dự án

- Quadcopter X tự lắp. Flight controller viết tay trong một file
  `drone_alt_hold_1m.ino` (5 369 dòng, comment tiếng Việt không dấu).
- Mục tiêu: tự cất cánh, giữ 0,50 m từ đáy drone tới đất (`ALT_TARGET_M`), giữ vị
  trí ngang bằng optical flow, rồi hạ cánh có điều khiển. Mục tiêu ban đầu là
  1,00 m. Từ `0xA41F1209` mục tiêu là 0,50 m để thử an toàn hơn.
- Vi điều khiển: ESP32-S3-DevKitC-1 trên mạch in một lớp v4
  (`../PCBDroneDesign/v4/`). Chân nối nằm trong [README.md](README.md).
- Cảm biến:
  - MPU6050 (GY-521) trên I2C-0, đọc theo chân INT.
  - BMP388 và OLED SSD1306 dùng chung I2C-1.
  - MicoAir MTF-01P (ToF và optical flow) trên UART1 115200, giao thức Micolink.
    Cảm biến nằm ở mũi drone, hai mắt nhìn xuống đất.
- Motor: M1 trước trái CW, M2 trước phải CCW, M3 sau phải CW, M4 sau trái CCW.
  ESC chạy PWM 200 Hz.
- Không có cảm biến điện áp pin, không có la bàn.
- Trạm mặt đất là `sender_1m/sender_1m.ino` trên một ESP32 classic, nói chuyện với
  drone qua ESP-NOW. Laptop chạy `tools/serial_log.py` để gõ lệnh và lưu log.

## 2. Làm việc với người dùng

- Người dùng nói tiếng Việt, tự lắp và tự bay thử, drone buộc dây. Agent đọc log,
  tìm nguyên nhân và sửa firmware. Các phiên trước trả lời bằng tiếng Việt, gọi
  người dùng là "anh" và xưng "em".
- Người dùng khẳng định phần cứng đúng, gồm chiều motor, chiều cánh và dây nối.
  Đừng đặt lại câu hỏi về phần cứng. Tìm nguyên nhân trong firmware và dữ liệu.
- Chỉ phân tích đoạn bay trước lúc dây buộc giật lại. Sau lúc đó dữ liệu bị dây
  kéo và không dùng để kết luận.
- Người dùng tự nạp firmware, thường qua OTA. Agent chỉ biên dịch và mô phỏng. Khi
  một bản chưa bay, ghi rõ "chỉ mới biên dịch và mô phỏng".
- Văn bản viết theo quy tắc unslop trong `~/.claude/CLAUDE.md` của người dùng:
  - không dùng gạch ngang dài;
  - tiêu đề chỉ viết hoa chữ đầu;
  - không có từ đệm;
  - nêu số cụ thể thay cho tính từ.

## 3. Bản đồ repo

| Đường dẫn | Nội dung |
|---|---|
| `drone_alt_hold_1m.ino` | Toàn bộ flight controller |
| `sender_1m/sender_1m.ino` | Trạm ESP-NOW, nhận lệnh qua Serial, in telemetry |
| `docs/ARCHITECTURE.md` | Thiết kế hiện hành: task, ước lượng, các vòng điều khiển, state machine, failsafe |
| `docs/PARAMETERS.md` | Bảng tham số sinh tự động. Không sửa tay |
| `docs/TEST_PLAN.md` | Các bước thử từ Stage A tới I |
| `docs/UPLOAD_AND_LOG.md` | Nạp USB, nạp OTA, ghi log |
| `docs/HISTORY.md` | Lịch sử chuyến bay và bảng thay đổi cấu hình. File dùng CRLF |
| `tools/gen_params.py` | Sinh PARAMETERS.md và kiểm tên hằng số trong tài liệu |
| `tools/serial_log.py` | Gõ lệnh cho sender và lưu Serial vào `logs/` |
| `tools/parse_sender_log.py` | Chuyển log sender thành CSV |
| `tools/alt_sysid.py` | Nhận dạng vòng độ cao từ CSV |
| `tools/alt_loop_sim.py` | Mô phỏng `altitudeThrottle()` từ pha bắt độ cao tới ALT_HOLD |
| `backup/` | Firmware và tài liệu cũ. Arduino không biên dịch thư mục này |
| `../graphify-out/` | Knowledge graph của repo |

Trạng thái git:
- Commit `3defbac` là cấu hình `0xA41F1208`.
- Commit tiếp theo, ngày 2026-12-08, gộp mọi thay đổi từ `0xA41F1209` tới
  `0xA41F1220` và đã push lên nhánh `main` của GitHub.
- Thư mục `build/` ở gốc repo chứa file .bin và .elf của arduino-cli. `.gitignore`
  bỏ qua thư mục này.
- Khoảng 11:20 ngày 2026-12-08, file .ino trong working tree từng bị ghi đè bằng
  bản HEAD. Bản `0xA41F1217` được khôi phục từ cache build của Arduino. Nếu chuyện
  này lặp lại, file nằm ở
  `%LOCALAPPDATA%/arduino/sketches/<hash>/sketch/drone_alt_hold_1m.ino.cpp.merged`.
  Bỏ hai dòng đầu của file đó là được bản .ino.
- Commit sau mỗi lần đổi cấu hình để không mất code.

Thư mục `logs/` giờ chỉ còn `20261208_135729_sender.txt`. Các log cũ đã bị xóa
khỏi ổ đĩa. Số liệu của chúng chỉ còn trong HISTORY.md và trong file này.

Các hàm chính trong `drone_alt_hold_1m.ino`:
- `controlTick` chạy mỗi 4 ms (250 Hz).
- `estimateAttitude` là Madgwick cộng hỗ trợ góc từ flow (`FLOW_AID_*`).
- Lớp `AltitudeEstimator` gồm `updateFusion`, `acceptRange` và `acceptFlow`.
- `updateHorizontalOdometry`, `positionVelocityError` và `updatePositionHold` lo
  giữ vị trí.
- `altitudeThrottle` và `touchdownThrottleCommand` lo độ cao.
- `motor_mix` là mixer.
- `updateMotorPreview` tính motor ảo khi DISARMED.
- `telemPublish` và `oledPublish` gửi telemetry và vẽ OLED.
- `handlePendingCommand` nhận lệnh từ sender.
- `tripSafety` và `startLanding` lo failsafe.
- `otaTask` lo nạp OTA.

## 4. Build, nạp, lệnh, log

```sh
# tu goc repo d:\drovev3, moi lenh khoang 2,5 phut
arduino-cli compile --fqbn esp32:esp32:esp32s3 --warnings all drone_alt_hold_1m
arduino-cli compile --fqbn esp32:esp32:esp32 drone_alt_hold_1m/sender_1m
```

Bản `0xA41F1220` biên dịch sạch, 1 052 576 byte, tức 80% phân vùng app.

Nạp OTA:
1. Gõ `8 OTA YES` cho sender. Lệnh chỉ có tác dụng khi DISARMED.
2. Drone mở WiFi `DroneOTA`. Laptop kết nối vào mạng đó.
3. Chạy espota:

```sh
"%LOCALAPPDATA%\Arduino15\packages\esp32\hardware\esp32\3.3.11\tools\espota.exe" -i 192.168.4.1 -p 3232 -a 12345678 -f build\drone\drone_alt_hold_1m.ino.bin -r
```

Mật khẩu là `OTA_PASSWORD`, trong code là `"12345678"`. UPLOAD_AND_LOG.md đang
ghi sai là `drone-ota-1m`.

Telemetry v7 dài 249 byte. Khi có mã hóa, ESP-NOW chỉ gửi gói nhỏ hơn
`ESP_NOW_MAX_DATA_LEN` (250 byte). Gói 250 byte làm sender không nhận được gì. Cả
hai sketch có static_assert kiểm giới hạn này. Đổi struct telemetry thì phải nạp
lại sender qua USB.

Lệnh gõ cho sender:

| Lệnh | Tác dụng |
|---|---|
| `0` | In trạng thái |
| `1` | ARM |
| `2` | Cất cánh |
| `3` | Hạ cánh |
| `4` | DISARM |
| `5 n` | Đổi `HOVER_THROTTLE` |
| `7` | Bật hoặc tắt OLED trực tiếp |
| `8 OTA YES` | Mở OTA |
| `9` | KILL. Một dòng chỉ gồm chữ số 9 cũng là KILL |

Log có hai loại dòng. Dòng telemetry in 10 Hz khi đang bay:

```text
13:57:48.147 [t=35283ms ALT_HOLD/NONE] z=+0.426m sp=0.500m vz=-0.029m/s src=FUSED corr=-49us I=-53.9us vsp=+0.050 | P=-0.8 R=+0.2 Y=+13.8 Yr=+3.6 T=1446 H=1495 M=1481/1416/1498/1389 | uPRY=+3/-11/-23 | ... str=255 | FLOW=OK HOLD=ON q=115 ... vFR=+0.00/-0.13 posFR=+0.10/+0.02 r=0.10m tiltPR=+0.0/+0.7 aidPR=-0.4/-0.3 | ALT HOLD
```

Các trường của dòng telemetry:

| Trường | Ý nghĩa |
|---|---|
| `[t=... STATE/PHASE]` | Thời gian từ lúc khởi động, trạng thái và pha |
| `z`, `sp`, `vz` | Độ cao, setpoint độ cao, vận tốc đứng |
| `corr`, `I`, `vsp` | Hiệu chỉnh ga, khâu I độ cao, Vz mong muốn |
| `P`, `R`, `Y`, `Yr` | Góc pitch, roll, yaw và tốc độ yaw |
| `T`, `H` | Ga chung và `HOVER_THROTTLE` |
| `M` | Ga 4 motor theo thứ tự M1/M2/M3/M4 |
| `uPRY` | Lệnh PID pitch, roll, yaw tính bằng µs |
| `str` | Strength ToF |
| `q` | Chất lượng flow |
| `vFR`, `posFR` | Vận tốc và vị trí về trước / sang phải |
| `tiltPR` | Góc nghiêng mà giữ vị trí ra lệnh |
| `aidPR` | Hiệu chỉnh góc từ flow |

Dòng chẩn đoán in 2 Hz và có các trường:
- `cfg`: cấu hình firmware;
- `loop`: tần số vòng điều khiển;
- `MTF` và `BMP`: tần số và lỗi của từng cảm biến;
- `IMU vib`, `accW` và `clip`: rung, trọng số accel và số lần bão hòa accel.

Chuyển log thành CSV rồi nhận dạng vòng độ cao:

```sh
python tools/parse_sender_log.py logs/<file>_sender.txt out.csv
python tools/alt_sysid.py out.csv
```

## 5. Quy ước dấu đã kiểm chứng

- MPU: `MPU_MOUNT_Y_FORWARD` 1.
  - Trục chip: X sang phải, Y về mũi, Z lên.
  - Pitch dương là mũi lên. Roll dương là bên phải hạ xuống.
  - Tốc độ yaw lấy từ gyro Z, dương khi drone quay ngược kim đồng hồ nhìn từ trên.
    `yawHeading` là tích phân của nó.
- Mixer:
  - Công thức: M1 = T+P+R+Y, M2 = T+P−R−Y, M3 = T−P−R+Y, M4 = T−P+R−Y.
  - Y dương tăng M1 và M3 (cánh CW), nên thân quay ngược kim đồng hồ.
- Flow, từ `0xA41F1219`:
  - Về trước = −flowVelY, sang phải = +flowVelX.
  - Ba hằng số tương ứng: `FLOW_SWAP_XY` 1, `FLOW_X_SIGN` +1, `FLOW_Y_SIGN` −1.
  - Bằng chứng: bài thử tay trên trang OLED `THU DAU FLOW`, cộng ảnh mặt dưới drone
    người dùng gửi.
- Bù quay cho flow:
  - `FLOW_GYRO_GAIN_FWD` +1 và `FLOW_GYRO_GAIN_RIGHT` −1, rồi chia cho cos² góc
    nghiêng.
  - Bù lever arm của yaw: v_phải_tại_trọng_tâm = v_phải_đo + ω_z × `FLOW_SENSOR_FORWARD_M`.
    Giá trị 0,06 m là ước lượng, người dùng cần đo lại.
- Odometry:
  - ψ = yaw − yaw mốc, ngược kim đồng hồ là dương. Yaw mốc đặt lại lúc rời đất.
  - Từ trục thân sang trục mốc: F_mốc = cosψ·F + sinψ·R và R_mốc = −sinψ·F + cosψ·R.
  - Từ trục mốc về trục thân dùng phép ngược.
- Giữ vị trí: `POS_HOLD_PITCH_SIGN` −1 và `POS_HOLD_ROLL_SIGN` +1. Pitch và roll
  phải ngược dấu nhau.

## 6. Quy trình bắt buộc khi sửa code

1. Đổi bất kỳ hằng số nào thì tăng `FLIGHT_CONFIG_SIGNATURE`. Bản kế tiếp là
   `0xA41F1221`. Viết comment lý do ngay trên dòng đó, kèm log và số đo.
2. Biên dịch với `--warnings all`. Kết quả phải không có cảnh báo.
3. Trong `drone_alt_hold_1m/`, chạy `python tools/gen_params.py` rồi
   `python tools/gen_params.py --check`.
4. Thêm một hàng vào bảng cấu hình trong `docs/HISTORY.md`, giữ CRLF. Hàng đó gồm:
   - log, triệu chứng có số, nguyên nhân;
   - các thay đổi, đánh số (1), (2), ...;
   - kết quả mô phỏng;
   - kích thước flash;
   - câu "Chỉ mới biên dịch và mô phỏng" nếu bản đó chưa bay.
5. Tài liệu ghi tên hằng số, không chép giá trị, trừ các giá trị chính như độ cao
   mục tiêu, chân nối và signature.
6. Sau khi sửa code, chạy `graphify update .` ở gốc repo. Muốn hỏi về codebase thì
   chạy `graphify query "..."` trước khi grep.
7. Đổi struct telemetry thì kiểm static_assert và báo người dùng nạp lại sender.

## 7. Cách debug đã dùng

1. Đọc log:
   - Chuyển log thành CSV bằng `tools/parse_sender_log.py`.
   - Cắt bỏ đoạn sau khi dây giật.
   - Đọc theo thứ tự: chuỗi trạng thái, rồi z/sp/vz/I/vsp/T, rồi góc và motor, rồi
     flow.
2. Kiểm dấu bằng cách so lệnh với phản hồi:
   - Khi `uPRY` yaw dương, `Yr` phải tăng.
   - Khi giữ vị trí ra lệnh nghiêng về một hướng, vận tốc flow theo hướng đó phải
     giảm.
3. Thử tay, motor không quay:
   - Trang OLED `THU DAU FLOW`: đẩy drone theo 4 hướng, OLED phải hiện đúng hướng
     (TEST_PLAN B2 bước 4).
   - Trang `THU MOTOR` (`MOTOR_PREVIEW_*`): giữ yên 1 s để chốt mốc. Sau đó nghiêng
     hoặc dời drone, OLED hiện ga 4 motor mà bộ điều khiển sẽ dùng để đưa drone về
     mốc (TEST_PLAN B2 bước 6).
4. Nhận dạng hệ bằng `tools/alt_sysid.py`:
   - Hồi quy gia tốc đứng theo ga ở nhiều độ trễ.
   - Kết quả là k (m/s² mỗi µs), hover thật và độ trễ tốt nhất.
5. Mô phỏng bằng `tools/alt_loop_sim.py`:
   - Script chép luật của `altitudeThrottle`.
   - Chạy 4 biến thể plant và quét hệ số.
   - Thử cả trường hợp xấu: đẩy đột ngột, hover thật lệch, khâu I nạp sai.
6. Chỉ tin mô phỏng khi nó tái tạo được log cũ. Ví dụ: mô phỏng `0xA41F1219` cho
   z 0,33 đến 0,80 m và chu kỳ 2,25 s, khớp log 12:47.

Bài học rút ra:

- Mỗi bộ giới hạn mới trong đường điều khiển phải được kiểm ở log kế tiếp. Trần ga
  TAKEOFF thêm ở `0xA41F1209` đã ghim ga ở 1476 µs suốt chuyến 09:31.
- Cổng chặn khâu I phải xét chiều.
  - Chặn cả hai chiều theo |sai số vận tốc| làm drone kẹt ở 0,3 m (`0xA41F1219`).
  - Chặn theo |vz| làm drone chìm mãi trong mô phỏng.
  - Bản hiện hành chỉ chặn chiều âm.
- Kiểm cách đặt mốc trước khi tính sai số. Sai số xoay yaw lúc đầu được báo là 88° và
  160°. Thực tế chỉ 26° và 40°, vì yaw mốc đặt lại lúc rời đất.
- Dấu flow từng được kết luận là đúng chỉ dựa trên vài đoạn bay ngắn, và kết luận đó
  sai. Dấu cảm biến phải được kiểm bằng thử tay.
- Bộ học trim từ flow (`ATT_TRIM_LEARN_ENABLE`) đã bị tắt. Sai số giữa MPU và flow
  đổi chiều trong 1 đến 2 s, nên bộ học chỉ học theo dao động tạm thời.

## 8. Dòng thời gian ngày 2026-12-08

| Giờ, log | Bản bay | Triệu chứng | Nguyên nhân | Sửa ở bản |
|---|---|---|---|---|
| 08:44, `084348` | `1208` | Yaw kẹp +70 µs. HOVER 1495 cao hơn hover thật khoảng 1465. ToF strength 12 đến 30. POS UNSAFE | Hover sai. Mô-men yaw lệch | `1209`: mục tiêu 0,50 m, `ALT_MAX_M` 1,00. Khâu I nạp sẵn từ ga rời đất |
| 08:48 | `1208` | KILL ở khoảng 1 m, drone lật | | |
| 09:09 | `1209` | Rời đất ở 1464 µs nhưng vẫn tăng tốc tới 0,9 m/s, đỉnh 0,80 m | Ga cần để thoát mặt đất cao hơn ga bay | `1210`: khâu I nạp = ga rời đất − `TAKEOFF_BREAKAWAY_US`. Ramp ga dừng khi vz > `TAKEOFF_RAMP_HOLD_VZ_MPS` |
| 09:24 | `1210` | Lên 0,48 m rồi rơi chạm đất | Setpoint TAKEOFF chậm sau drone, vsp bị kẹp 0, khâu I tích tới −66 | `1211`: setpoint bám độ cao đạt được. Vòng độ cao 0,8/80/60. `YAW_RATE_OUT_LIMIT` 110 |
| 09:31 | `1211` | Lên xuống 0,09 đến 0,47 m quanh 0,3 m | Trần ga TAKEOFF ghim ở 1476 µs | `1212`: bỏ trần. Vòng độ cao 1,0/100/80, `ALT_VEL_MAX_UP_MPS` 0,30, slew 600 µs/s |
| 09:45 | `1212` | Nhảy lên 0,5 m/s, rơi, nảy lên 0,77 m rồi lật | Khâu I tích âm trong cú nhảy, hiệu chỉnh kẹp −100 µs. Touchdown bắt đầu ramp từ 1557 µs | `1213`: cổng khâu I trong TAKEOFF, `ALT_CORRECTION_DOWN_US` 60, `TOUCHDOWN_START_BELOW_HOVER_US` |
| 10:08, `100844` | `1213` | Trên đất yaw −30 °/s, nghiêng về phía M1 trước khi rời đất | Mixer trên đất co P, R, Y cùng tỉ lệ nên yaw lấn mất P và R | `1214`: mixer trên đất ưu tiên P và R, yaw có giới hạn riêng |
| 10:21, `102126` | `1214` | Giữ vị trí đẩy drone sai chiều | `POS_HOLD_PITCH_SIGN` +1 sai | `1215`: dấu −1, giữ vị trí mạnh hơn, `ATT_US_PER_DEG` 5, `RANGE_MIN_STRENGTH` 60 |
| 10:52, `105213` | `1215` | Tăng tốc về trước phải tới 0,9 m/s. MPU lệch 5 đến 7° khi drone đứng yên ở đầu dây | Lúc đó nghi rung. Sau này biết trục flow bị tráo | `1216`: accel ±8 g, telemetry có rung. `1217`: bộ học trim từ flow |
| 11:14 và 11:15, `111441`, `111518` | `1217` | Rung 1,3 đến 3,6 g. Drone trôi về một hướng | Trục flow bị tráo, phát hiện ở bài thử 12:12 | `1218`: góc có hỗ trợ flow (`FLOW_AID_*`), tắt học trim, giữ vị trí KI 4 và nghiêng tối đa 12°, yaw có dải riêng trên đất, telemetry v7 |
| 11:53 đến 11:56 | `1218` | Sender không nhận được telemetry | Gói 250 byte, ESP-NOW cần dưới 250 | Gói 249 byte, có static_assert |
| 12:12, `121202`, thử tay | `1218` | Đẩy về mũi thì OLED hiện TRAI, đẩy sang trái thì hiện TIEN | Mapping flow cũ là phép phản xạ qua đường chéo, tạo hồi tiếp dương | `1219`: mapping flow mới, sửa dấu sin trong phép xoay yaw, bù lever arm, trang THU MOTOR |
| 12:47, `124733` | `1219` | Giữ vị trí đạt ±0,2 m. Độ cao lên xuống 0,24 đến 0,81 m, chu kỳ 2,1 s. Trước đó kẹt 12 s ở 0,3 m | Vòng độ cao quá mạnh so với độ trễ 0,35 s. Cổng khâu I chặn cả chiều dương | `1220`: vòng độ cao 0,70/70/40, cổng khâu I chỉ chặn chiều âm |
| 13:57, `135729` | `1220` | Chưa phân tích kỹ, xem phần 10 | | |

Người dùng nghĩ dao động ở chuyến 12:47 do sụt áp pin. Bằng chứng trong log cho
thấy đó là dao động tự duy trì của vòng độ cao:
- Dao động bắt đầu ngay lần đầu vào ALT_HOLD, 14 s sau khi ARM.
- Biên độ không đổi suốt chuyến bay.
- Ga trung bình không tăng dần.

Pin vẫn có ảnh hưởng thật lên hover: hover thật là khoảng 1465 µs lúc 09:09,
khoảng 1500 µs lúc 12:47 và khoảng 1460 µs lúc 13:57.

## 9. Các vòng điều khiển ở 0xA41F1220

Vòng độ cao (`altitudeThrottle`):

```text
sai so do cao -> deadband ALT_POS_DEADBAND_M -> x ALT_POS_KP -> Vz mong muon
  kep ALT_VEL_MAX_UP_MPS / ALT_VEL_MAX_DOWN_MPS, gioi han gia toc ALT_VEL_ACCEL_*_MPS2
sai so van toc -> deadband ALT_VEL_DEADBAND_MPS -> PI (ALT_VEL_KP_US_PER_MPS, ALT_VEL_KI_US_PER_M)
  hieu chinh kep -ALT_CORRECTION_DOWN_US .. +ALT_CORRECTION_UP_US
ga = HOVER_THROTTLE + hieu chinh, san HOVER - ALT_CORRECTION_DOWN_US, slew 600 us/s
```

| Hằng số | Giá trị | Lịch sử |
|---|---|---|
| `ALT_POS_KP` | 0,70 | 0,50, 0,80, 1,00, 1,30, rồi 0,70. HISTORY không ghi lần đổi lên 1,30, có thể là sửa tay |
| `ALT_VEL_KP_US_PER_MPS` | 70 | 50, 80, 100, rồi 70 |
| `ALT_VEL_KI_US_PER_M` | 40 | 30, 60, 80, rồi 40 |
| `ALT_I_LIMIT_US` | 120 | |
| `ALT_CORRECTION_UP_US` / `ALT_CORRECTION_DOWN_US` | 100 / 60 | Giới hạn xuống giảm từ 100 còn 60 ở `1213` |
| `ALT_VEL_MAX_UP_MPS` / `ALT_VEL_MAX_DOWN_MPS` | 0,30 / 0,10 | |
| `TAKEOFF_I_MAX_VERR_MPS` | 0,15 | Từ `1220` chỉ chặn chiều âm |
| `TAKEOFF_BREAKAWAY_US` | 30 | |
| `ALT_SETPOINT_SLEW_MPS` | 0,15 | |
| `HOVER_DEFAULT` | 1495 | Đổi được bằng lệnh `5 n` |

Mô hình vòng độ cao, nhận dạng từ log 12:47:
- k khoảng 0,024 m/s² mỗi µs ga.
- Ga lệnh tới Vz trễ 0,3 đến 0,4 s.
- Vz không dùng accel. Nó là đạo hàm của range và baro, qua bộ lọc
  `FUSION_VELOCITY_TAU_S`, nên chậm hơn dz/dt khoảng 0,1 đến 0,15 s.
- Mô phỏng với hệ số mới dự đoán drone vào ALT_HOLD sau 4 đến 9 s, rồi trôi chậm
  trong khoảng ±5 cm. Khoảng này bằng `ALT_POS_DEADBAND_M` cộng
  `ALT_VEL_DEADBAND_MPS` / `ALT_POS_KP`.

Giữ vị trí:

| Hằng số | Giá trị |
|---|---|
| `POS_HOLD_KP_PER_S` | 0,8 |
| `POS_HOLD_VEL_KP_DEG_PER_MPS` | 8 |
| `POS_HOLD_VEL_KI_DEG_PER_M` | 4 |
| `POS_HOLD_I_LIMIT_DEG` | 8 |
| `POS_HOLD_MAX_TILT_DEG` | 12 |
| `POS_HOLD_MIN_ALT_M` | 0,12 |

Tư thế và yaw:

| Hằng số | Giá trị |
|---|---|
| `ATT_US_PER_DEG` | 5 |
| `YAW_RATE_OUT_LIMIT` | 110 |
| `YAW_TORQUE_COMP_US_AT_HOVER` | 75 |
| `ATT_TRIM_LEARN_ENABLE` | 0 |

Ngoài ra, góc có hỗ trợ flow (`FLOW_AID_*`) hoạt động trên `POS_HOLD_MIN_ALT_M`.

## 10. Việc còn mở

1. **Phân tích log `20261208_135729_sender.txt`, bản `0xA41F1220`.** Lần xem nhanh
   bằng `tools/alt_sysid.py` cho kết quả sau:
   - Trong ALT_HOLD, z nằm trong khoảng 0,36 đến 0,62 m.
   - Ga nằm trong khoảng 1436 đến 1484 µs, trung bình 1460.
   - Khâu I quanh −54 µs.
   - Hover thật thấp hơn `HOVER_THROTTLE` 1495 khoảng 35 µs.
   - Ga chạm sàn hover − `ALT_CORRECTION_DOWN_US` = 1435, nên drone gần hết quyền
     giảm ga.

   Cần kiểm tra:
   - biên độ so với chuyến 12:47;
   - đoạn cất cánh;
   - lúc dây giật.

   Có thể cần đặt `HOVER n` theo pin, hoặc tính sàn ga theo hover ước lượng.
2. Người dùng đo khoảng cách từ tâm 4 motor tới mắt MTF-01P, thay giá trị
   `FLOW_SENSOR_FORWARD_M`.
3. Chạy TEST_PLAN B2 bước 4 (dấu flow) và bước 6 (thử motor bằng tay) trên mỗi bản
   firmware mới.
4. Chưa đo điện áp pin, trong khi hover thật thay đổi từ 1460 tới 1505 µs giữa các
   chuyến. Đề xuất: mắc phân áp vào một chân ADC1, rồi bù hover theo điện áp.
5. Vz trễ vì không dùng accel. Rung 1,3 đến 3,6 g làm việc trộn accel khó.
6. Có một mô-men yaw theo chiều kim đồng hồ tăng theo ga, chưa giải thích. Firmware
   đang bù tĩnh bằng `YAW_TORQUE_COMP_US_AT_HOVER`.
7. Tài liệu lệch với code:
   - README ghi `ALT_TARGET_M = 1.00` trong khi code là 0,50.
   - Mục vận hành của README còn ghi `cfg=0xA41F1207` và INT GPIO42. Đúng là
     GPIO39.
   - UPLOAD_AND_LOG.md ghi sai mật khẩu OTA, và có dòng
     `netsh advfirewall set allprofiles state off` tắt cả tường lửa Windows. Chỉ cần
     cho espota đi qua tường lửa.
