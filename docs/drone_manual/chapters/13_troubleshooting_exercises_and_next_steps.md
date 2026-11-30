# Chương 13. Tra lỗi từ dữ liệu và tự học tiếp

Tra lỗi bằng cách tìm tầng sai có thể giải thích sai lệch. Chuỗi cần đối chiếu là dữ liệu thô → dữ liệu đã hiệu chuẩn → trạng thái ước lượng → lệnh yêu cầu → lệnh cuối → chuyển động đo độc lập. Nếu trạng thái đã sai, đổi PID ở phía sau khó sửa đúng nguyên nhân. Chương này là bảng khoanh vùng; trình tự thử và phiếu ghi kết quả dùng chung ở [chương 12](12_build_tuning_logging_and_acceptance.md).

## 13.1. Chọn phép thử có thể bác bỏ giả thuyết

Ghi một câu cụ thể: **đại lượng nào sai bao nhiêu, so với tham chiếu nào, tại thời điểm nào?** Đính kèm build/cấu hình/hiệu chuẩn ID; kiểm mẫu mới, tuổi mẫu và khoảng mất bản ghi trước khi so hai lượt.

Ví dụ: `h_est=h_sp=0,90 m` nhưng thước/camera đo 0,82 m. Sai số nội bộ bằng 0 nên tăng P height không tạo thêm lệnh. Kiểm mốc đáy, hình học, hệ số tỷ lệ và tham chiếu. Nếu cả estimate lẫn camera đều 0,82 m, `az_request>0` nhưng `c_eff` bị giảm, kiểm bộ phân bổ và lực dự trữ.

**Thực hành 13.1 — khoanh vùng một lỗi.** Đầu vào: một log có cấu hình/tham chiếu, hoặc ví dụ trên; làm trên giấy/phát lại khi đã đủ.

1. Viết sai lệch có đơn vị, điểm chuẩn và thời gian.
2. So lần lượt tham chiếu, lệnh cuối, yêu cầu, trạng thái, dữ liệu thô; đánh dấu tầng sai có thể giải thích sai lệch.
3. Nêu hai nguyên nhân tại tầng đó và một phép thử phân biệt; ghi kết quả dự kiến trước thử.
4. Chỉ đổi một yếu tố, lưu kết quả và chọn mốc kiểm tra cần làm lại theo chương 12.

Đạt khi giả thuyết có thể bị dữ liệu bác bỏ. Không đạt nếu chỉ có câu “P yếu” mà thiếu lệnh yêu cầu/lệnh cuối hoặc “sensor nhiễu” từ đường đã lọc. Dừng thử có lực khi chưa rõ nguồn, dấu, đầu ra hoặc đường dừng; tiếp tục đọc mã/phát lại để giải quyết.

## 13.2. Bảng triệu chứng → phép phân biệt → nơi sửa

Tên module theo bảng 6.2. Tìm lỗi trước khi thay thông số; các nguyên nhân trong bảng là khả dĩ, cần phép thử để xác nhận.

| Triệu chứng và dữ liệu cần xem | Phép phân biệt | Module/cấu hình cần sửa; đọc tiếp |
|---|---|---|
| Abort trên sàn/FLOW_LOST: status/age/quality, data_ok/eligible, WHY | Flow khỏe, spool >2 s: loss timer vẫn 0 dù XY bị chặn | `modes/safety` tách health/eligibility; nếu raw xấu thì `mtf_driver`/gates. §9.5 |
| Bật hold làm x/y tự về 0: origin/setpoint events | Dịch fixture rồi bật hold; origin ARM/p phải liên tục | `navigation` và thao tác vào mode; bỏ reset first-lock/liftoff. §8.4 |
| Sửa ngang sai hướng: v_B/v_W, q/yaw, góc accepted | Tịnh tiến hai trục, yaw +90°; từng GPIO không cánh | S_flow/R_BS/ARM transform hoặc motor map, tùy tầng sai. §2.3, §5.4, §7.2 / Thực hành 7.3 |
| Quay tại chỗ làm p chạy: raw flow, rates/history, lever arm | Quay quanh optical origin rồi CG; đúng điểm cố định | `calibration/navigation`: K_rot, time map, r_sensor_B; kiểm bù hai lần. Thực hành 7.3, §8.3 |
| Height nội bộ đúng, thật sai: range, góc/beam/offsets | Thước nhiều height/góc: lỗi hằng gợi offset, lỗi theo height gợi scale | Geometry/calibration và reference: r_sensor/r_bottom/beam/range scale. §2.5, chương 10 |
| Height dao động: raw/estimate/reference time, vz, PI, final/residual | Replay cùng raw với bandwidth khác; bước nhỏ đủ khả năng chấp hành | Observer/time nếu lag; velocity gains nếu estimate đúng; allocator/thrust nếu residual lớn. Chương 10 |
| Lệnh tăng nhưng không leo: c_eff/bốn lệnh cuối, Vbat/dòng điện/góc nghiêng | So yêu cầu với lệnh cuối; giảm yêu cầu; đối chiếu lực đo trên giá | `allocator/AW` nếu lệnh bị giảm; nguồn/CG/bộ lực nếu lệnh cuối đúng mà thiếu lực. §9.4, chương 10 |
| D bật thì motor rung: raw gyro/dt/Dterm, final/residual | Giữ P/filter, giảm D một lượt; so noise nền/ringing sau bước | Cơ khí/driver/filter/dt trước, Kd sau; residual≈0 chưa hết noise. §9.2.1 |
| Drift chậm, error nội bộ nhỏ: reference−estimate/yaw/bounds | Đứng yên, tịnh tiến dài hai tốc độ, quay/gap riêng | Bias/S_flow/common gyro/time; giới hạn duration local hoặc anchor. Chương 11 |
| Sensor giật/timeout: raw/status/checksum/seq, bus/queue/rail | Tách raw outlier khỏi transport error, tăng tải logic trên bàn | Mount/gates nếu optical outlier; parser/time nếu khung tin lỗi; bus/nguồn nếu MCU reset. §6.3–6.4, chương 7 |
| MCU reset khi tăng motor: rail/ripple/reset reason | Scope/bước tải; nguồn logic riêng theo sơ đồ đã kiểm | Nguồn/GND/connector/regulator, chưa chỉnh PID. §4.5, §5.2 |
| Touchdown tăng một motor: latch và final từng motor | Replay attitude demand lớn sau latch | `modes/output`: bỏ PID/boost/mixer, từng motor chỉ giảm. §9.5 |
| KILL chậm/không stop: callback/latch/rate tick/PWM | Queue thường đầy; scope callback hợp lệ→stop | `command_link` nếu validation/link; slot/safety/backend nếu local delay. §9.6 |

Sau sửa, chạy lại phép thử phát hiện lỗi và mốc kiểm tra bị ảnh hưởng. Ví dụ đổi mounting không chỉ sửa một dấu: phải kiểm lại axes, hiệu chuẩn, lever arm và flow quay. Thử không cánh khi không cần lực; lỗi dừng/nguồn/dấu chưa qua thì chưa tiến lên thử bay.

## 13.3. Ba cặp dễ nhầm khi đọc log

| Cần phân biệt | Dấu hiệu và ví dụ số minh họa | Quyết định |
|---|---|---|
| **Bão hòa / windup / thiếu lực** | Bão hòa: yêu cầu bị giới hạn. Windup: I giữ demand không thực hiện được và phục hồi xấu. Thiếu lực: lực thật không đủ dù lệnh cuối đúng. `c_req=1470`, `c_eff=1452 µs` cho phần dư −18 µs; chưa chứng minh windup | Xem I, error, residual từ đầu ra cuối đúng đơn vị/dt (§9.4). Nếu AW tháo đúng mà lực cực đại đã đo vẫn thiếu, sửa nguồn/bộ lực/CG |
| **Lag / độ lệch / hệ số tỷ lệ** | Độ lệch thời gian L gây `|e_time|≈|v|*|L|`: 0,20 m/s ×50 ms =0,01 m. Bias 0,005 m/s ×20 s =0,10 m. Scale +5% làm 1 m thành 1,05 m | Đồng bộ trước đo độ trễ; đứng yên tìm độ lệch; nhiều quãng đường/height tìm hệ số tỷ lệ. Cách sửa có ví dụ ở chương 10–11 |
| **Mất cảm biến / chưa đủ điều kiện / mất log** | Flow khỏe trên sàn: timer loss=0, XY chưa đủ điều kiện. Range mẫu 70 ms tuổi vẫn cũ dù bản chụp trạng thái mới. CSV mất 140 ms chưa chứng minh MCU dừng 140 ms | So sensor seq/age với logger drops/deadline counters. Sửa đúng sức khỏe dữ liệu, scheduling hoặc ngân sách byte (§6.6); không gộp một bool |

I rate mới là đóng góp lệnh [µs]; bộ tích lũy rate cũ là `∫error dt` [deg], sau nhân Ki mới ra [µs]. I velocity là [m/s²]. Phản hồi AW phải cùng tầng và đơn vị, gồm trim/feedforward đúng cách; không trừ xung với gia tốc.

![Windup và phục hồi](../figures/13_windup.svg)

*Hình 13.1. Minh họa bằng tín hiệu nhân tạo: yêu cầu còn lớn sau đổi mục tiêu nếu I đã tích quá mức. Đọc cùng sai số, I, residual cuối và chế độ để phân biệt windup với giới hạn chủ ý khi dừng.*

Không dịch estimate tùy ý để giảm RMS rồi coi điều khiển đã phản ứng kịp. Không xóa chuyển động nhỏ bằng vùng chết để “chữa” độ trôi. Dùng log thô và phép thử độc lập để sửa nguyên nhân.

## 13.4. Bài tập tổng hợp có lời giải

1. **Tính đúng mốc.** Drone phẳng, range 1,03 m, optical origin dưới CG 0,03 m, bottom dưới CG 0,12 m. `z_CG` và `h_bottom` bằng bao nhiêu? **Lời giải:** `z_CG` = 1,06 m, `h_bottom` = 0,94 m; `d_sb` = 0,09 m. Không tính trực tiếp mục tiêu hoặc sai số chiều cao từ range.
2. **Kiểm yaw.** Vận tốc body xy là `(0.20, 0)` m/s, yaw +90°. **Lời giải:** vận tốc W là `(0, +0.20)` m/s, sang trái theo hệ trục ARM. Nếu mã cho y âm thì kiểm dấu và hệ trục, không đảo gyro vô cớ.
3. **Kiểm tích phân.** Hai mẫu mới cách nhau 10 ms, vận tốc lần lượt 0,08 và 0,12 m/s. **Lời giải:** vị trí tăng 0,001 m theo hình thang. Bộ điều khiển đọc lại mẫu lưu đệm 5 lần không tạo 5 cập nhật phép đo.
4. **Đánh giá độ trôi.** Ngân sách sai số còn 0,08 m, cận độ lệch vận tốc là 0,004 m/s. **Lời giải:** riêng độ lệch cho phép 20 s; yaw, hệ số tỷ lệ, nhiễu và chuyển động chưa biết còn giảm thời gian này. Không mặc định 30 s nếu ngân sách thật không đủ.
5. **Đơn vị AW.** Gia tốc đứng yêu cầu 0,5 m/s², phản hồi 0,2 m/s², khoảng thời gian 0,02 s, Kaw = 3 1/s. **Lời giải:** tích phân phần dư là −0,006 m/s; đóng góp back-calculation vào I là −0,018 m/s². Chỉ cộng tích phân sai số khi chính sách sức khỏe và khả năng chấp hành cho phép.
6. **Thời gian bản ghi.** Mẫu MTF tại t = 2,000 s, nhận tại 2,006 s, công bố tại 2,035 s, điều khiển tại 2,039 s. **Lời giải:** tuổi mẫu là 39 ms, tuổi công bố là 4 ms. Tính freshness từ 4 ms là sai; vẫn cần kiểm độ trễ nội bộ và bất định đồng hồ.
7. **Đọc bão hòa.** I không đổi, góc yêu cầu đã bị giới hạn, lệnh motor cuối nằm trong dải nhưng tham chiếu cho thấy bám thiếu. **Lời giải:** có thể lệnh tư thế được chấp nhận bị giới hạn, hoặc vòng trong/hệ cơ điện phản ứng trễ; chưa đủ chứng minh I windup. Xem góc thô/được chấp nhận, rate, collective, mô hình và tham chiếu.
8. **Nghiệm thu.** RMS chiều cao 0,04 m tính từ `h_est−h_sp`, camera chưa hiệu chuẩn. **Lời giải:** đây chỉ là chỉ số bám nội bộ, chưa phải độ chính xác độc lập hay kết quả nghiệm thu. Cần chiều cao tham chiếu, thời gian, bất định và báo sai số ước lượng riêng.
9. **Touchdown.** Collective giảm mỗi tick, nhưng M1 tăng do sửa roll. **Lời giải:** vi phạm bất biến không tăng từng motor; phải latch, bỏ đường điều khiển/boost/mixer và ramp từng motor chỉ giảm. Không sửa bằng cách tăng tốc độ hạ.
10. **Anchor.** Pose đã cũ 100 ms, hiệu chỉnh vị trí đúng số nhưng lịch sử trạng thái và q không đổi theo hiệu chỉnh yaw. **Lời giải:** trạng thái, hệ trục và thời gian chưa nhất quán; cần kiểm độ trễ, lịch sử của trạng thái trễ, phát lại và hiệu chỉnh q/R đúng hợp đồng. Một cập nhật pose đơn lẻ chưa đủ để bật ANCHORED trong firmware triển khai thực.

**Thực hành 13.2 — rà trước khi chọn lượt thử tiếp.** Đầu vào: đáp án tự làm, phiếu mốc kiểm tra chưa đạt và một log cần giải thích.

1. Chọn một câu làm sai, đối chiếu nó với module hoặc phép đo thật trong hệ thống.
2. Lập bài thử trên bàn/phát lại nhỏ, có đầu ra mong đợi và điều kiện dừng, dùng đúng đơn vị/hệ trục.
3. Chạy hoặc tính bài, đính kết quả vào phiếu; nếu chưa có phần cứng thì ghi giới hạn và kết luận toán/phát lại riêng.
4. Chọn mốc kiểm tra thấp nhất đủ để giải quyết điều chưa rõ; chỉ tiến khi có bằng chứng đúng, không theo số lần đã thử.

Mong đợi: hiểu từng thiếu sót tác động cụ thể lên cách triển khai. Không đạt nếu chép đáp án nhưng không biết trường dữ liệu hoặc hợp đồng tương ứng. Dừng mọi thử lực liên quan khi chưa rõ mã nguồn, dừng, hệ trục hoặc nguồn điện; hoàn thiện phép đo và review trước.

## 13.5. Tài liệu để học tiếp đúng phần đang xây

Datasheet chip giải thích điện/thanh ghi; manual breakout giải thích VIN/connector; driver giải thích API/timing. Đọc đúng model/phiên bản đã ghi ở chương 4–7. Các nguồn gốc được tập hợp trong [DESIGN §11](../DESIGN.md).

- [MicoAir Micolink](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/): layout/đơn vị; kiểm lại trạng thái/trục với module thật.
- [ArduPilot flow setup](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html), [PX4 optical flow](https://docs.px4.io/main/en/sensor/optical_flow): thử hệ số tỷ lệ/quay/offset; đổi trục đúng FLU của sách.
- [PX4 EKF/vision concepts](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf): pose, độ trễ, hệ trục và chất lượng để học mở rộng anchor; thiết kế cơ sở chưa dùng EKF2.

Đọc thêm [PX4: tuning PID multicopter](https://docs.px4.io/main/en/config_mc/pid_tuning_guide_multicopter) về vòng rate, D và nhiễu/nhiệt motor; [ArduPilot: trình tự tuning](https://ardupilot.org/copter/docs/tuning-process-instructions.html) và [lọc notch IMU](https://ardupilot.org/copter/docs/common-imu-notch-filtering.html) về trade-off nhiễu/độ trễ. Học cơ chế và cách thử, giữ FLU/API của sách; không chép hệ số hoặc miền hoạt động từ các hệ này.

Học tiếp bằng đáp ứng bước/Bode của vòng đã đo, rồi bộ ước lượng trạng thái trễ/anchor nếu yêu cầu cần. Giữ log thô, hiệu chuẩn/hệ trục/thời gian và bất biến dừng khi mở rộng. Kết luận “bay đạt” cần phép đo và phiếu nghiệm thu của đúng bộ lắp.
