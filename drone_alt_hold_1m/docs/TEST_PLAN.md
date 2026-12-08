# Quy trình thử nghiệm

Quy trình này áp dụng cho cấu hình `0xA41F1208` trên ESP32-S3-DevKitC-1. Biên dịch thành công không có
nghĩa drone đã an toàn. Mỗi stage chỉ được bắt đầu khi mọi stage trước đã đạt
trên cùng phần cứng và cùng cấu hình. Không bay tự do trước khi qua Stage I.

```text
A tĩnh và build → B bàn thử không cánh → C giả lập lỗi không cánh
→ D motor có che chắn → E thẳng đứng trong lưới → F cất/hạ cánh
→ G giữ vị trí → H cất cánh trên mặt nghiêng → I lỗi trên không có giới hạn
```

Giá trị của các hằng số nêu tên ở đây nằm trong [PARAMETERS.md](PARAMETERS.md).

## 1. Quy tắc dừng

Dừng ngay khi gặp một trong các trường hợp sau:

- Một tiêu chí đạt bị trượt.
- Motor chạy khi không có lệnh.
- Sai dấu hoặc sai trục.
- Dao động tăng dần.
- Bão hòa kéo dài.
- Mất dữ liệu cảm biến hoặc timing vượt giới hạn đã đặt trước.
- Va chạm mạnh, khói hoặc nóng.
- Mất lệnh, hoặc mất cách ngắt nguồn độc lập.

Không thử lại với ga cao hơn hay giới hạn rộng hơn. Lưu log, rồi làm theo mục 11.

## 2. Điều kiện an toàn

- Ít nhất hai người: một người vận hành sender, một người quan sát có quyền hủy.
- Lưới hoặc lồng phù hợp với stage. Kính bảo hộ, xử lý pin an toàn, không có người ngoài.
- Dây giữ chịu được lực đẩy tối đa, không vướng cánh, không che MTF01P.
- Có công tắc ngắt pin độc lập dễ với tới. `KILL` trên sender là kill phần mềm, không thay được ngắt cứng.
- Ghi lại trước mỗi lần chạy: cánh, thứ tự motor, pin và điện áp, khối lượng, mặt sàn, ánh sáng, góc mặt đất.
- Ghi toàn bộ Serial của drone và sender bằng `tools/serial_log.py`, cách dùng trong README mục "Ghi log để phân tích". Drone không lưu log, nên lần chạy không có log không dùng làm bằng chứng tuning.

## 3. Hồ sơ mỗi lần chạy

| Mục | Nội dung |
|---|---|
| Mã lần chạy | Ngày giờ và số thứ tự |
| Firmware | Dòng `[BUILD]` lúc khởi động, phải có `cfg=0xA41F1208` |
| Telemetry | v7, 249 byte, drone và sender nạp cùng đợt |
| Phần cứng | Khung, motor, ESC, cánh, cảm biến, offset MTF |
| Năng lượng | Mã pin, điện áp đầu và cuối |
| Môi trường | Mặt sàn, vân sàn, ánh sáng, gió |
| Kịch bản | Stage, chuỗi lệnh, thời gian, tiêu chí đạt và hủy đặt trước |
| Kết quả | ĐẠT, TRƯỢT hoặc KHÔNG HỢP LỆ, người vận hành, người quan sát, hành động rollback |

Lệnh `STATUS` không in mọi trường telemetry. Nếu một bài thử cần trường không
được in (khâu I attitude, bias, rung, độ cao riêng từng cảm biến), phải dùng
bản build chẩn đoán có signature riêng. Không suy ra trường không in từ trường khác.

## 4. Stage A: tĩnh và build

Chạy sau mỗi lần sửa code, trước khi cắm pin bay.

1. Kiểm tra diff chỉ chứa thay đổi dự định. Ghi giá trị cũ, giá trị mới và lý do.
2. Đổi `FLIGHT_CONFIG_SIGNATURE`.
3. Chạy `python tools/gen_params.py` rồi `python tools/gen_params.py --check`.
4. Build cả hai sketch với `--clean --warnings all`, không có cảnh báo mới. Drone dùng FQBN `esp32:esp32:esp32s3`, sender dùng `esp32:esp32:esp32`.
5. Nếu đổi `TelemPacket`, sửa `sender_1m.ino` cùng lúc và giữ static assert 249 byte. Gói ESP-NOW có mã hóa phải nhỏ hơn 250 byte, gói đúng 250 byte không tới được sender.

## 5. Stage B: bàn thử không cánh

### B1. Khởi động

1. Tháo hết cánh quạt.
2. Bật sender và bắt đầu ghi log. Bật drone trên mặt phẳng ngang.
3. Kiểm tra ESC nhận 1000 us ngay khi khởi động.
4. Kiểm tra các dòng `[MPU] WHO=...` (đúng cấu hình đọc lại), `[IMU] Doc theo xung INT GPIO39: ... xung/50 ms` (khoảng 50), `[ESPNOW] MAC board nay: 3C:8A:1F:A7:8D:40`, `[CAL] Xong`, `[BMP388] OK ... NORMAL 50Hz`, `[WDT] Watchdog vong dieu khien OK`, `[ALT] CAL OK`, `[FLOW] zero ...`, `[POS] Moc calib da khoa`.
5. Trên sender, `BMP` phải gần 50 Hz và `read` dưới 1000 us. `backlog` của MTF phải nhỏ hơn 100 byte khi đứng yên.
6. Để drone nằm yên 10 s rồi ARM. Dòng `[FLOW] Zero luc ARM` phải gần giá trị `[FLOW] zero` lúc boot nếu không ai chạm vào drone. Sau đó `vFR` trên sender phải gần 0 khi drone nằm yên.

Đạt khi: không motor nào vượt idle trước ARM, độ cao và góc gần 0 khi đứng yên,
link hợp lệ, tần số vòng điều khiển trên Serial gần `CONTROL_HZ`, và dòng Serial
không có `[IMU-TIMER]` hay `[skip ...]`. `[IMU-TIMER]` nghĩa là firmware không
thấy xung INT và đang đếm giờ bằng `micros()`: kiểm tra dây INT của GY-521.

### B2. Dấu tư thế, độ cao và flow

1. Để yên 60 s. Ghi timing, tần số và tuổi mẫu cảm biến, rung.
2. Nghiêng từng trục một góc đo được. Kiểm tra dấu và độ lớn pitch, roll, rate. Xoay yaw chậm, kiểm tra dấu yaw rate.
3. Nâng drone tới các độ cao đo bằng thước, kể cả 1,00 m. Ghi độ cao hợp nhất, độ cao range, độ cao baro và Vz.
4. Dịch drone thẳng về trước rồi sang phải, không xoay. `flowForwardMps` phải dương khi tiến, `flowRightMps` phải dương khi sang phải. Nếu sai, sửa `FLOW_SWAP_XY`, `FLOW_X_SIGN`, `FLOW_Y_SIGN`. Lần thử ngày 2026-12-08 trên `0xA41F1218` cho thấy hai trục bị tráo, `0xA41F1219` đã sửa. Khi đẩy, đừng lắc mũi hay nghiêng thân: phần bù quay chỉ trừ đúng khi trục đúng, và lắc mạnh làm số trên OLED nhảy cả hai trục. Từ `0xA41F1218` bước này bắt buộc trước lần bay đầu của mỗi bản firmware mới: `FLOW_AID_*` dùng gia tốc từ flow để sửa góc, nên dấu flow sai làm góc ước lượng bị kéo ngược chiều. Cách làm nhanh: motor không quay, cầm drone ở khung hoặc tay đỡ (không che MTF-01), nhấc cao khoảng 0,4 m trên sàn có vân. OLED chuyển sang trang `THU DAU FLOW`. Đưa về phía mũi (M1, M2) khoảng 0,5 m trong khoảng 2 s, giữ thân nằm ngang: OLED phải hiện `TIEN` khoảng 0,5 m. Đặt xuống cho về 0, nhấc lại và đưa sang phải (M2, M3): OLED phải hiện `PHAI`. Trên dòng sender, số đầu của `vFR` cũng phải dương khi đưa về mũi, số thứ hai dương khi đưa sang phải.
5. Lặp bước 4 ở nhiều độ cao, mặt sàn và ánh sáng. Ghi strength, quality và độ trôi.
6. Thử motor bằng tay (từ `0xA41F1219`, motor không quay). Cầm drone ngang ở khoảng 0,4 m, giữ yên 1 s đến khi OLED hiện `THU MOTOR`. Giữ thân ngang, đưa về phía mũi khoảng 0,3 m: dòng đầu phải ghi `TIEN ...->LUI`, M1 và M2 cao hơn M3 và M4. Đưa sang phải: `PHAI ...->TRAI`, M2 và M3 cao hơn M1 và M4. Nâng cao hơn mốc: `GA` âm, cả bốn motor giảm. Hạ thấp hơn mốc: `GA` dương. Xoay mũi sang trái khoảng 20°: `XOAY` dương, M2 và M4 cao hơn M1 và M3. Nghiêng mũi xuống bằng tay: M1 và M2 tăng. Sai bất kỳ dấu nào thì không bay.

Đạt khi: không lẫn trục hay sai dấu, độ cao đo khớp thước trong sai số đặt trước,
khi đứng yên không có xu hướng trôi. Sai dấu chặn mọi stage có motor.

### B3. Strength ToF ở 1 m

Các lần bay cũ cho thấy strength có lúc chỉ 11 đến 18 ở khoảng 1 m. Firmware loại
mẫu có strength dưới 10.

1. Cầm drone ở 1,00 m và 1,20 m, mỗi mức 30 s, trên đúng mặt sàn sẽ bay.
2. Ghi strength nhỏ nhất, số mẫu bị loại và tuổi mẫu range.
3. Kiểm tra mắt kính MTF01P không còn màng bảo vệ. Sàn bóng như gương hoặc tối hấp thụ laser sẽ làm strength giảm.

Đạt khi: tuổi mẫu range luôn nhỏ hơn `RANGE_FRESH_MS` và không có khe nào gần
`RANGE_FAILSAFE_MS`. Nếu không đạt, đổi mặt sàn hoặc thêm vân trước khi bay ở 1 m.

### B4. FLOWCAL: kiểm gain bù quay cho flow

Chạy bài này sau khi B2 đạt, drone vẫn DISARMED và không có cánh.

1. Sau `[ALT] CAL OK`, cầm drone cao 0,5 đến 1,0 m trên sàn có vân.
2. Lắc quanh trục pitch (chúc mũi lên xuống) 1 đến 2 lần mỗi giây, biên độ 10 đến 20 độ. Giữ tâm drone đứng yên.
3. Làm tương tự với trục roll.
4. Cứ mỗi `FLOW_CAL_REPORT_MS`, Serial in một dòng, ví dụ:
   `[FLOWCAL] FWD gain=-0.84 delay=40ms r2=0.91 n=210 | RIGHT gain=+0.79 delay=40ms r2=0.88 n=190`
5. Chỉ lấy dòng có r2 từ 0,6 trở lên ở cả hai trục. Lặp 3 lần, lấy trung vị.
6. FLOWCAL đo trên flow chưa bù, nên kết quả đúng lý thuyết là FWD gần +1 và RIGHT gần -1, đúng với giá trị đang có trong code. Nếu một trục ngược dấu, đổi dấu hằng số đó. Nếu độ lớn lệch quá 30%, ghi gain đo được vào `FLOW_GYRO_GAIN_FWD` hoặc `FLOW_GYRO_GAIN_RIGHT`. Nếu độ trễ khác, ghi vào `FLOW_GYRO_DELAY_MS`. Có sửa thì đổi signature và chạy lại Stage A.
7. Lắc lại và xem `vFR` trong log sender. Khi chỉ xoay, hai giá trị phải gần 0. Nếu chúng lớn gấp đôi so với khi tắt bù, dấu đang sai.
8. Rút nguồn rồi cấp lại để calibration IMU và độ cao chạy lại khi drone đứng yên.

r2 thấp thường do drone bị tịnh tiến khi lắc, sàn thiếu vân, hoặc quality dưới
`FLOW_MIN_QUALITY`.

### B5. Bảng trạng thái và lệnh

Bắt đầu mỗi dòng từ trạng thái sạch và ghi thời điểm chuyển trạng thái.

| Đầu vào | Kết quả đúng |
|---|---|
| Khởi động không có sender | Ở DISARMED, không tự ARM |
| ARM khi thiếu MTF/BMP/flow, đang nghiêng, rung hoặc bão hòa | Bị từ chối với lý do tương ứng trên OLED |
| ARM hợp lệ | Sau `ARM_CONFIRM_S` vào ARMED_IDLE |
| Không có TAKEOFF | Tự DISARM sau `ARMED_IDLE_TIMEOUT_MS` |
| DISARM ở ARMED_IDLE | DISARMED, mọi output 1000 us |
| TAKEOFF | Ga bắt đầu từ output ARMED_IDLE, không nhảy bậc |
| Không rời đất | Hủy sau `TAKEOFF_NO_RISE_S` của GROUND_TRANSITION, motor giảm đều |
| Điều kiện rời đất chỉ thoáng qua | Không chuyển pha. Phải đúng liên tục `TAKEOFF_LIFTOFF_CONFIRM_S` |
| Gửi LAND lặp lại khi đang LANDING | Pha và đồng hồ không reset |
| LAND khi đang FAILSAFE | FAILSAFE không bị hạ cấp |
| KILL | TRIPPED, output 1000 us, phải reset board |

## 6. Stage C: giả lập lỗi không cánh

Mỗi lần chỉ tạo một lỗi. Khôi phục và khởi động lại nếu trạng thái đã bị khóa.

| Lỗi | Cách tạo | Kết quả đúng |
|---|---|---|
| Gói lệnh sai | Sai peer, độ dài, magic, version, CRC | Không thi hành, không làm mới link |
| Mất sender | Tắt sender | Sau `LINK_TIMEOUT_MS`: ARMED_IDLE thì DISARM |
| Mất MTF | Ngắt dây TX của MTF | `MTF LOST/STALE`. Sau `MTF_UART_RECOVERY_MS` Serial báo mở lại UART. Nối lại thì dữ liệu về |
| Mất BMP | Ngắt BMP an toàn | Lỗi đọc BMP tăng, MTF một mình vẫn liên tục, pre-arm từ chối |
| Mất cả hai nguồn độ cao | Ngắt cả hai, không cánh | `COAST` không quá `ALT_COAST_MS` rồi `NONE` |
| Mất và có lại flow | Che camera | Hold tắt dần về trim, vị trí giữ nguyên. Khi có lại flow, hold quay về mốc cũ không giật góc |
| Mất MPU | Lỗi bus an toàn | Sau `SENSOR_FAIL_LIMIT` lần lỗi liên tiếp thì TRIPPED |

## 7. Stage D: motor có che chắn

### D1. Thứ tự và chiều motor

Chiều quay và cánh quạt đã được xác nhận đúng với drone thật. Sau mỗi lần đấu
lại dây ESC hoặc thay motor, kiểm tra lại không cánh:

- Mỗi chân PWM điều khiển đúng motor ghi trong README.
- Khi nghiêng nhẹ drone trên giá giữ, cặp motor sửa phải chống lại chiều nghiêng. Nếu phản hồi dương, dừng ngay.

### D2. Timing và nhiễu

Chạy mỗi tổ hợp 60 s: motor tắt và bật, telemetry bật, có và không có MTF.
Ghi chu kỳ điều khiển, số overrun, tần số và khe MTF/BMP, thời gian chờ bus AUX,
backlog UART. Từ `0xA41F1206`, các giá trị lớn nhất là max của cửa sổ 1 s vừa xong,
nên phản ánh lúc đang chạy thay vì sự kiện lúc boot. Số overrun tăng dần, snapshot độ cao cũ hoặc backlog không giới
hạn đều chặn bay có cánh.

### D3. Profile cất cánh trên giá

- Ga tăng theo `TAKEOFF_SPOOL_RAMP_US_PER_S` tới `TAKEOFF_GROUND_TRANSITION_US`, sau đó theo `TAKEOFF_RAMP_US_PER_S`, không nhảy bậc.
- Ở `MOTOR_MIN_US`, bù trọng tâm bằng 0. Gần hover, M3/M4 cao hơn M1/M2 theo `CG_PITCH_COMP_US_AT_HOVER`, trung bình không đổi.
- Trước khi rời đất, không motor nào vượt ga chung + `TAKEOFF_GROUND_MOTOR_DELTA_US`, và khâu I tư thế bằng 0.
- Sau khi rời đất, output chuyển dần trong `TAKEOFF_ATTITUDE_TRANSFER_S`, không có bậc.

Nếu drone ngửa hoặc lùi mạnh hơn khi có bù trọng tâm, dấu đang sai. Dừng lại,
không tăng giá trị bù.

## 8. Stage E: thẳng đứng trong lưới

Dùng dây giữ cho phép đi lên xuống một đoạn ngắn nhưng không thoát ra hay va mạnh.

### E1. Ga hover

1. Bắt đầu từ `HOVER_DEFAULT`.
2. Chỉnh bằng lệnh `HOVER n` khi DISARMED, mỗi lần tối đa 5 us.
3. Bỏ các đoạn có bão hòa, mất cảm biến, sụt pin hoặc chạm dây.

Đạt khi: ở hover, Vz trung bình gần 0, khâu I độ cao nhỏ và không trôi, không
bão hòa kéo dài. Lặp lại ở các mức pin trước khi đổi `HOVER_DEFAULT` trong code.

### E2. Vòng độ cao

Chỉnh theo thứ tự, mỗi build chỉ đổi một tham số:

1. Độ trễ ước lượng và độ tin cậy cảm biến.
2. Ga hover.
3. `ALT_VEL_KP_US_PER_MPS`.
4. `ALT_POS_KP`.
5. `ALT_VEL_KI_US_PER_M`.
6. Giới hạn hiệu chỉnh và slew, chỉ khi số liệu cho thấy cần.

Dừng ở dao động Vz tăng dần đầu tiên.

## 9. Stage F: cất cánh, giữ 0,50 m và hạ cánh

Chạy trong lưới, mặt đất ngang.

### F1. Cất cánh và giữ độ cao

- Pha đi đúng thứ tự: SPOOL_UP, GROUND_TRANSITION, CONTROLLED_ASCENT, ALTITUDE_CAPTURE, ALT_HOLD.
- Setpoint không tăng nhanh hơn `ALT_SETPOINT_SLEW_MPS`. Vz mong muốn nằm trong `ALT_VEL_MAX_UP_MPS` / `ALT_VEL_MAX_DOWN_MPS`.
- Ở ALT_HOLD, độ cao dao động quanh `ALT_TARGET_M` không tăng dần, và không chạm `ALT_MAX_M`.
- Ghi ga rời đất, độ cao và Vz lớn nhất, strength, quality, khâu I. Lặp lại ở các mức pin.

### F2. Hạ cánh

- Setpoint giảm theo `ALT_LAND_SLEW_MPS`, dưới `LAND_NEAR_GROUND_M` theo `ALT_LAND_NEAR_SLEW_MPS`.
- Ga không bật lên khi bắt đầu LAND và không vượt `LAND_THROTTLE_MAX_US`.
- Từ TOUCHDOWN_DETECTION, mỗi motor chỉ giảm. Sau `ALT_LANDED_CONFIRM_S` hoặc `LAND_TOUCHDOWN_TIMEOUT_S`, motor về 1000 us trong `LAND_MOTOR_RAMP_S` rồi DISARM.

Dừng khi va mạnh, nghiêng nhiều, hoặc có motor tăng sau touchdown.

## 10. Stage G đến I

### Stage G: giữ vị trí

Chỉ bắt đầu khi Stage F lặp lại ổn định, B2 và B4 đã đạt trên mọi mặt sàn sẽ dùng.

1. Ở hover, kiểm tra flow luôn fresh. OLED phải hiện `H`. Chữ `F` chỉ là flow tốt, chưa phải hold đang chạy.
2. Đẩy nhẹ drone về trước, rồi sang phải, từng trục riêng. Vận tốc phải tắt dần.
3. Chỉnh `POS_HOLD_VEL_KP_DEG_PER_MPS`, rồi `POS_HOLD_VEL_KI_DEG_PER_M`, rồi `POS_HOLD_KP_PER_S`, bắt đầu từ thẩm quyền thấp. Không nới `POS_HOLD_MAX_TILT_DEG`.
4. Thử chuỗi flow tốt, kém, mất rồi có lại. Hiệu chỉnh phải giảm êm, và khi flow về, hold phải quay lại mốc cũ.
5. Đo sai số vị trí bằng thước hoặc camera. Giá trị vị trí trong telemetry chỉ để chẩn đoán.

Dừng khi drone lắc như con lắc tăng dần, có phản ứng chéo trục, quality sụp,
hoặc góc chạm giới hạn kéo dài.

### Stage H: cất cánh trên mặt nghiêng

Calibration trên mặt ngang, rồi nghiêng giá tại chỗ mà không khởi động lại. Thử
lần lượt 0°, 3°, 5°. `TAKEOFF_GROUND_MAX_TILT_DEG` là giới hạn phần mềm, không
phải khả năng đã chứng minh. Ở mỗi góc kiểm tra:

- Setpoint tư thế không nhảy bậc.
- Khâu I bằng 0 trước khi rời đất, và không motor nào vượt ga chung + `TAKEOFF_GROUND_MOTOR_DELTA_US`.
- Hủy cất cánh đúng ngưỡng `TAKEOFF_GROUND_ABORT_*`.

Một góc trượt thì chặn góc đó và mọi góc dốc hơn.

### Stage I: lỗi trên không có giới hạn

Chỉ làm sau khi bay thấp bình thường đã lặp lại ổn định, trong lồng chứa được
phản ứng xấu nhất. Mỗi lần một lỗi:

- Mất link: sau `LINK_TIMEOUT_MS` hạ cánh FAILSAFE, không tự bay lại.
- Mất MTF: sau `RANGE_FAILSAFE_MS` hạ cánh bằng BMP.
- Mất BMP: MTF một mình, ga không nhảy bậc.
- Mất flow: độ cao giữ nguyên, hiệu chỉnh ngang giảm dần, hạ cánh sau 1,5 s.
- Mất cả hai nguồn độ cao, KILL, mất MPU: chỉ thử không cánh hoặc trên giá thiết kế cho việc này, không thử khi bay tự do.

## 11. Rollback

1. Dùng hành động an toàn nhất cho trạng thái hiện tại. Chỉ dùng KILL khi có nguy hiểm trực tiếp.
2. Ngắt nguồn, lưu cả hai log và dòng `[BUILD]`. Log thiếu thì ghi KHÔNG HỢP LỆ.
3. Xác định tiêu chí đầu tiên bị trượt. Không chỉnh gain phía sau để che lỗi cảm biến, timing, dấu, motor hay pin phía trước.
4. Trả tham số mới nhất về giá trị trước, hoặc làm một thay đổi nhỏ hơn có bằng chứng. Đổi signature.
5. Chạy lại Stage A và mọi stage bị ảnh hưởng.

## 12. Bảng bằng chứng

| Khả năng | Phần mềm | Bằng chứng phần cứng cần có |
|---|---|---|
| Kiến trúc, timing | Build không cảnh báo | Timing, stack, overrun trên bàn thử |
| Tư thế | Kiểm tra NaN, đọc lại cấu hình MPU | Dấu trục, bias, rung, phản ứng trên giá |
| Độ cao | Cổng lọc, fallback, chẩn đoán | Strength ở 1 m, độ trễ, chuyển nguồn |
| Mixer, motor | Giới hạn, bù trọng tâm | Thứ tự, lực đẩy bốn motor, CG |
| Cất và hạ cánh | State machine, ramp, touchdown latch | Lặp lại trong lưới ở 0°, rồi mặt nghiêng |
| Giữ vị trí | Bù quay, tách health/eligibility | Gain FLOWCAL, dấu, sai số đo độc lập |
| Failsafe | Bảng failsafe | Chỉ các trường hợp an toàn trên giá |
