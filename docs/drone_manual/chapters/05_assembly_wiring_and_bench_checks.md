# Chương 5. Lắp ráp, đấu nối và kiểm tra từng bước

Mục tiêu của chương này là một khung lắp có BOM nhận dạng được, dây nguồn/tín hiệu kiểm được, trục/motor ghi rõ và đầu ra về dừng đúng. Chưa có yêu cầu bay. Các bước thấp hơn phải qua trước khi bước cao hơn có ý nghĩa: cảm biến không đọc được vì rail sai không phải lỗi bộ ước lượng; motor chạy nhầm vị trí không phải lỗi PID.

Các chân trong bảng được xác minh từ source và signal nets. Vị trí motor, pinout connector, định mức nguồn và quay trên airframe vẫn cần kiểm thực tế. Sơ đồ mới có điều kiện được dùng làm bản thiết kế để hoàn tất theo module thật; không dùng nguyên `main/drone.fzz` để cấp nguồn vì artifact đó chưa có mạng nguồn hợp lệ đầy đủ.

## 5.1. BOM để lắp một hệ thống có thể kiểm chứng

Bảng kê vật tư (bill of materials, BOM) phải đủ để người khác biết đúng thứ được lắp. Một dòng “4 motor” chưa đủ tái tạo lực đẩy hoặc dòng điện. Dùng bảng sau làm phiếu nhận dạng; để trống rõ ràng các ô chưa biết thay vì điền generic model.

| Hạng mục | Số lượng/vai trò | Dữ kiện cần điền trước mốc kiểm tra liên quan |
|---|---|---|
| Khung/chân đáp/mount | 1 bộ | Model/kích thước, mass, arm, điểm đáy, CG |
| Motor | 4 | Model/KV, rated voltage, shaft/mount, quay thật |
| Cánh | 4 phù hợp + dự phòng | Diameter/pitch, CW/CCW, chiều tạo lực, clearance |
| ESC | 4 | Model/revision, điện áp/dòng điện/nhiệt, có hay không nguồn cấp điện tử (BEC), mức tín hiệu/tần số xung |
| Pin và connector | Theo bộ lực đẩy thật | Chemistry/cell/Vfull, capacity, rating, polarity |
| Bảng phân phối nguồn (PDB)/đường phân phối | 1 hệ | Định mức dòng điện/điện áp, dây/connector, đường hồi dòng |
| Bộ hạ áp (buck)/BEC cấp nguồn logic | Theo thiết kế nguồn | Dải điện áp vào, đầu ra 5 V/dòng điện/nhiệt/ripple |
| Regulator 3V3/breakout phù hợp | Theo rail module | Budget, điện trở kéo lên/bộ chuyển mức logic (level shifter), đầu ra ổn định |
| ESP32 classic DevKit | 1 | Board/revision, VIN/USB/backfeed, schematic |
| MPU module | 1 | ChipID, rail, address, axes, mount |
| MTF family | 1 | Variant/firmware, VCC/logic, cable pinout, lens |
| BMP3xx breakout | 1 | ChipID, rail, I2C straps, pressure vent |
| OLED SSD1306 | 1 nếu dùng | Rail/address/pull-up; không cập nhật khi bay |
| Sender ESP-NOW | 1 hệ | Board/cấu hình/session, nút LAND/KILL/link test |
| Battery monitor đề xuất | 1 | Divider/ADC1 hoặc monitor phù hợp, hiệu chuẩn |
| Dây/tụ/mount/connectors | Theo load thực | Rating/polarity/strain relief, không giá trị tụ giả |
| External pose anchor | Chỉ cấp ANCHORED | Chưa chốt hardware; hệ trục/extrinsic/độ trễ phải kiểm |

Dụng cụ trên bàn thử: đồng hồ vạn năng số (DMM), nguồn giới hạn dòng phù hợp điện áp/tải nếu có, máy hiện sóng (oscilloscope/scope) để đo điện áp theo thời gian và gợn nguồn (ripple), máy phân tích logic (logic analyzer) để đo xung số và thời gian cạnh xung; thêm thước, cân, giá thử chắc, máy nạp/logger và đầu ngắt nguồn vật lý. Chỉ DMM chưa đủ xác minh độ rộng xung PWM hoặc sụt áp ngắn; đo từng loại bằng dụng cụ phù hợp.

**Thực hành 5.1 — khóa BOM.** Đầu vào: toàn bộ linh kiện chưa cấp điện, nhãn/manual và bảng trên.

1. Điền model/revision/rail/rating có nguồn; chụp hai mặt module và connector.
2. Ghi mọi mục chưa rõ bằng `CẦN XÁC MINH`; chỉ ra bước nào bị chặn bởi mục đó.
3. Cân khung đầy đủ và đo CG/arm/lever arm theo chương 2.
4. Tạo hardware/cấu hình ID gắn với bộ lắp; thay pin/cánh/mount có ảnh hưởng phải cập nhật.

Mong đợi: không còn nghi vấn polarity hoặc voltage trước cấp điện, biết mục nào còn cần đo động. Fail nếu model ESC/pin được lấy từ hình part generic. Dừng cấp nguồn khi exact rail/polarity chưa biết; vẫn có thể tiếp tục đo cơ khí và chuẩn bị firmware không nối motor.

## 5.2. Sơ đồ nguồn và cách hiểu đường hồi dòng

![Sơ đồ nguồn có điều kiện](../figures/05_power.svg)

*Hình 5.1. Đường nguồn đề xuất thay hướng dẫn Fritzing cũ. VBAT tới PDB/ESC; buck/BEC đã xác minh tới rail 5 V; regulator 3V3 hoặc đường regulator/breakout đúng module cấp rail logic. Đây không phải xác nhận phần cứng đã lắp. GND chung cung cấp reference tín hiệu, còn đường dòng motor đi riêng về nguồn.*

Một nguồn 5V và một rail 3V3 phải có phần chuyển đổi điện áp thật phù hợp; đường mũi tên không có nghĩa dùng dây nối thẳng 5V thành 3V3. Nếu dùng regulator trên DevKit cho một số load, phải kiểm schematic, dòng định mức và nhiệt của board. Nếu breakout tự có regulator, cấp vào đúng input được hãng cho phép và kiểm pull-up logic không lên 5V. Tất cả quyết định này được ghi trong BOM riêng của airframe.

Battery monitoring dùng divider theo công thức:

```text
V_adc = V_bat * R_low / (R_high + R_low)
V_bat = V_adc * (R_high + R_low) / R_low
P_Rtotal ≈ V_bat² / (R_high + R_low)
```

R [Ω], V [V], P [W]. R_high từ VBAT tới node ADC, R_low từ node tới GND. Chọn theo pin đầy thật và dải ADC calibrated với dự trữ, nguồn trở kháng/bộ lọc theo tài liệu MCU và sai số R/ADC. GPIO34 ADC1 là đề xuất input-only; chưa có code voltage monitor trong firmware cũ.

**Ví dụ minh họa thiết kế divider, không phải BOM flight:** giả sử nguồn thử tối đa 12 V, cần node ≤2,0 V theo bài, ratio phải ≤1/6. R_high=50 kΩ và R_low=10 kΩ cho 2,0 V lý tưởng. Nếu pin đầy thực tế vượt 12 V, ratio này không còn đủ dự trữ. Không dùng cặp R ấy trước khi biết cell/ADC range/resistor tolerance và kiểm response bằng DMM. Ngưỡng LAND pin phải theo chemistry/cell/load; sách không mặc định 3S hoặc 4S.

**Thực hành 5.2 — G0 continuity và rail.** Đầu vào: BOM, nguồn đã nhận dạng, DMM; cánh tháo, ESC signal/motor chưa kích, có đầu ngắt.

1. Ngắt mọi nguồn và USB. Kiểm polarity connector, continuity GND, không short rail↔GND; nhớ tụ có thể làm số điện trở thay đổi lúc đo.
2. Trace đường pin→PDB→ESC và pin→regulator; chắc rằng VBAT không nối vào GPIO/3V3/sensor logic.
3. Cấp riêng regulator bằng nguồn giới hạn dòng phù hợp khi có; đo đầu ra trước nối board/sensor. Không chọn giới hạn dòng tùy ý mà không theo load/module.
4. Nối logic từng phần, đo rail ngay tại tải và dòng điện tăng thêm; kiểm startup/nhiệt/ripple theo chương 4.
5. Kiểm GND ESC signal chung logic nhưng hồi dòng motor không qua dây sensor. Đánh dấu power/signal và strain relief.
6. Kiểm phương án USB+external theo schematic/backfeed trước dùng đồng thời; không ghép nhiều +5V BEC chưa được hãng cho phép.
7. Ghi measured rails, min/max dưới load, polarity/continuity và kết luận pass/fail.

Mong đợi: điện áp đúng định mức exact module, không short/reset/nóng, đường hồi có chủ ý. Fail nếu chưa nối MTF GND mà vẫn mong UART ổn, hoặc regulator input/đầu ra chỉ dựa ảnh cũ. Dừng nguồn ngay khi rail sai/dòng điện bất thường; tháo tải và tìm lỗi trước bật lại. G0 chưa pass thì không nối cánh và không ARM.

## 5.3. Bảng chân tín hiệu dùng số GPIO

![Sơ đồ tín hiệu](../figures/05_signals.svg)

*Hình 5.2. Tín hiệu theo source: hai bus I2C, UART1 MTF, bốn PWM ESC và battery ADC đề xuất. TX/RX đặt tên theo thiết bị sở hữu chân. Mỗi đường cần GND chung/mức logic phù hợp dù hình ưu tiên vẽ signal để dễ đọc.*

| Tín hiệu | GPIO/bus | Đấu nối và điều kiện |
|---|---|---|
| MPU SDA | 32, I2C controller0 | SDA module; pull-up logic 3V3 |
| MPU SCL | 33, I2C controller0 | SCL module; code nhắm 400 kHz |
| MPU address | 0x68 trong code cũ | AD0 theo module; ID không suy từ address |
| BMP/OLED SDA | 21, I2C controller1 AUX | Chung SDA, địa chỉ không trùng |
| BMP/OLED SCL | 22, AUX | Chung SCL, một owner/mutex |
| BMP address | Probe 0x76/0x77 | SDO chọn address, CSB chọn I2C đúng breakout |
| OLED address | 0x3C trong source | Xác nhận module thật; không cập nhật lúc bay |
| MTF TX | Sensor TX→19 RX1 | 115200,8N1; logic 3V3 |
| MTF RX | Sensor RX←23 TX1 | Chỉ nối khi cần cấu hình; logic 3V3 |
| M1 trước trái FL/CW | 26, LEDC0 | ESC signal + signal GND |
| M2 trước phải FR/CCW | 13, LEDC1 | ESC signal + signal GND |
| M3 sau phải BR/CW | 14, LEDC2 | ESC signal + signal GND |
| M4 sau trái BL/CCW | 27, LEDC3 | ESC signal + signal GND |
| UART0 debug/nạp | RX GPIO3/TX GPIO1 | Board USB bridge; không thay MTF vào cổng này |
| Battery divider đề xuất | GPIO34 ADC1 | Input-only, ratio/hiệu chuẩn đã đo |
| GPS chỉ tài liệu cũ | RX16/TX17/PPS4 | Chưa driver; không dùng navigation thiết kế cơ sở |
| Dự phòng | 18/25 | 25 có thể dùng BMP INT sau triển khai |

Tránh GPIO0/2/5/12/15 cho chức năng mới khi có lựa chọn vì strapping boot; GPIO6–11 thường dùng flash; GPIO34–39 input-only, không xuất PWM. Datasheet [Espressif ESP32](https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf) mô tả chip classic; header board clone có thể khác bố trí. Đọc silk số GPIO, không gọi “chân thứ 26” của header.

**Thực hành 5.3 — nối và kiểm từng bus.** Đầu vào: G0 pass, source/hồ sơ cấu hình chân, DMM, logger; cánh tháo, đầu ra motor bị vô hiệu hóa.

1. Nối MPU trên 32/33 cùng rail/GND đúng module; scan riêng và strict ID/đọc lại cấu hình trước thêm phần khác.
2. Nối BMP trên 21/22; kiểm chipID/address/straps. Thêm OLED, kiểm pull-up/address và không bus errors khi cập nhật.
3. Nối MTF TX→19 và GND/VCC đúng variant. Nếu cần RX configuration, nối RX←23; xác minh connector thật, không lấy màu dây làm pinout.
4. Kiểm parser có khung tin/checksum/type/length/trạng thái/seq/dấu thời gian; ghi bad/dropped/tồn đọng counters, không chỉ in một số distance.
5. Đo mẫu cadence/age và rail khi Wi-Fi đang hoạt động; ghi toolchain/cấu hình IDs.

Mong đợi: đúng ID, không address collision, MTF nhận khung tin mới theo cadence; đọc tốt một lần chưa là pass timing. Fail nếu TX nối TX, I2C pull-up lên 5 V hoặc chỉ tăng bộ đệm khi age đang xấu. Dừng nguồn khi lỗi voltage; nếu lỗi data, giữ motor vô hiệu và sửa bus/parser/dấu thời gian trước chế độ tự động.

## 5.4. Hướng lắp cơ khí, motor và cánh

Dùng Hình 2.2/Hình 4.3 để đánh dấu mũi, x/y/z, M1–M4 và CG. MTF optical beam xuống sàn, đo các lever arms bằng mét. IMU mounting và R_BS phải hợp nhau; không quay board mà quên cập nhật hiệu chuẩn. Điểm chuẩn đáy được đánh dấu dưới tâm khung và `h_bottom_ground` được đo khi chân đáp chạm sàn. BMP không bị bịt kín áp, không nằm sát nguồn nhiệt/luồng prop nếu có thể tránh.

Bốn cánh chỉ gắn sau kiểm đầu ra/quay/dừng và khi bước thử thật cần lực. Cánh CW/CCW có mặt trên/mặt dưới và profile để tạo lực; đọc hãng và lắp theo đúng motor quay. Trước khi gắn cánh ngắt pin/USB phù hợp, chờ rotor spin-down thật. “PWM_at_stop” chỉ chứng minh đầu ra đã về xung dừng, không chứng minh rotor dừng nếu không có phép đo tốc độ rotor (RPM).

**Thực hành 5.4 — G2 từng đầu ra không cánh.** Đầu vào: firmware diagnostic mới chọn rõ từng đầu ra, tự hết hạn lệnh và có đường dừng, G0/G1 pass, scope/logic analyzer, nhãn motor, đầu ngắt. Không dùng `main/cali/cali.ino` như utility chỉ hiệu chuẩn: source đó tự sweep 1000→1400→1000 lặp sau calib.

1. Tháo cả bốn cánh và kiểm shaft không vướng; cố định airframe.
2. Đo boot/disarmed: cả bốn đầu ra ở pulse_stop đã xác nhận cho ESC, không auto-arm khi IMU đứng yên.
3. Chọn riêng GPIO26, phát lệnh nhỏ có thời hạn; motor vật lý M1 trước trái phải là motor duy nhất quay. Dừng rồi làm tương tự 13→M2,14→M3,27→M4.
4. Quan sát quay nhìn từ trên: M1/M3 CW, M2/M4 CCW. Nếu sai, sửa wiring/ESC configuration theo đúng manual khi đã ngắt nguồn; không sửa dấu gyro.
5. Đo period/pulse: đề xuất giữ 200 Hz nếu ESC thật nhận được; period phải gần 5 ms, xung theo command. Xác nhận resolution/code API thật bằng phép đo.
6. Đo dừng/minrun/no-load behavior; không suy lực đẩy dưới cánh từ dòng không tải.
7. Thử KILL/timeout/mất link/reset theo diagnostic và kế hoạch fault không cánh. KILL hợp lệ phải latch và bypass giới hạn tốc độ đổi thường; heartbeat không tự xóa latch.
8. Ghi PWM_at_stop cả bốn; chờ dừng cơ học trước chạm; kiểm reset/brownout không tự spool.

Mong đợi: một GPIO đúng một vị trí, quay đúng, xung/rate/dừng đúng, đầu ra không tự tăng. Fail nếu số `esc1` trong sketch cali được coi là M1 flight: cali có thứ tự tên khác. Dừng ngay bằng đầu ngắt khi motor sai/không dừng hoặc giá thử lỏng; chưa gắn cánh khi bất kỳ mục nào fail.

Để đọc xung duty, công thức lớp xuất phần cứng là `duty=round(pulse_us*2^bits*freq/1e6)`, chặn giới hạn tới `2^bits−1`. **Ví dụ minh họa:** 1500 µs, 16 bit, 200 Hz cho duty gần 19661. Resolution lý tưởng không bảo đảm xung thực đúng: cần scope. Controller 250 Hz và PWM 200 Hz là hai lịch khác nhau, đầu ra có thể chờ một period PWM; không gọi chúng cùng “250 Hz motor”.

## 5.5. Rà bộ lắp trước bước kế tiếp

Ghi kết quả vào phiếu ở chương 12: G0 nguồn, G1 build/boot, G2 từng motor/dừng. G3 IMU, G4 height và G5 flow được làm ở chương 7–8; G6 phát lại chế độ/AW phải qua trước thử có lực. Nhãn “PASS” phải đi kèm phép đo và cấu hình của bộ lắp.

**Thực hành 5.5 — rà dây và điều kiện chặn.** Đầu vào: ảnh hai mặt airframe, BOM/bảng chân và kết quả G0–G2; chưa gắn cánh.

1. Kiểm continuity hai đầu từng signal trong bảng 5.3; so ảnh với đúng số GPIO.
2. Kiểm dây/connector chắc, rõ cực tính và không chạm vùng cánh; so nhãn motor/trục với cấu hình.
3. Ghi phép đo chưa đạt và lý do PREARM phải từ chối tương ứng: nguồn/ID/quay/hiệu chuẩn/timing.
4. Chọn bài tiếp theo đủ điều kiện theo chương 12; chỉ gắn cánh khi bài cần lực và đã kiểm dừng.

Đạt khi ảnh dây, cấu hình và phép đo khớp nhau. Sai nếu mục chưa xác minh chỉ là ghi chú mà firmware vẫn ARM. Dừng tiến lên thử có lực khi còn lỗi nguồn, dấu, đầu ra hoặc đường dừng.

## 5.6. Tự kiểm tra và đáp án

1. Vì sao signal GND ESC cần nối logic GND nhưng không kéo dòng motor qua sensor GND? **Đáp án:** signal cần cùng voltage reference; dòng motor lớn gây voltage drop/nhiễu/nhiệt trên dây mảnh. Hồi dòng lực phải có đường riêng phù hợp.
2. MTF TX nối chân nào? **Đáp án:** GPIO19 RX1; MTF RX từ GPIO23 TX1 khi cần, đúng mức logic và cable pinout.
3. GPIO34 có thể PWM không? **Đáp án:** không, input-only; dùng ADC1 giám sát pin là đề xuất.
4. Cánh có thể gắn trước test quay vì “chỉ chạy thấp” không? **Đáp án:** test không cần lực thì tháo cánh; test GPIO/quay/dừng phải hoàn tất trước.
5. Thư viện compile pass có chứng minh xung ESC đúng không? **Đáp án:** không; board/API/lớp xuất phần cứng/timing và xung thật cần đo.
6. TOUCHDOWN hoặc chữ TRIPPED có chứng minh rotor dừng? **Đáp án:** không. Log cuối dừng/PWM xác nhận lệnh điện, còn spin-down cần quan sát hoặc phép đo tốc độ rotor (RPM).
7. Hình nguồn mới chốt pin 3S không? **Đáp án:** không; cell/chemistry/Vfull phải nhận dạng. Regulator/ESC/divider/threshold được chọn từ thông số thật.

Chứng cứ pin/net và các giới hạn schematic gốc nằm trong [AUDIT_HARDWARE.md](../working/AUDIT_HARDWARE.md) §3. Contract nguồn/motor/battery của sách theo [DESIGN.md](../DESIGN.md) §2, §7, §10. Chương 6 chuyển bộ lắp đã được ghi nhận thành một firmware có toolchain và module contracts kiểm được.
