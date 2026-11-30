# Chương 12. Hoàn thiện, đọc log và xác nhận thay đổi

Mỗi lượt thử cần một giả thuyết, một nhóm được đổi, dữ liệu để bác giả thuyết và cấu hình để quay lại. Trong cấu hình mẫu, các mục cần đo còn null, cờ xác minh còn false và arm_allowed=false. Firmware mới phải kiểm đủ phần cứng, đơn vị và giới hạn; điền bảng không tự làm cấu hình đủ điều kiện ARM.

Dùng [phiếu đo](../examples/measurement_forms.md) ghi mã phần cứng/bản build/hiệu chuẩn/cấu hình, pin/cánh/khối lượng, sàn/ánh sáng/gió, bậc tự do và tải của giá thử, log/video và cách dừng. Không cần lực thì tháo cánh. LAND dùng khi còn điều khiển được; KILL dừng ngay có thể làm drone rơi. Giá thử/dây giữ thay đổi động học, nên cần xác nhận lại kết quả trong môi trường cuối.

## 12.1. Lộ trình từ bàn tới giữ đủ tư thế/độ cao/vị trí

Bảng dưới dẫn tới bài đầy đủ; không cần làm lại phép đo đã có bằng chứng đúng phiên/phần cứng. Mốc nào chưa đạt thì quay nơi được chỉ ở cột cuối; chưa thử cánh khi nguồn, dấu hoặc đường dừng còn lỗi.

| Mốc | Đầu vào và phép kiểm chính | Đạt khi / chưa đạt thì quay | Bài đầy đủ |
|---|---|---|---|
| G0: cơ khí/nguồn | Nhãn/định mức, khối lượng/CG/vector lệch; thông mạch rồi điện áp/tải/ripple/nhiệt | Đúng phần cứng, không reset/nóng; lỗi→nguồn/cơ khí | [Chương 4–5](05_assembly_wiring_and_bench_checks.md) |
| G1: build/boot | Phiên bản toolchain/mã cấu hình; build board và đo boot/reset không cánh | Dừng trước cảm biến/link, từ chối cấu hình thiếu, không tự ARM; lỗi→lớp xuất/cấu hình | [Chương 6](06_cong_cu_firmware.md) |
| G2: motor/dừng | G0–G1; từng GPIO, hướng quay, chu kỳ/xung, KILL hợp lệ/hàng đợi/link/reset | Đúng motor/đầu ra, đã đo chốt dừng/PWM; lỗi→dây/lớp xuất/link | [Chương 5 và 9](09_dieu_khien_motor_modes.md) |
| G3: IMU | Giá sáu mặt/quay ±trục; độ lệch/phương sai/rates/DRDY và thời gian khi đầy tải | FLU đúng, gyro sửa chung, không chạm giới hạn đo; lỗi→driver/hiệu chuẩn/cách lắp | [Chương 7–8](07_cam_bien.md) |
| G4: cao độ | G3; thước nhiều độ cao/góc, tham chiếu đứng yên/chuyển động, phát lại bộ quan sát | Mốc/tỷ lệ/thời gian/trễ đúng; lỗi→hình học/đồng hồ/bộ quan sát | [Bài cao độ, chương 10](10_altitude_hold.md) |
| G5: flow | G4; tịnh tiến đi-về, quay quanh gốc quang học rồi CG, độ cao/trễ | S/K/vector lệch được kiểm trên lượt độc lập; lỗi→hiệu chuẩn/quang học/thời gian | [Bài XY, chương 11](11_horizontal_hold_and_anchor.md) |
| G6: chế độ/AW | Phát lại/thử bàn với đầu ra tắt: flow khỏe, spool>2 s, origin/chuyển chế độ/suy ngược/lỗi | Sức khỏe≠quyền dùng, giữ bộ quan sát, LAND lặp không khởi động lại, motor không tăng sau touchdown/KILL; lỗi→chế độ/AW | [Chương 9–10](09_dieu_khien_motor_modes.md) |
| G7: tư thế/hệ cơ điện | G0–G6; giá bảo vệ, raw rate/PID/đầu ra cuối/dòng/điện áp/tham chiếu | Đáp ứng vòng trong đo được, dập dao động/nhiễu/dự trữ tốt, mô hình lực có số đo; lỗi→G0/G3/rate/hệ cơ điện | [Rate chương 9](09_dieu_khien_motor_modes.md), [lực đẩy chương 10](10_altitude_hold.md) |
| G8: vận tốc z→cao độ | G7/G4; XY tắt, quỹ đạo có giới hạn, tham chiếu độc lập | Bám lệnh không dao động/vượt miền thử, chuyển chế độ/LAND tốt; lỗi→G4/G7/lực đẩy/AW | [Chương 10](10_altitude_hold.md) |
| G9: hãm XY→vị trí | G5/G8; v_sp=0, P vị trí=0 trước, camera XY/cao độ | Hãm vận tốc thật đúng hướng, giữ được cao độ/dự trữ; lỗi→G5/G7/G8 | [Chương 11](11_horizontal_hold_and_anchor.md) |
| G10: thời lượng local | G9; đứng yên/đi-về/tham chiếu, giới hạn độ lệch/yaw/mất mẫu | Thời lượng/bán kính có ngân sách, không đặt lại origin che trôi; lỗi→phép đo/anchor | [Độ trôi chương 11](11_horizontal_hold_and_anchor.md) |
| G11: lỗi/LAND/chạm sàn | Phát lại rồi không cánh; có lực chỉ trong miền đã đo | Đúng mức lỗi/xác nhận tiếp xúc/dừng, mỗi motor không tăng sau touchdown; lỗi→sức khỏe/máy trạng thái | [Chương 9–10](10_altitude_hold.md) |
| G12: nghiệm thu lặp | G0–G11, tham chiếu/đồng bộ/hiệu chuẩn, phiếu kết quả | Sai số, vùng thử, thời gian và các điều kiện xử lý lỗi cùng đạt; lỗi→mốc có bằng chứng | §12.5 dưới đây |

G11 thử riêng lỗi link/flow/range/BMP/IMU/deadline/pin. Không chủ ý mất IMU khi bay tự do để “xem có cứu được”; thử bàn đủ kiểm dừng khi lỗi nghiêm trọng. Flow tốt nhưng XY bị chặn trên sàn không phải mất flow. Sau touchdown phải kiểm từng motor cuối, không chỉ lệnh lực chung hoặc chữ chế độ. Chọn timeout từ phép đo khi đầy tải; chưa có số thật thì giữ nhãn đề xuất/cần đo.

## 12.2. Đổi một hệ số rồi quay lại có kiểm chứng

Trước khi đổi hệ số cần cấu hình gốc hợp lệ: hệ số dự kiến theo mô hình/đáp ứng đã kiểm ở chương 10 §10.2 hoặc cấu hình đạt trên giá thử có ID. Bài rate P/D và nhiễu ở chương 9; vòng ngoài chỉ chỉnh sau vòng trong, phép đo và hệ cơ điện. Nói tăng hệ số một tỉ lệ chưa giải thích hệ số ban đầu từ đâu.

**Đầu vào và log:** giữ cùng phần cứng/cánh/khối lượng/giá thử; Vbat/nhiệt độ phải so sánh được. Cần tham chiếu h_bottom đồng bộ, h_sp/h_est/vz, az_raw/I, yêu cầu/đầu ra cuối/c_eff/phần dư, cờ bão hòa, thời điểm/tuổi mẫu và mã cấu hình. Log đầy đủ giữ cả chuyển tiếp và dừng; chọn trước cửa sổ so đoạn ổn định.

Ví dụ tổng hợp giả định A đã đạt trên giá thử; phiếu B ghi chỉ tăng P cao độ 20%. Dữ liệu dưới **không được sinh từ mô phỏng hệ số**, mà là kịch bản để học đọc kết quả. Sai số tham chiếu so giá trị đặt e=A·sin(2π·0,8t), t=0…5 s, dt=0,01 s. Biên độ A/A_RETURN=0,04 m, B=0,07 m; ước lượng trễ 20/60 ms. Lệnh lực chung hiệu dụng của B bị giảm 18 µs so yêu cầu từ 0 tới 0,90 s.

| Lượt/cấu hình | RMS cao độ từ tham chiếu [m] | Tỉ lệ mẫu bão hòa | Độ trễ ước lượng giả định | Quyết định |
|---|---|---|---|---|
| A | 0,02826 | 0 | 20 ms | Giữ cấu hình gốc để đối chiếu |
| B | 0,04945 | 91/501≈0,18164 | 60 ms | Hoàn tác; kiểm độ trễ/dự trữ |
| A_RETURN | 0,02826 | 0 | 20 ms | Lượt gốc lặp khớp trong ví dụ |

RMS=sqrt(sum(e_i²)/501); B/A=1,75 đúng tỉ lệ biên độ. 0,90 s là cận dưới thời gian bão hòa; không biết lỗi giữa các bản ghi. [tuning_rollback.csv](../examples/tuning_rollback.csv) dùng schema bài học rút gọn, không là đầu vào của log_analysis.py. Dữ liệu tổng hợp không chứng minh tăng P là nguyên nhân duy nhất.

![Đọc kết quả rồi hoàn tác cấu hình](../figures/12_tuning_rollback.svg)

*Hình 12.1. DỮ LIỆU MÔ PHỎNG — A→B→A_RETURN. Tham chiếu B dao động lớn hơn, ước lượng đi sau, đầu ra cuối thiếu yêu cầu. Quay về A là quyết định cụ thể; cần kiểm bộ quan sát/vòng vận tốc/hệ cơ điện/bộ phân bổ bằng thử riêng trước bước chỉnh tiếp.*

**Thực hành 12.1 — một vòng sửa có đường quay lại.**

1. Viết giả thuyết: “tăng P cao độ sẽ giảm sai số bám”; chỉ đổi hệ số ấy, giữ bộ quan sát/hover/giới hạn/cách lắp. Với miền sai số đã đo, phát lại Δv_sp=ΔK_pos·e_h, kiểm giới hạn, tốc độ đổi và quyền chấp hành cuối trước thử.
2. Lưu A và ID hoàn tác; đặt giới hạn, cách dừng, tham chiếu và cửa sổ log. Thiếu dữ liệu/tham chiếu hoặc mốc chưa đạt thì làm phát lại/thử bàn tương ứng.
3. Thu B cùng cách/điều kiện; so tham chiếu, sai số ước lượng, dữ liệu thô/lệnh chấp nhận/đầu ra cuối/phần dư, nguồn và nhiễu. RMS tốt không bù được việc ra vùng thử, xử lý lỗi sai hoặc thiếu quyền chấp hành.
4. Với B trên, dừng tăng P và hoàn tác A. Trễ thì phát lại G4; đầu ra cuối thiếu thì G7/bộ phân bổ/mô hình lực. Không cùng lượt giảm lọc, tăng I và đổi hover.
5. Thu A_RETURN sau hoàn tác. Không trở lại như A thì kiểm pin/nhiệt/giá thử/hiệu chuẩn thay đổi; chưa gọi hệ số đã xác minh. Giữ log thô B và lý do hoàn tác.
6. Chỉ chốt cấu hình mới khi nhiều lượt/tham chiếu cùng ủng hộ và dừng đúng; ghi trước/sau/đơn vị/log ID vào phiếu C.

Ra miền thử, điện áp/tuổi mẫu/nguồn đo xấu hoặc dao động tăng thì dừng theo chính sách và hoàn tác. Thay pin/cánh/khối lượng/giá thử thì so lại cấu hình gốc phù hợp. Bão hòa kéo dài không có nghĩa cần thêm Ki; điện áp và lực dự trữ cần phép đo riêng.

## 12.3. Chạy công cụ với CSV đo của bạn

[tuning_workbench.py](../examples/tuning_workbench.py) là công cụ trên máy tính, chỉ dùng thư viện chuẩn, cho **ba phép tính**: phát lại bộ quan sát cao độ, khớp lực đẩy cục bộ và khớp S/K flow rồi kiểm trên dữ liệu riêng. CSV phải được giải mã và đồng bộ trước. Công cụ không giải mã firmware/telemetry cũ, căn đồng hồ/trích camera hoặc tự chọn hệ số/kết luận đạt.

Mỗi dòng cần dataset_kind=measured hoặc synthetic, run_id và config_id; một file là một lượt/cấu hình. Số dùng dấu chấm, không để trống/NaN; thời điểm mẫu tăng nghiêm ngặt. Giữ CSV gốc; file trace/SVG phải khác đầu vào và khác nhau.

| Kind | Cột tối thiểu ngoài thông tin lượt đo | Cách đổi dữ liệu và giới hạn |
|---|---|---|
| height | t_s, range_m, ct, sensor_z_W_m, bottom_z_W_m, h_ref_m | Khoảng cách thô mm→m; ct=cosroll·cospitch khi tia thẳng với thân; vector lệch đã xoay bằng q tại mẫu. h_ref là khoảng hở đáy từ thước/video độc lập. Sàn ngang; chuẩn bị gyro/quaternion/thời gian trước khi chạy |
| thrust | Vbat_V, mass_kg, c_us, T_total_N | Mỗi dòng là trung bình lúc ổn định của tổng bốn motor, lực[N], xung[µs]. Vbat_V là mức điện áp ổn định đã xác minh chung cho nhóm≥3 điểm; giữ độ dao động điện áp/dòng/nhiệt và log thô riêng. Không làm tròn một dải điện áp rộng thành cùng một mức |
| xy | t_s, segment, h_sensor_m, raw_x, raw_y, ref_vf_m_s, ref_vl_m_s, p_rad_s, q_rad_s, r_rad_s, sensor_x_m, sensor_y_m, sensor_z_m | Raw protocol cm/s@1m trước đổi trục có dấu; gyro sửa chung trong FLU[rad/s], tham chiếu CG[m/s], vector lệch[m]. Gần phẳng, sàn đứng yên. Không đưa mm hoặc deg/s vào trường SI |

Các segment XY: bias khi cả thân đứng yên; fit_translation không quay; fit_rotation quanh gốc quang học cố định; check_translation/check_rotation/check_static dành riêng để kiểm. Khớp K cần vận tốc quay theo ba trục độc lập; dữ liệu suy biến bị từ chối. Hai dung sai bắt buộc do bạn đo: still-rate từ nhiễu gyro đứng yên, fixture-speed tolerance từ nhiễu/độ không chắc tham chiếu. fit_rotation phải thỏa v_ref_CG+(omega×r)_xy≈0 trong dung sai đó; check_rotation quanh CG thì v_ref≈0. Dung sai quá rộng có thể học tịnh tiến thành bù quay; cần giữ nguồn gốc hiệu chuẩn và đồ thị phần dư.

Chạy lệnh sau từ thư mục gốc workspace với **dữ liệu tổng hợp đi kèm**; các tham số không là mặc định cho phần cứng:

```powershell
python -X utf8 docs/drone_manual/examples/tuning_workbench.py --help
python -X utf8 docs/drone_manual/examples/tuning_workbench.py height docs/drone_manual/examples/tuning_height.csv --omega 20 --gap-max-s 0.02 --trace-out docs/drone_manual/build/tuning_height_trace.csv --svg-out docs/drone_manual/build/tuning_height_plot.svg
python -X utf8 docs/drone_manual/examples/tuning_workbench.py thrust docs/drone_manual/examples/tuning_thrust.csv
python -X utf8 docs/drone_manual/examples/tuning_workbench.py xy docs/drone_manual/examples/tuning_xy.csv --still-rate-max-rad-s 1e-8 --fixture-speed-tolerance-m-s 1e-6 --plot-gap-max-s 0.03 --svg-out docs/drone_manual/build/tuning_xy_plot.svg
```

Với log thật, thay CSV, băng thông thử bộ quan sát, giới hạn mất mẫu và dung sai giá thử bằng số đo/cấu hình của bạn. Nhãn measured chỉ là khai báo; công cụ không kiểm camera/dây thay bạn. Cao độ có khoảng mất mẫu quá giới hạn thì bị từ chối, không tự nội suy/khởi tạo lại. SVG XY tách các đoạn và khoảng mất bản ghi theo ngưỡng vẽ offline; đó không phải ngưỡng tuổi mẫu khi bay. Đồ thị vẽ đúng mẫu đầu vào, không làm mượt. JSON báo kết quả khớp/RMS và giới hạn, không sửa sample_config hoặc ARM.

**Thực hành 12.2 — dùng một log thật đã đồng bộ.**

1. Đổi dữ liệu đã giải mã sang schema đúng đơn vị/điểm tham chiếu; giữ file thô, bảng đổi đơn vị và mã hiệu chuẩn/đồng bộ.
2. Chọn đoạn trên giá theo kind; lực đẩy giữ mức điện áp ổn định, XY tách đoạn khớp/kiểm. Đo dung sai từ dữ liệu độc lập trước khớp.
3. Đọc help rồi chạy; so JSON với tính tay, SVG với video/dữ liệu thô. Loại dữ liệu và mã cấu hình phải đúng.
4. Bị từ chối vì mẫu lặp/mất, dữ liệu suy biến/không hữu hạn thì sửa xử lý đầu vào hoặc lấy lại đoạn hợp lệ; không âm thầm xóa lỗi hoặc đổi nhãn synthetic→measured.
5. Chọn module/cấu hình cần sửa theo bài chương 10–11, giữ nhóm khác. Xác nhận bằng dữ liệu riêng/thử bàn rồi mới qua mốc tiếp.

Chưa đủ tham chiếu/thời gian hoặc chưa rõ mất mẫu thì dừng kết luận chỉnh hệ số; vẫn có thể đọc dữ liệu thô/driver/phát lại độc lập. Khớp lực chỉ mô tả quan hệ cục bộ lúc ổn định, không đo độ trễ động/dự trữ. Khớp XY chưa xác minh mọi ghép chuyển động/ánh sáng/miền hoạt động.

## 12.4. Ghi log và tạo tham chiếu đủ để đọc lỗi

Vòng rate 250 Hz cần luồng log khoảng 100–250 Hz gồm dữ liệu thô, P/I/D, đầu ra cuối, phần dư và thời điểm. Status 10 Hz hoặc log lịch sử≈2 Hz không thấy dao động/nhiễu/lỡ hạn ngắn. Dữ liệu navigation/đánh giá sai số 50 Hz không thay luồng nhanh. Chọn luồng theo bài, tránh gửi tất cả làm chặn điều khiển.

UART 8N1 có thông lượng lý thuyết baud/10 byte/s. 115200→11 520 byte/s; 40 byte×250 Hz=10 000, nav 64 byte×100 Hz=6400, tổng 16 400 trước header/sự kiện đã vượt. Bộ đệm vòng chịu dữ liệu dồn ngắn, không chữa thiếu thông lượng kéo dài. Baud 460800 chỉ chọn sau khi kiểm tốc độ duy trì của bộ nhận, cầu USB và chương trình ghi thật.

**Thực hành 12.3 — ngân sách log khi đầy tải, không cánh.** Cần schema/kích thước/tốc độ bản ghi, bộ nhận, bộ đếm số thứ tự, scope và phép đo thời gian.

1. Tính tải mỗi luồng gồm header/sự kiện; so tốc độ duy trì và dự trữ đã đo.
2. Chạy cảm biến/Wi-Fi/log cùng tải; ghi số bản ghi mất ở MCU/máy tính, mức đầy cao nhất bộ đệm, WCET/deadline/rawdt/tuổi mẫu. OLED không truyền I2C lúc bay.
3. Tăng tải chẩn đoán có giới hạn; tràn thì bỏ bản ghi chẩn đoán và báo số mất, không chặn điều khiển/IMU hoặc đợi sắp thứ tự navigation.
4. Thiếu thông lượng thì chọn luồng theo bài/tăng baud đã kiểm. Log cả 4 đầu ra dừng/PWM_at_stop, giữ sự kiện tới khi rotor dừng cơ học. Tuổi mẫu/deadline/số mất không đạt thì dừng chỉnh vòng nhanh, sửa log/lịch chạy/ngân sách rồi đo lại.

Video bên/thước đo đáy cần kiểm camera, thị sai và khả năng nhìn rõ điểm đo; video trên/lưới cần hiệu chuẩn phối cảnh theo cao độ và marker→CG. Không lấy q/height của bộ ước lượng đang nghiệm thu để sửa tham chiếu rồi bỏ qua tương quan. Đồng bộ bằng sự kiện nhìn thấy và có thời điểm log đã đo; thời gian phơi sáng/đệm camera/độ trôi đồng hồ đều góp vào độ không chắc. Vận tốc 0,20 m/s, lệch đồng bộ 50 ms tạo lỗi vị trí 0,01 m.

**Thực hành 12.4 — dựng tham chiếu.** Motor dừng lúc setup; cần camera/thước/lưới/marker.

1. Đo mốc, tỷ lệ, extrinsics và độ không chắc tại nhiều độ cao/vị trí.
2. Đo sự kiện đồng bộ và độ trôi đồng hồ; đổi thời gian video sang thời gian mẫu MCU.
3. Trích tham chiếu kèm cờ hợp lệ; chỉ ghép dòng có tham chiếu thật đủ chất lượng. Không điền ước lượng vào ô tham chiếu bị mất.
4. Chọn cửa sổ ổn định theo sự kiện/thời gian xác lập trước tính sai số; giữ chuyển tiếp/dừng/khoảng mất riêng. Tham chiếu thiếu thì dừng nghiệm thu vị trí, sửa phép đo và xác nhận lại.

## 12.5. Nghiệm thu bằng số đo và bằng chứng dừng

Sai số bám dùng tham chiếu−giá trị đặt; sai số ước lượng dùng ước lượng−tham chiếu:

```text
e_h = h_ref − h_sp                                      [m]
e_radius = sqrt((x_ref−x_sp)²+(y_ref−y_sp)²)              [m]
RMS = sqrt(sum(e_i²)/N)
p95 = percentile95(abs(e_i))
```

Tiêu chí đề xuất: cao độ RMS≤0,05/p95≤0,10 m; bán kính XY RMS≤0,10/p95≤0,20 m. Thử nhiều lượt ổn định 30 s sau xác lập, **không vượt ngân sách thời lượng local**. Báo riêng sai lệch lớn nhất/việc vượt vùng đánh dấu, độ trôi, tuổi mẫu/WCET/deadline/bản ghi mất và chế độ/lỗi/dừng. Một chỉ số tốt không bù được điều kiện xử lý lỗi chưa đạt.

[log_analysis.py](../examples/log_analysis.py) đọc schema drone_manual_log_v1, units SI_m_s_rad_us, tham chiếu h/x/y đầy đủ đã đồng bộ và thông tin lượt đo; khác schema giá thử của workbench. Xem help để đổi tên trường. ref_independent=1, nguồn và độ không chắc phải có bằng chứng thật; công cụ kiểm khai báo, bạn kiểm phép đo.

```powershell
python -X utf8 docs/drone_manual/examples/log_analysis.py --help
python -X utf8 docs/drone_manual/examples/log_analysis.py docs/drone_manual/examples/illustrative_log.csv --start 5 --end 35
```

Đổi sang file đo/cửa sổ của bạn, thêm --require-measured và --json-out result.json. Với illustrative_log.csv tổng hợp, --require-measured phải từ chối. Cửa sổ 5–35 s có 1495 dòng được giữ: RMS cao độ≈0,00481 m, RMS bán kính XY≈0,05813 m, khoảng mất bản ghi 0,14 s, cận dưới thời gian bão hòa 2,50 s và flow-invalid 0,18 s. Đây là kết quả toán trên ví dụ, không chất lượng drone.

Công cụ tính **RMS/p95 theo mẫu**, không trọng số theo thời gian; lấy mẫu không đều/mất mẫu có thể làm đoạn ghi dày ảnh hưởng quá nhiều. Không nội suy khoảng mất hoặc suy đỉnh đã bỏ lỡ. p95 nội suy giữa các mẫu đã sắp thứ tự; thời gian invalid/bão hòa là cận dưới giữa bản ghi liên tiếp cùng cờ, khoảng mất tách đoạn. --gap-limit-s mặc định 0,05 s là ngưỡng mất bản ghi offline, không ngưỡng tuổi mẫu khi bay. PWM_at_stop chứng minh lệnh điện, không rotor đã ngừng.

**Thực hành 12.5 — G12 và dữ liệu cần từ chối.**

1. Chạy cửa sổ tổng hợp trên và tính lại; --require-measured phải thoát mã 2. Trên bản copy, đổi units/xóa tham chiếu phải bị từ chối; giữ log gốc.
2. Dữ liệu đo đã kiểm tham chiếu/đồng bộ thì chọn cửa sổ theo sự kiện trước, báo cả chuyển tiếp/ổn định/dừng và khoảng mất.
3. So với độ không chắc: RMS=0,045 m, độ không chắc=0,020 m sát tiêu chí 0,05 m thì chưa đủ dự trữ kết luận. Cải thiện tham chiếu/lặp hoặc ghi không đủ phân giải; không trừ độ không chắc để làm sai số nhỏ.
4. Lặp nhiều lượt cùng cấu hình, ghi cả lượt không đạt vào [phiếu D/E](../examples/measurement_forms.md), đính kèm log/video/cấu hình/báo cáo. Kiểm 4 xung cuối/PWM_at_stop và rotor dừng cơ học thật.
5. Lỗi nào quay mốc có dữ liệu phân biệt; p95 đạt mà sai lệch lớn nhất ra vùng thử thì vẫn không đạt giữ vùng. Chỉ chốt tổng thể khi sai số, thời gian/sức khỏe/dừng và nhiều lượt đều đạt trong miền đã đo.

## 12.6. Tự kiểm tra

1. Rate chậm nhưng đầu ra cuối thiếu yêu cầu: tăng P ngay? **Kiểm quyền chấp hành/lực đẩy/điện áp/đơn vị trước.**
2. 16,4 kB/s trên UART115200/8N1? **Vượt 11,52 kB/s lý thuyết trước overhead.**
3. ref_independent=1 đủ chứng minh tham chiếu? **Cần nguồn gốc/hiệu chuẩn/mốc/độ không chắc/đồng bộ.**
4. Hoàn tác A nhưng A_RETURN khác A? **Điều kiện/hệ cơ điện/hiệu chuẩn có thể đổi; chưa quy hết về hệ số.**
5. Khớp lực dùng cân kgf như N? **Phải đổi đơn vị; tổng bốn motor khác một motor.**

Theo [DESIGN.md](../DESIGN.md) §9–10. [Chương 13](13_troubleshooting_exercises_and_next_steps.md) giúp tìm tầng đầu tiên sai khi các bài trên chưa phân biệt đủ.
