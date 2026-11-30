# Chương 1. Hiểu đúng bài toán trước khi xây drone

Một drone bốn động cơ (quadcopter) phải giải quyết nhiều việc đồng thời: biết nó đang nghiêng bao nhiêu, tạo đủ lực để không rơi, biết nó đang đi về đâu và quyết định khi nào phải dừng. Với người quen lập trình, có thể hình dung đây là một chương trình liên tục đọc dữ liệu, cập nhật trạng thái và xuất lệnh. Khác với một chương trình xử lý file, lệnh sai của chu kỳ trước đã làm vật thật chuyển động; chu kỳ sau phải bắt đầu từ trạng thái mới ấy.

Quyển sách này hướng dẫn xây hệ thống giữ khoảng hở đáy ở 0,80–1,00 m và giữ vị trí ngang trong một vùng thử có điều kiện rõ. Thiết kế v1.0 đã được review về kiến trúc; phần mềm nhúng (firmware), điện/timing và bay còn phải kiểm trên phần cứng. Bộ điều khiển tỉ lệ–tích phân–đạo hàm (proportional–integral–derivative, PID) và cách hiệu chỉnh tham số (tuning) được học ở chương 3 và 9–12. Ví dụ số là minh họa; đo tham số trước khi ARM, tức cho phép hệ điều khiển động cơ hoạt động.

## 1.1. Ba điều có thể bị gọi nhầm là “hover”

Giữ tư thế (attitude hold) điều chỉnh hướng khung. Hai đại lượng nghiêng chính là roll và pitch; yaw biểu diễn hướng mũi. Giữ khung phẳng giúp lực đẩy hướng lên, nhưng không bảo đảm lực đủ lớn, không bảo đảm vận tốc ngang bằng không và không bảo đảm vị trí đúng.

Giữ độ cao (altitude hold) dùng phép đo chuyển động đứng để tăng hoặc giảm lực đẩy chung. Giữ vị trí (position hold) dùng thông tin x/y để nghiêng khung theo hướng đưa drone về điểm mong muốn. Muốn dừng một vật đang trôi, cần một khoảng thời gian tạo lực ngược vận tốc; việc “lập tức phẳng lại” thường chỉ bỏ gia tốc ngang, còn vận tốc cũ vẫn tồn tại.

```text
T_z − m*g = m*a_z
p_next = p + v*dt       (khi vận tốc gần không đổi trong dt)
```

Ở đây `T_z` là thành phần lực đẩy đứng [N], `m` là khối lượng [kg], `g ≈ 9,81 m/s²`, `a_z` là gia tốc lên [m/s²], `p` là vị trí [m], `v` là vận tốc [m/s], `dt` là thời gian [s]. Phương trình đầu bỏ qua lực cản và các tương tác gần sàn; phương trình thứ hai là gần đúng rời rạc trong một khoảng ngắn.

**Ví dụ minh họa:** khung phẳng, vật nặng 0,50 kg, tổng lực đẩy 4,70 N. Trọng lực là 4,905 N; gia tốc đứng bằng `(4,70 − 4,905)/0,50 = −0,41 m/s²`. Nó vẫn có thể rơi dù góc roll/pitch được giữ rất tốt. Nếu cùng vật đang trôi 0,20 m/s trên sàn ít gió và giữ khung phẳng trong 2 s, quãng dịch chuyển gần 0,40 m. Đây không phải khối lượng hoặc lực đẩy đã đo của drone trong repo.

| Mục tiêu | Cần đo/ước lượng | Lệnh điều khiển trực tiếp | Điều vẫn có thể sai |
|---|---|---|---|
| Giữ tư thế | Góc và tốc độ quay | Chênh lệch motor | Cao độ và x/y |
| Giữ độ cao | Cao độ và vận tốc đứng | Lực đẩy chung | Trôi ngang |
| Giữ vị trí ngang | x/y và vận tốc ngang | Góc nghiêng mong muốn | Drift do sai cảm biến/mốc |

![Hệ thống điều khiển đề xuất](../figures/01_system.svg)

*Hình 1.1. Toàn hệ thống đề xuất v1.0. Mũi tên từ chuyển động trở về cảm biến tạo vòng phản hồi. Người học cần phân biệt đường điều khiển, đường lệnh vận hành và nguồn điện; một đường tốt không sửa được lỗi của đường khác.*

**Thực hành 1.1 — phân loại một trạng thái.** Đầu vào: giấy, máy tính tay; chưa cần cấp điện drone.

1. Viết ba trạng thái: phẳng nhưng rơi; đúng cao độ nhưng trôi; đúng điểm nhưng rung góc.
2. Với mỗi trạng thái, ghi vòng nào cần dữ liệu phản hồi để sửa nó.
3. Giả sử drone trôi 0,15 m/s trong 3 s; tính quãng đường khi không tạo lực hãm.
4. Ghi vì sao chỉ đặt roll/pitch bằng 0 không đủ để quay về điểm ban đầu.

Kết quả mong đợi: lần lượt là vòng đứng, vòng ngang và vòng tư thế; quãng đường gần 0,45 m. Dấu hiệu hiểu sai là trả lời “tăng mọi PID” mà chưa biết vòng nào quan sát được sai số. Điều kiện dừng: không dùng phép tính trên để chạy motor; bài chỉ kiểm tra mô hình tư duy.

## 1.2. Drone này có gì trong source thật?

Repo có hai firmware quan trọng. `main/drone_espnow_final/drone_espnow_final.ino` đọc cụm cảm biến quán tính (inertial measurement unit, IMU), ước lượng tư thế và điều khiển chênh lệch motor. Xung có độ rộng thay đổi (pulse-width modulation, PWM) tới bộ điều khiển tốc độ động cơ (electronic speed controller, ESC). Lực đẩy chung chạy theo diễn tiến đặt trước; không có driver MTF/BMP/GPS để phản hồi cao độ/x/y. Vì thế main có **vòng kín tư thế, hở vòng lực đẩy chung**; mô tả “giúp cất cánh” chưa được xác nhận bằng phép đo bay độc lập.

`drone_alt_hold_1m/drone_alt_hold_1m.ino` thêm MTF đo khoảng cách/chuyển động quang học (optical flow), BMP3xx đo áp suất và các vòng đứng/ngang. Ý tưởng chia vòng hữu ích, nhưng audit tìm được các lỗi phải sửa trước khi đổi PID. Năm nhóm dưới đây dẫn tới nội dung sẽ học; bằng chứng source từng lỗi nằm trong [AUDIT §4](../AUDIT.md).

| Lỗi đã đối chiếu code | Cơ chế gây sai | Nơi học cách sửa |
|---|---|---|
| Trộn dữ liệu tốt với quyền dùng nó | Trên sàn, XY bị chặn nhưng timer lại báo mất flow | Health/điều kiện sử dụng, §9.5 |
| Reset origin khi rời sàn/vào hold | Xóa dịch chuyển khỏi sai số; không trở về điểm ARM | Hệ trục và odometry, §8.4 |
| Trục, độ lệch gyro và thời điểm không thống nhất | Các module hiểu khác dấu/chuyển động; flow ghép với height trễ | Trục §2.3, cảm biến/ước lượng chương 7–8 |
| Mixer đổi lệnh nhưng PI không biết | I đòi thêm phần lệnh motor không thực hiện được | Final suy ngược/AW, §9.4 |
| Chạm sàn còn đường tăng motor | Giảm lực chung nhưng sửa góc lại tăng một motor | Touchdown latch, §9.5 |

**Ví dụ logic từ source:** tăng 1050→1380 µs ở 200 µs/s cần 1,65 s. Nếu “chưa dùng flow trên sàn” lại tăng timer mất flow và hủy sau 1,5 s, chương trình có thể dừng trước ngưỡng nhấc lên. Audit có trace tính trên host; đây là lỗi logic, chưa phải mô phỏng bay. Tăng hệ số không chữa sự nhầm đó.

```text
flow_data_ok = sample_valid AND age_ok AND quality_ok AND geometry_ok
xy_control_eligible = flow_data_ok AND airborne AND height_ok AND mode_allows_xy
lost_data_timer chỉ theo flow_data_ok, không theo xy_control_eligible.
```

Mã giả này phân biệt **phép đo dùng được** với **điều khiển được phép dùng phép đo**. Trên sàn, dữ liệu tốt và XY bị chặn là bình thường.

**Thực hành 1.2 — đọc lỗi logic.** Đầu vào: [AUDIT.md](../AUDIT.md), giấy; nguồn motor ngắt.

1. Đọc A01 và A02, tách hành vi chứng minh bằng code khỏi tác động cần thử trên phần cứng.
2. Vẽ 2 s quay motor chậm trên sàn với `flow_data_ok=true`, `airborne=false`.
3. Ghi timer loss và origin mong đợi; đối chiếu hợp đồng ở §9.5.

Đạt khi timer loss=0 và origin không đặt lại lúc rời sàn/vào hold. Sai nếu từ code suy ra motor thật chắc chắn thiếu lực. Dừng ở đọc/phát lại; bài phần cứng cần mốc kiểm tra nguồn và đầu ra ở chương 5.

## 1.3. Mục tiêu 80–100 cm có mốc đo cụ thể

Sách chọn trước ARM một giá trị đặt nằm trong 0,80–1,00 m; bài tích hợp dùng 0,90 m. Khoảng 80–100 cm là **miền chọn giá trị đặt**, không có nghĩa sai số ±10 cm được mặc nhiên chấp nhận. Cao độ `h_bottom` là khoảng hở đứng từ điểm chuẩn đáy dưới tâm khung tới sàn ngang. Điểm này phải được đánh dấu; không đổi sang tâm cảm biến hoặc CG trong lúc đọc log. Chương 2 giải thích vì sao range dọc tia, height cảm biến và height đáy khác nhau.

Giữ ngang có hai cấp. `LOCAL_HOLD` dùng gyro/tư thế và MTF để ước lượng vận tốc, rồi tích phân thành vị trí tương đối. Nó phù hợp cho phép thử hữu hạn trên sàn có vân bề mặt (texture), đủ sáng, ít gió. `ANCHORED_HOLD` thêm nguồn tọa độ và hướng (pose) x/y/yaw có mốc phòng cố định, ví dụ camera đã hiệu chuẩn (calibration) nhìn dấu nhận dạng (marker); thiết bị này chưa có trong BOM thật. Thiết kế có giao diện mở rộng nhưng không tuyên bố đã triển khai.

Tính quan sát được (observability) trả lời câu hỏi: từ các phép đo hiện có, có phân biệt được hai trạng thái thật hay không? Flow đo chuyển động ảnh kết hợp với chiều cao, không nhìn thấy một nhãn “tọa độ phòng x=...” trên mặt sàn. Gyro đo quay, accelerometer thấy hướng trọng lực, nhưng trọng lực không chỉ về Bắc. Vì vậy flow và gyro không cung cấp vị trí/yaw tuyệt đối không trôi.

```text
Sai số vị trí do bias vận tốc gần không đổi: e_p ≈ b_v * t
```

`e_p` [m], `b_v` [m/s], `t` [s]. Giả định độ lệch có cùng hướng trong hệ trục giữ và chưa có nguồn ngoài sửa nó. **Ví dụ minh họa:** còn độ lệch 0,01 m/s thì sau 30 s sai số có thể 0,30 m. Gain cao hơn không làm bộ ước lượng biết độ lệch nào là chuyển động thật. Nếu yêu cầu sai số tối đa 0,10 m và đo được bound độ lệch 0,005 m/s, riêng độ lệch đã tiêu hết ngân sách sau 20 s; các sai số khác còn làm thời gian cho phép ngắn hơn. Các con số này không phải phép đo MTF đang lắp.

Origin local được lưu một lần khi ARM; trục W giữ hướng mũi lúc đó. Trong lúc còn chạm sàn không tích phân nhiễu; khi rời sàn bắt đầu odometry với origin cũ. Điều này giả định drone chưa trượt trước rời sàn. Không có anchor thì trượt trên sàn cũng chưa chắc được quan sát đầy đủ. Bật position hold không đặt lại x/y về 0: giá trị đặt vẫn là điểm cất cánh; bài hãm vận tốc `v_sp=0` được thử riêng trước bài quay về vị trí.

## 1.4. Định nghĩa thành công bằng một phép đo độc lập

Nghiệm thu phải so với thước/video hoặc cảm biến độc lập. Nếu bộ điều khiển và báo cáo cùng dùng một bộ ước lượng sai hệ số tỷ lệ, cả hai có thể “đồng ý” dù drone thật ở sai chỗ. Camera bên cạnh đo cao độ, camera trên cao có lưới đo x/y; marker quy về đúng điểm đáy/CG và đồng bộ với log.

Sai số cao độ `e_i=h_i−h_sp` [m]; RMS `sqrt(sum(e_i²)/N)` đo mức sai số điển hình. Ví dụ +0,02; −0,04; +0,01 m cho RMS≈0,0265 m. Sai số ngang dùng bán kính `sqrt(e_x²+e_y²)` [m]. Chương 12 giải thích p95, cửa sổ đo, độ không chắc và biểu mẫu; ba mẫu ở đây chỉ để học phép tính.

Mục tiêu đề xuất: height RMS≤0,05 m, p95≤0,10 m; ngang radius RMS≤0,10 m, p95≤0,20 m, thử nhiều lượt. Đây là tiêu chí để đo, chưa là kết quả đạt.

**Thực hành 1.3 — viết đặc tả phép thử.** Đầu vào: sơ đồ căn phòng, giấy, thước; chưa bay.

1. Đánh dấu vùng thử, điểm xuất phát và nơi đặt camera sao cho không chắn vùng nhìn MTF.
2. Ghi giá trị đặt 0,90 m từ đúng điểm đáy, thời lượng steady đề xuất 30 s, điều kiện ánh sáng/sàn/pin.
3. Ghi cách lấy reference cao độ và x/y, độ chia thước và cách đồng bộ video/log.
4. Tạo bảng trống gồm run ID, cấu hình ID, RMS, p95, overshoot, max radius, độ trôi và lý do dừng.
5. Liệt kê mốc kiểm tra trước thử: nguồn, đầu ra/dừng, axes, sensors, flow quay, chế độ phát lại, attitude, đứng, ngang.

Kết quả mong đợi: một phép thử có thể lặp lại và đánh giá cả khi bộ ước lượng sai. Fail nếu chỉ dùng `height_est` làm reference hoặc không biết “0,90 m đo từ đâu”. Điều kiện dừng được ghi trước: ra khỏi vùng đã đánh dấu, dữ liệu mất chất lượng, rung/tilt bất thường, pin/nguồn xấu hoặc không kiểm được lệnh dừng. Chương 12 cung cấp biểu mẫu và trình tự thử cụ thể; việc chưa bay không ngăn hoàn thành các bài giấy và bench.

## 1.5. Tự kiểm tra và đáp án

1. Khung phẳng, cao độ giảm đều. Có đủ bằng chứng để đổi hệ số góc không? **Đáp án:** chưa; trước hết xem cao độ/vận tốc đứng, collective yêu cầu/đầu ra, nguồn và lực đẩy. Góc phẳng không chứng minh lực đẩy cân trọng lực.
2. MTF mới báo đúng range, nhưng flow chất lượng xấu. Có thể giữ cao độ không? **Đáp án:** range và attitude còn tốt có thể phục vụ vòng đứng theo policy; điều khiển ngang không đủ điều kiện. Chất lượng flow xấu không tự làm range xấu.
3. Khi bật hold có nên đặt `p_est=0` để sai số dễ nhìn? **Đáp án:** không. Điều đó thay câu hỏi điều khiển và xóa dịch chuyển đã xảy ra. Origin ghi/lưu tại ARM; entry hold dùng giá trị đặt và bộ ước lượng liên tục.
4. Bias vận tốc 0,008 m/s trong 25 s tạo sai số bao nhiêu? **Đáp án:** gần 0,20 m theo mô hình độ lệch không đổi; chưa kể yaw, hệ số tỷ lệ và khoảng mất mẫu.
5. `PASS design analysis` chứng minh gì? **Đáp án:** kiến trúc đã được đối chiếu về tính nhất quán. Nó không chứng minh compile, nạp board, điện áp, timing, force hoặc chất lượng bay.

Nguồn nền cho chương này là [thiết kế v1.0](../DESIGN.md) §1, §8, §10 và [audit tổng hợp](../AUDIT.md) §3–6. Chương tiếp theo biến các khái niệm “nghiêng”, “lực”, “mốc” thành các đại lượng có dấu và đơn vị để module trong code có thể cùng hiểu một trạng thái.
