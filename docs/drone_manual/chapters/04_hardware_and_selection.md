# Chương 4. Hiểu và chọn phần cứng thật

Phần cứng của drone là một chuỗi: pin cấp năng lượng, ESC biến lệnh thành điện cho motor, cánh biến chuyển động quay thành lực, khung truyền lực tới tải và cảm biến giúp phần mềm biết kết quả. Một linh kiện không phù hợp trong chuỗi này có thể làm phần mềm không đủ quyền điều khiển. Trước khi thay linh kiện, cần biết lỗi nằm ở nguồn, cơ khí, phép đo hay khả năng lực thật.

Repo có ảnh module và driver nhưng chưa có bộ thông số motor/cánh/pin/khối lượng/lực đẩy đầy đủ. Bảng dưới phân biệt chứng cứ repo với điều cần kiểm trên vật thật.

## 4.1. Bản đồ linh kiện hiện có và vai trò

| Thành phần | Vai trò | Bằng chứng repo | Kiểm trên vật thật |
|---|---|---|---|
| ESP32 classic DevKit | Firmware/PWM/ESP-NOW | GPIO/LEDC cho classic | phiên bản board, VIN/USB/nguồn/timing |
| MPU/GY-521 | Accel/gyro cho tư thế/rate | Driver MPU, part GY521 | chip ID, trục, rail, rung |
| MTF family | Range xuống sàn/flow | Micolink, ảnh MTF-01 V1.1 | variant/firmware, lens/trục, bù quay |
| BMP3xx | Áp suất, monitor/fallback | BMP3XX, ảnh BMP390 | ID/breakout/rail, nhịp mẫu/trễ |
| OLED SSD1306 | Hiển thị khi disarmed | AUX I2C 0x3C | rail/pull-up |
| ESC×4 | Xung→điện motor | Source PWM/GPIO | model/rating, 200 Hz/3V3, stop/minrun |
| Motor/cánh/khung | Lực/moment | Bốn output | KV/cánh/arm/mass/CG/thrust/current |
| Pin/bảng phân phối nguồn (PDB)/bộ ổn áp | Nguồn lực/logic | Artifact nguồn thiếu | loại pin/cell/rating, rail/ripple/backfeed |
| Sender ESP-NOW | Lệnh/heartbeat | Source sender | link/latency/đường stop của binary mới |

GPS có trong tài liệu/sơ đồ cũ nhưng main/hold không có driver dùng nó để ước lượng. Không tính GPS vào nguồn navigation thiết kế cơ sở trong nhà. Giám sát pin hiện chưa có driver; thiết kế đề xuất divider trên ADC1 GPIO34 hoặc monitor phù hợp. Absolute pose anchor cũng là phần bổ sung có điều kiện, chưa có connector/model thật.

## 4.2. MCU, logic và các giao tiếp

ESP32 classic có nhiều GPIO và hai bộ điều khiển bus I2C. Thiết kế giữ MPU trên SDA32/SCL33 để công việc BMP/OLED ở AUX21/22 không cùng owner với IMU. MTF dùng UART1 RX19/TX23; UART0 dành nạp/debug. Không áp bảng này cho ESP32-C3/S3: tên chung “ESP32” không bảo đảm cùng số chân hoặc lớp phần cứng LEDC.

I2C là bus hai dây dùng địa chỉ thiết bị, với SDA/SCL cần pull-up phù hợp. UART là đường TX/RX điểm-điểm, cần đấu chéo TX sensor→RX MCU và chung GND. PWM ESC là xung có độ rộng được đo, không là UART. Cả ba đều có mức logic riêng; ESP GPIO dùng logic 3V3 và không chịu 5V trực tiếp. Điện áp VIN của board clone phải theo schematic/model board, không suy từ datasheet chip ESP32. Các chân flash/strapping/chỉ nhập được ghi ở chương 5.

Pull-up I2C song song trên nhiều breakout làm điện trở tương đương giảm. Với hai pull-up bằng nhau R, `R_eq=R/2`; quá mạnh tăng dòng kéo thấp, quá yếu với điện dung dây lớn làm cạnh lên chậm. **Ví dụ minh họa:** hai module có 4,7 kΩ song song thành 2,35 kΩ; ở 3,3 V, dòng kéo thấp lý tưởng khoảng 1,40 mA. Đây chỉ là phép tính điện trở; chọn pull-up phải kiểm khả năng sink, rise-time và điện dung của bus thật, không mặc định gắn thêm 4,7 kΩ.

**Thực hành 4.1 — nhận dạng board và bus.** Đầu vào: module thật, nhãn/schematic đúng phiên bản, camera và đồng hồ vạn năng số (DMM); nguồn ngắt khi kiểm dây.

1. Ghi model/revision, VIN/3V3/GND và số GPIO theo chữ trên board.
2. Kiểm rail, pull-up, straps địa chỉ và đường USB nguồn; đánh dấu mọi điều chưa rõ.
3. Sau kiểm nguồn §5.2, đọc chip ID/đọc lại cấu hình; scan địa chỉ chỉ xác nhận thiết bị trả lời, chưa nhận dạng chip.

Đạt khi có board/chip/rail cụ thể để cấu hình. Sai nếu 0x68 bị coi đủ chứng minh MPU6050 hoặc VIN suy từ điện áp logic. Dừng cấp nguồn khi rail chưa rõ, quá dòng/nóng; tiếp tục nhận dạng và đo cơ khí.

## 4.3. Hai ảnh repo giúp nhận dạng, không đủ làm BOM chắc chắn

![Ảnh BMP từ repo với nhãn nhận dạng](../figures/04_bmp_identification.svg)

*Hình 4.1. Ảnh gốc `main/BMP388.png` có silkscreen BMP390. Phần ghi chú mới nhắc cách phân biệt chip; các dây màu/đánh số đã có trong ảnh gốc không chứng minh pinout cable thật. Đây là ảnh module tham khảo trong repo, không ảnh module trên airframe đã đo.*

BMP388 có chip ID 0x50, BMP390 có 0x60; BMP3XX hỗ trợ nhiều model nên gọi chung trước khi nhận dạng. Sensor đo áp suất; nhiệt/luồng khí/reference làm số đổi. Tên API altitude chưa tạo mốc đáy chính xác.

[BMP388](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf) có VDD 1,65–3,6 V, VDDIO 1,2–3,6 V. [BMP390](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf) có chip ID khác. Đây là giới hạn chip; VIN/regulator/bộ chuyển mức logic phải theo breakout thật, chưa mặc định cấp 5 V.

![Ảnh MTF từ repo với nhãn nhận dạng](../figures/04_mtf_identification.svg)

*Hình 4.2. Ảnh gốc `main/MTF01.png` có nhãn MTF-01 V1.1 và ví dụ TX/RX đấu chéo. Ảnh không chứng minh biến thể P hoặc firmware đang lắp. Người học cần đọc nhãn connector theo cảm biến, không theo tên chân host.*

[MicoAir MTF-01](https://micoair.com/optical_range_sensor_mtf-01/) nêu nguồn 5 V, UART 3,3 V LVTTL/115200 với điều kiện height/ánh sáng riêng. [MTF-01P](https://micoair.com/optical_range_sensor_mtf-01p/) có thông số khác, chưa lấy accuracy của P áp cho ảnh 01. Flow nhìn vân sàn, dễ xấu trên sàn bóng/trơn hoặc có vật di động; range có chất lượng riêng. Protocol đã đọc chưa bảo đảm bù quay nội bộ: kiểm quay tại chỗ trước LOCAL_HOLD.

Cấu hình MPU cũ nhắm ±4 g/±500 deg/s nhưng whitelist ID rộng. [TDK MPU6000/6050](https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6000-datasheet1.pdf) mô tả chip 6050, chưa bảo đảm register chip khác hay VIN mọi GY521. Giữ IMU khi strict ID, calibration, timing và rung đạt; trước hết sửa trục thay vì mặc định thay sensor.

**Thực hành 4.2 — đối chiếu ảnh với vật thật.** Đầu vào: hai ảnh trên, module/diagnostic sau mốc kiểm tra nguồn; không cánh.

1. Ghi nhãn repo và nhãn vật thật thành hai cột; đọc ID BMP/IMU, model/firmware MTF.
2. Lưu rail/pinout/dải đo đọc lại từ register và library version; hiệu chuẩn được làm ở chương 7.
3. Giữ cờ bù quay chưa xác minh cho tới Thực hành 7.3; chưa cho LOCAL_HOLD.

Đạt khi tên cấu hình có bằng chứng vật thật. Sai nếu gọi MTF-01P chỉ vì tên biến code. Dừng nối module chưa rõ điện áp/pinout; không bỏ qua điều kiện bù quay.

## 4.4. Motor, ESC và cánh phải được chọn như một bộ

Motor KV là rpm/V không tải, chưa cho lực nâng. Chọn **motor–cánh–ESC–pin như một bộ**: đúng điện áp pin đầy, diameter/pitch/quay, dòng và nhiệt dưới tải, signal/rate của ESC. Pin phải cấp đủ dòng mà không sụt áp ngoài giới hạn.

Gần tĩnh với đúng cánh/không khí: `F≈k_T*omega²`, `Q≈k_Q*omega²`. F [N], Q [N·m], omega [rad/s]; hệ số phụ thuộc điều kiện, chưa biết cho motor trong repo. Quan hệ giải thích lực đẩy không tuyến tính PWM; cần bảng hãng đúng bộ hoặc phép đo.

**Ví dụ dự trữ lực:** khối lượng 0,60 kg cần 5,886 N; bốn motor đo tổng tối đa 10 N có tỉ số lực đẩy/trọng lượng≈1,70. Nhưng nếu CG lệch làm một motor gần max ở hover, khả năng sửa góc vẫn thiếu. Xem từng motor, dòng, điện áp và nhiệt.

Đo trên giá đo lực đẩy có bảo vệ và dừng, không giữ khung bằng tay: `F(pulse,V)`, dòng/nhiệt, xung chạy tối thiểu. Quanh hover dùng `c_hover(V)` và slope `k_c=m/(dT_total/dc)` [µs/(m/s²)]; cách fit ở chương 10. Không lấy “1495” trong source làm hiệu chuẩn.

**Thực hành 4.3 — chọn/kiểm bộ lực đẩy.** Đầu vào: nhãn ESC/motor/prop/pin, manual hãng, mass đo, bảng lực đẩy/dòng điện đúng điều kiện; nếu tự đo cần giá đo lực đẩy bảo vệ đã thiết kế và đầu ngắt.

1. Ghi model/revision/rating của cả bốn ESC và motor; so xem có đồng nhất không.
2. Ghi diameter/pitch/quay của mỗi cánh và cell/điện áp pin đầy; đối chiếu compatibility trước chạy.
3. Tính trọng lực `m*g`, lực hover mỗi motor nếu gần cân, dòng/tổng lực đẩy dự kiến từ bảng có nguồn.
4. Kiểm xung frequency 200 Hz và logic 3V3 được ESC cho phép. Thử không cánh bằng scope/diagnostic chỉ xác minh xung, dừng và phản ứng tại bench; chưa chứng minh tương thích 200 Hz dưới tải. Nếu chưa đủ bằng chứng ESC, chưa dùng 200 Hz khi bay: chọn rate hãng xác nhận, cập nhật lớp xuất phần cứng/hồ sơ cấu hình/timing rồi đo lại trước các mốc kiểm tra có lực.
5. Chỉ sau test không cánh/dừng, đo stand hoặc dùng bảng đúng bộ để đánh giá dòng điện/nhiệt/dự trữ; ghi uncertainty và pin voltage.

Mong đợi: selection dựa bộ motor–prop–ESC–pin cụ thể. Fail nếu rating “20A” chỉ lấy từ part Fritzing, hoặc một phép thử 50 Hz được coi chứng minh 200 Hz. Dừng ngay khi nguồn sag/nóng, rung mạnh, giá thử lỏng hoặc signal/dừng không đúng; quay lại cơ khí/power/đầu ra trước tuning.

## 4.5. Nguồn là một hệ thống cần đo dưới tải

Đường lực pin/PDB/ESC hồi dòng về pin; đường logic qua regulator/board/sensor. Chung GND cho reference tín hiệu, nhưng dòng motor không đi qua dây sensor mảnh. Sụt áp `V_drop=I*R` [V], nhiệt `P_loss=I²*R` [W].

**Case sửa connector — số minh họa:** cùng dòng 20 A, đo sụt áp qua đoạn connector/dây trước sửa 0,40 V, sau sửa 0,10 V. Điện trở tương đương giảm 20→5 mΩ; nhiệt mất tại đoạn ấy giảm 8→2 W. Giữ PID để so nguyên nhân nguồn. 20 A là số học, **chưa phải mức tải thử**; chọn dòng trong rating đã xác minh của pin/nguồn, dây, connector và tải thử. 2 W vẫn cần kiểm nhiệt ở điều kiện lắp.

**Thực hành 4.4 — đo trước/sau một sửa chữa.** Đầu vào: tải/fixture có định mức và bảo vệ, DMM đo điện áp, cảm biến dòng hoặc kìm dòng phù hợp, đầu ngắt; không cần cánh.

1. Ngắt nguồn, kiểm cực tính và tiếp xúc. Chọn tải đã xác minh; cố định probe để không chập khi cấp điện. Không nối DMM generic vào dòng 20 A.
2. Đo dòng và sụt áp hai đầu đoạn nghi ngờ dưới tải; ghi rail tại MCU, nhiệt và reset/stop cùng điều kiện.
3. Ngắt nguồn/chờ nguội; sửa đúng connector, mối nối hoặc đoạn dây theo định mức. Không đổi PID/filter cùng lúc.
4. Lặp đúng tải và thời gian; tính R=V_drop/I, P_loss=I*V_drop. Kiểm rail/thermal và boot/KILL/stop lại trước bước lực.

Đạt khi sụt áp/nhiệt giảm và rail/stop đạt budget. Sai nếu dòng trước/sau khác mà so V_drop trực tiếp, hoặc chỉ thấy không tải tốt. Dừng nguồn khi nhiệt, sụt áp, dòng vượt giới hạn hoặc tiếp xúc/probe không chắc; sửa đường lực trước tuning.

Chọn regulator theo Vbat min/max, dòng từng rail, khởi động/bước tải, nhiệt/ripple. Budget học 0,30+0,12+0,03=0,45 A chưa tự bảo đảm module ghi 0,5 A đủ. Đo ở điều kiện lắp thật.

Sơ đồ nguồn mới ở §5.2 thay artifact Fritzing chưa hoàn chỉnh. Kiểm VIN/pull-up/USB-backfeed theo schematic đúng board; không song song đầu ra +5V của các nguồn cấp điện tử (BEC) khi hãng không cho phép, không cấp VBAT vào rail 3V3.

**Thực hành 4.5 — ngân sách và load-step.** Đầu vào: nhãn pin/regulator, DMM, nguồn giới hạn dòng phù hợp, tải thử, scope nếu có; cánh tháo và không cần motor để đo rail logic.

1. Lập bảng điện áp/dòng định mức cho từng load trên đúng rail, ghi startup/peak nếu có.
2. Đo regulator không tải trước, kiểm polarity và voltage; sau đó tăng tải logic từng bước.
3. Ghi rail min/max và nhiệt sau thời gian ổn định, kiểm khi Wi-Fi/OLED hoạt động.
4. Dùng scope đo ripple/short transient tại đầu cấp MCU/IMU; DMM có thể bỏ lỡ sụt áp gây MCU reset.
5. Kiểm USB/source external theo schematic và phép đo phù hợp trước nối đồng thời. Ghi kết luận backfeed, không thử chập hai nguồn để xem.

Mong đợi: rail nằm trong giới hạn đúng module ở steady lẫn transient, không reset/nóng vượt rating. Fail nếu chỉ có một số 5,00 V không tải. Dừng nguồn khi polarity sai, rail vượt rating hoặc nhiệt/ripple không chấp nhận; không chữa bằng tăng PID/bộ lọc.

## 4.6. Lắp cơ khí để phép đo có ý nghĩa

IMU gần CG, mount chắc, giảm rung có kiểm; foam quá mềm có thể làm sensor lắc/trễ. MTF nhìn xuống không bị dây/chân đáp che, đo lever arm. BMP tránh nhiệt/luồng cánh, che nhưng vẫn thoáng áp; bịt kín tạo động học áp suất riêng.

![Bố trí linh kiện minh họa](../figures/04_layout.svg)

*Hình 4.3. Layout minh họa theo v1.0, không phải ảnh lắp thật và không theo tỉ lệ. Học cách đặt pin để cân CG, IMU gần CG, MTF dưới khung nhìn sàn và tách đường lực khỏi tín hiệu. Vị trí cuối phải đo lever arm, nguồn và rung trên airframe thật.*

Rung cơ khí làm sensor chuyển động thật; nhiễu điện làm rail/bus xấu; lấy mẫu thiếu chuyển động nhanh tạo tín hiệu giả chậm (alias). Xem thô/chạm giới hạn/timing trước lọc: code không sửa motor lỏng, cánh mất cân hoặc đường GND sai.

**Ví dụ lever arm:** rate 2 rad/s, offset ngang 0,05 m tạo vận tốc quay tới 0,10 m/s theo `omega×r`. Sensor gần tâm chỉ giảm sai số, không thay bù hình học/quay. Không tự đặt `K_rot=0` vì mount gần CG.

**Thực hành 4.6 — kiểm layout và nhiễu.** Đầu vào: khung không cánh, marker, ảnh bố trí, thước, logger thô; motor chỉ được quay sau G2/dừng, có đầu ngắt.

1. Cố định dây/cảm biến, ghi mounting axes và các lever arms theo FLU.
2. So field MTF xuống sàn tại height/góc trong miền hoạt động; không có leg/dây đi vào vùng nhìn.
3. Ghi thô IMU/range/pressure khi logic hoạt động nhưng motor dừng.
4. Sau test đầu ra không cánh, tăng motor từng mức nhỏ có thời hạn, so raw noise/clip, lỗi bus và rail với bản ghi nền khi motor dừng.
5. Nếu nhiễu tăng, phân biệt cơ khí và nguồn bằng thay một yếu tố mỗi lần, ghi log/cấu hình/run ID; không đồng thời thay mount, bộ lọc và hệ số.

Mong đợi: biết nguồn nhiễu có tương quan với motor/load nào; dữ liệu không chạm giới hạn, không lỗi bus/MCU reset. Fail nếu chỉ xem filtered angle mượt còn thô saturate. Dừng motor/nguồn ngay khi giá thử lỏng, nóng, mất dừng hoặc errors tăng; chưa có lực cánh trong bài này.

## 4.7. Tự kiểm tra và đáp án

1. File `BMP388.png` có chứng minh chip BMP388? **Đáp án:** không; ảnh thấy BMP390, vật thật cần chipID/model.
2. KV có đủ để chọn motor/cánh? **Đáp án:** không; cần bộ prop/voltage/lực đẩy/dòng điện/nhiệt và mass/dự trữ.
3. ESP32 VIN có thể nối 5V chỉ vì MCU logic 3V3? **Đáp án:** phải theo board schematic/regulator thật. Logic voltage và board supply là hai thông số khác nhau.
4. Rail tốt trên DMM nhưng MCU reset khi Wi-Fi/motor bật: kiểm gì? **Đáp án:** load step/ripple/đường hồi GND/connector/backfeed và voltage tại MCU; DMM có thể bỏ lỡ transient.
5. Flow quay tại chỗ chưa kiểm có được dùng LOCAL_HOLD? **Đáp án:** không, cờ chưa xác minh bù quay phải chặn giữ ngang tự động.
6. Sensor gần CG có hết lever arm error không? **Đáp án:** giảm nhưng không bằng 0 nếu offset còn; đo offset và bù theo model.

Các nhận dạng/điện áp/giới hạn chứng cứ được tổng hợp trong [AUDIT_HARDWARE.md](../working/AUDIT_HARDWARE.md) §3–9 và [DESIGN.md](../DESIGN.md) §2. Các link hãng trong chương phục vụ đối chiếu chip/variant; thông số board, ESC và pin thật còn phải hoàn tất trước lắp và cấp điện.
