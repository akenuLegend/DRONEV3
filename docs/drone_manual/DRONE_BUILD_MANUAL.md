<div class="cover" markdown="1">

# Học và xây dựng drone giữ độ cao, vị trí ngang

**Manual tiếng Việt cho project ESP32 trong workspace `drovev3`**

Thiết kế giữ khoảng hở 0,80–1,00 m và giữ vị trí ngang tương đối trên nền có họa tiết.

Phiên bản sách 1.1 · 02-10-2026

</div>

## Cách dùng sách

Sách dành cho người biết lập trình và muốn hiểu drone từ lực nâng đến tự tinh chỉnh. Học lần đầu theo thứ tự chương; khi đang làm trên bàn thử, dùng lộ trình dưới đây để tìm đúng bài. Mỗi ví dụ đi từ hiện tượng tới phép đo, cách sửa và cách kiểm lại.

| Bạn đang ở bước nào? | Đọc và làm | Kết quả cần có trước bước sau |
|---|---|---|
| Học từ đầu | Chương 1–3 | Hiểu lực, trục, sai số, P/I/D, độ trễ và giới hạn lệnh |
| Lắp phần cứng, chưa chạy motor | Chương 4–7 | Xác nhận nguồn/chân/trục, đọc được dữ liệu có thời gian và đơn vị đúng |
| Kiểm thuật toán và motor | Chương 8–9 | Ước lượng đúng; dấu mixer, dừng motor và vòng tư thế đã kiểm |
| Giữ độ cao rồi vị trí ngang | Chương 10–11 | Đo mô hình lực nâng, kiểm độ trễ, hãm vận tốc rồi mới giữ vị trí |
| Tinh chỉnh một lần thử | Chương 12 | Log trước/sau cùng điều kiện, một thay đổi, kết luận giữ hay hoàn tác |
| Gặp hiện tượng bất thường | Chương 13 | Chọn phép đo phân biệt nguyên nhân và quay lại đúng bước |

**Cách đọc số liệu:** “đã xác minh” là có bằng chứng từ source/tài liệu hoặc phép kiểm được ghi; “đề xuất” là phương án thiết kế; “cần đo” là thông số chưa có trên drone thật. Đồ thị và số mang nhãn **minh họa** dùng để học cách tính và ra quyết định; hãy thay bằng phép đo của bạn trước khi dùng cho phần cứng.

**Cách làm mỗi buổi thử:** ghi cấu hình ban đầu và điều kiện dừng; thực hiện bài theo thứ tự; giữ log gốc; so với dự đoán; chỉ giữ thay đổi khi kiểm lại đạt. Tháo cánh trong các bài không cần lực đẩy. Bài có lực đẩy cần gá thử/vùng thử và cách ngắt đã được kiểm theo hướng dẫn riêng.

`examples/` chứa mã học tập chạy trên máy tính và công cụ phân tích. Firmware theo thiết kế cần được triển khai, kiểm trên board và nghiệm thu theo các bước của sách. `AUDIT.md` lưu bằng chứng hệ thống cũ; `DESIGN.md` v1.0 thống nhất thuật toán, trục và đơn vị của bản sách này.

<div class="print-hint">Bản HTML có thể đọc trực tiếp hoặc in A4. Bản PDF được tạo từ cùng nguồn Markdown; hình và liên kết đều dùng tài nguyên trong thư mục sách.</div>

## Mục lục

[TOC]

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

![Hệ thống điều khiển đề xuất](figures/01_system.svg)

*Hình 1.1. Toàn hệ thống đề xuất v1.0. Mũi tên từ chuyển động trở về cảm biến tạo vòng phản hồi. Người học cần phân biệt đường điều khiển, đường lệnh vận hành và nguồn điện; một đường tốt không sửa được lỗi của đường khác.*

**Thực hành 1.1 — phân loại một trạng thái.** Đầu vào: giấy, máy tính tay; chưa cần cấp điện drone.

1. Viết ba trạng thái: phẳng nhưng rơi; đúng cao độ nhưng trôi; đúng điểm nhưng rung góc.
2. Với mỗi trạng thái, ghi vòng nào cần dữ liệu phản hồi để sửa nó.
3. Giả sử drone trôi 0,15 m/s trong 3 s; tính quãng đường khi không tạo lực hãm.
4. Ghi vì sao chỉ đặt roll/pitch bằng 0 không đủ để quay về điểm ban đầu.

Kết quả mong đợi: lần lượt là vòng đứng, vòng ngang và vòng tư thế; quãng đường gần 0,45 m. Dấu hiệu hiểu sai là trả lời “tăng mọi PID” mà chưa biết vòng nào quan sát được sai số. Điều kiện dừng: không dùng phép tính trên để chạy motor; bài chỉ kiểm tra mô hình tư duy.

## 1.2. Drone này có gì trong source thật?

Repo có hai firmware quan trọng. `main/drone_espnow_final/drone_espnow_final.ino` đọc cụm cảm biến quán tính (inertial measurement unit, IMU), ước lượng tư thế và điều khiển chênh lệch motor. Xung có độ rộng thay đổi (pulse-width modulation, PWM) tới bộ điều khiển tốc độ động cơ (electronic speed controller, ESC). Lực đẩy chung chạy theo diễn tiến đặt trước; không có driver MTF/BMP/GPS để phản hồi cao độ/x/y. Vì thế main có **vòng kín tư thế, hở vòng lực đẩy chung**; mô tả “giúp cất cánh” chưa được xác nhận bằng phép đo bay độc lập.

`drone_alt_hold_1m/drone_alt_hold_1m.ino` thêm MTF đo khoảng cách/chuyển động quang học (optical flow), BMP3xx đo áp suất và các vòng đứng/ngang. Ý tưởng chia vòng hữu ích, nhưng audit tìm được các lỗi phải sửa trước khi đổi PID. Năm nhóm dưới đây dẫn tới nội dung sẽ học; bằng chứng source từng lỗi nằm trong [AUDIT §4](AUDIT.md).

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

**Thực hành 1.2 — đọc lỗi logic.** Đầu vào: [AUDIT.md](AUDIT.md), giấy; nguồn motor ngắt.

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

Nguồn nền cho chương này là [thiết kế v1.0](DESIGN.md) §1, §8, §10 và [audit tổng hợp](AUDIT.md) §3–6. Chương tiếp theo biến các khái niệm “nghiêng”, “lực”, “mốc” thành các đại lượng có dấu và đơn vị để module trong code có thể cùng hiểu một trạng thái.


# Chương 2. Lực, hệ trục và chuyển động mà code phải biểu diễn

Trong code, hai số `pitch=5` có thể mang hai ý nghĩa đối nghịch nếu một module coi dương là mũi lên, module kia coi dương là mũi xuống. Một số `height=0.9` cũng chưa có nghĩa khi chưa biết nó đo từ cảm biến, trọng tâm hay đáy. Chương này lập một ngôn ngữ vật lý duy nhất cho cả hệ thống. Khi chưa thống nhất ngôn ngữ ấy, không nên tuning bộ điều khiển.

## 2.1. Lực đẩy, trọng lực và trọng tâm

Trọng tâm (center of gravity, CG) là điểm mà ta có thể đặt lực trọng trường tổng hợp của vật. Hệ tọa độ gắn với thân (body frame) trong sách có gốc tại CG. Về chuyển động tịnh tiến, các lực cộng lại quyết định gia tốc CG; về chuyển động quay, khoảng cách từ lực tới CG quyết định moment lực (torque).

```text
m * a_W = R_WB * [0, 0, sum(F_i)] + [0, 0, −m*g] + F_other_W
```

`m` [kg]; `a_W` là gia tốc CG trong hệ trục W [m/s²]; `F_i` là lực motor thứ i [N], hướng `+z_B`; `R_WB` là ma trận body→world vô thứ nguyên; `g≈9,81 m/s²`; `F_other_W` là lực cản/gió/tương tác khác [N]. Công thức coi lực motor cùng song song z body và bỏ qua độ mềm khung khi mô hình hóa hướng lực. Hover đứng yên đòi hỏi tổng lực gần bằng trọng lực và moment tổng gần 0. “Bằng” ở đây là giá trị lực thật, không phải bốn xung PWM bằng một số nào đó.

**Ví dụ minh họa:** vật 0,60 kg, khung phẳng cần tổng lực xấp xỉ 5,886 N; nếu chia đều thì mỗi motor 1,4715 N. Khung nghiêng 10° chỉ còn `cos(10°)=0,9848` thành phần đứng, nên cùng lực sẽ thiếu đứng. Muốn giữ cao mà bỏ qua lực cản, tổng lực cần `5,886/0,9848≈5,977 N`. Đây là tăng lực, không phải tăng toàn bộ xung PWM thêm 1,54%; PWM→lực đẩy cần đo.

![Lực đứng và lực ngang khi nghiêng](figures/02_forces_tilt.svg)

*Hình 2.1. Nhìn bên: nghiêng hướng lực đẩy về trước, đồng thời giảm phần lực đứng. Muốn giữ cao phải tăng tổng lực trong khả năng motor. Hình minh họa, không theo tỉ lệ; không suy phần trăm PWM từ phần trăm lực.*

Moment của một lực bằng tích có hướng (cross product): `tau = r × F`. `r` [m] đo từ CG tới nơi lực tác dụng; `tau` [N·m]. Với motor ở `(x_i,y_i,0)` và lực `(0,0,F_i)`:

```text
tau_x_i = y_i * F_i
tau_y_i = −x_i * F_i
```

Nếu arm trái có `y_i>0`, tăng lực đó tạo moment roll dương: bên phải xuống. Motor trước có `x_i>0`, tăng lực tạo pitch âm: mũi lên. Đây là cách suy mixer từ hình học, không phải thuộc lòng một danh sách dấu.

Động lực quay tổng quát là `J*d(omega)/dt + omega × (J*omega) = tau`, với `J` là tensor quán tính [kg·m²], `omega=[p,q,r]` [rad/s]. Gần đứng yên, nếu một trục ít ghép với trục khác, có thể hiểu `angular_acceleration≈tau/J_axis`. **Ví dụ minh họa:** moment 0,020 N·m trên trục có quán tính 0,010 kg·m² tạo khoảng 2 rad/s². Không thể suy đáp ứng góc thật của drone từ ví dụ nếu chưa biết khối lượng và phân bố khối lượng.

CG lệch làm bốn lực bằng nhau vẫn có moment. **Ví dụ minh họa:** tâm lực đẩy nằm trước CG 0,010 m, tổng lực 5,886 N thì moment pitch là `−0,010*5,886=−0,05886 N·m`. PID có thể dùng chênh lệch motor để cân, nhưng mất dự trữ điều khiển (headroom) và cần tích phân lâu dài. Với drone này, thiết kế cơ sở cân cơ khí trước; lệnh lệch cố định (trim) và thành phần bù biết trước (feedforward) của moment đều bằng 0. Không lấy một trim cũ để che pin đặt lệch.

**Thực hành 2.1 — tìm CG và ghi hình học.** Đầu vào: airframe chưa gắn cánh, cân khối lượng, thước, điểm đỡ/giá cân phù hợp, nguồn pin ngắt.

1. Gắn các thành phần ở vị trí dự kiến, gồm pin đúng khối lượng và dây; không cấp điện.
2. Cân toàn hệ thống, ghi khối lượng và độ chia cân.
3. Cân bằng khung trên giá đỡ theo hai hướng để tìm vị trí CG chiếu lên khung; giữ chắc để không rơi.
4. Dời pin gần tâm cần thiết rồi đo lại; đánh dấu CG và mũi.
5. Đo tọa độ tâm từng rotor so với CG và các lever arm cảm biến/đáy. Ghi mét, dấu theo FLU ở mục sau.

Mong đợi: CG gần tâm rotor, đo được arm mà không phải giả định khung đối xứng. Fail nếu chỉ cân khung trống hoặc quên pin/dây. Dừng nếu giá đỡ không giữ chắc hoặc có nguy cơ rơi; không dùng motor quay để “thử cân bằng”. Chương 4 dùng số đo này để đánh giá cơ khí và lực đẩy dự trữ.

## 2.2. Hệ FLU thuận tay phải và các dấu góc

Body B dùng quy ước FLU (Forward–Left–Up): **x về trước, y sang trái, z lên**. Hệ trục W cũng có z lên, nhưng x/y cố định theo hướng mũi/trái tại ARM. Drone quay trong phòng thì B quay theo drone; W giữ nguyên. Gốc B ở CG; origin x/y W là điểm lưu tại ARM theo điều kiện chương 1.

Hệ thuận tay phải (right-handed frame) có `x × y = z`. Xoay dương tuân quy tắc bàn tay phải quanh trục dương. Với quy ước này, roll dương `phi` làm phải xuống; pitch dương `theta` làm mũi xuống; yaw dương `psi` quay CCW nhìn từ trên, mũi sang trái. Góc dùng radian [rad] nội bộ; đổi độ tại UI/plot: `rad = deg*pi/180`. Ví dụ 5° bằng khoảng 0,08727 rad. Tốc độ body p/q/r dùng rad/s, không deg/s.

![Hệ trục và motor](figures/02_axes_rotors.svg)

*Hình 2.2. Nhìn từ trên: +x đỏ hướng mũi, +y xanh lá hướng trái, +z xanh dương ra khỏi trang. Ánh xạ motor theo hợp đồng thiết kế/source, cần xác nhận từng GPIO và chiều rotor thật. CW/CCW của rotor được nhìn từ trên; phản lực yaw tác dụng lên khung có chiều ngược rotor.*

Roll/pitch/yaw là các góc Euler dùng để diễn giải tư thế, còn p/q/r là các thành phần vận tốc quay trong B. Khi roll/pitch nhỏ, các rate gần bằng đạo hàm góc. Ở góc lớn, p không chỉ đơn giản là `d(phi)/dt`; thứ tự quay và ghép trục có vai trò. Thiết kế dùng quaternion cho attitude/lịch sử trạng thái và dùng bộ điều khiển góc gần phẳng trong miền hoạt động nhỏ, không ghép một bộ điều khiển Euler gần phẳng với tuyên bố bay acrobatic.

Motor clockwise nhìn từ trên có động lượng quay hướng xuống; moment phản lực lên khung hướng lên, tạo yaw CCW dương. Muốn yaw dương, theo mô hình thiết kế cơ sở tăng cặp CW M1/M3 và giảm cặp CCW M2/M4. Thrust direction vẫn phải là lên: lắp đúng cánh với đúng chiều motor. Một motor quay đúng CW nhưng cánh lắp ngược không bảo đảm lực đúng.

**Thực hành 2.2 — kiểm trục trên giá thử.** Đầu vào: khung không cánh, giá thử cố định (fixture), marker trục, thước góc, logger/monitor IMU sau khi chương 6–7 đã build; motor bị vô hiệu hóa.

1. Đặt fixture trên bệ đã kiểm level bằng thước; đánh dấu x trước/y trái/z lên trên khung.
2. Hạ bên phải một góc nhỏ: roll phải tăng dương. Đưa về phẳng và chờ ổn định.
3. Hạ mũi: pitch phải tăng dương. Đưa về phẳng.
4. Nhìn từ trên, quay mũi sang trái: yaw/rate z phải tăng dương.
5. Kiểm cả góc và rate; log raw sensor cùng body rate đã hiệu chuẩn để truy ra ánh xạ.

Mong đợi: dấu đúng ở cả ba phép quay, zero không tự đổi sau từng phép. Fail nếu góc đúng nhưng rate ngược, hoặc chỉ một đường AHRS đúng còn PID input sai. Dừng và sửa mounting/ánh xạ khi bất kỳ dấu nào sai; không đảo dấu mixer hoặc gyro tùy ý để làm một đồ thị trông thuận mắt.

## 2.3. Ma trận quay làm gì?

Một vector vật lý không đổi khi ta đổi cách gọi trục; chỉ các thành phần số đổi. Ma trận quay (rotation matrix) mô tả phép đổi ấy. Sách dùng:

```text
v_W = R_WB * v_B
R_WB = Rz(psi) * Ry(theta) * Rx(phi)

Rx(phi)   = [[1,0,0], [0,cos(phi),−sin(phi)], [0,sin(phi),cos(phi)]]
Ry(theta) = [[cos(theta),0,sin(theta)], [0,1,0], [−sin(theta),0,cos(theta)]]
Rz(psi)   = [[cos(psi),−sin(psi),0], [sin(psi),cos(psi),0], [0,0,1]]
v_B = transpose(R_WB) * v_W
```

Mỗi ma trận vô thứ nguyên, nhận góc rad; vector giữ đơn vị của nó. Nhân bên phải thực hiện trước. Phép quay thuần (proper rotation) thỏa `R^T*R=I` và `det(R)=+1`; nó giữ độ dài và tính thuận tay. Ma trận lật một trục đơn lẻ có determinant −1 là phép phản xạ, không phải mô tả một cảm biến được xoay cứng trong không gian.

**Ví dụ minh họa:** tại ARM, W x hướng mũi ban đầu. Sau đó drone yaw +90°; vector body tiến trước `v_B=(1,0,0) m/s` thành `v_W=(0,+1,0) m/s`, tức đi về trái của mốc ban đầu. Nếu ánh xạ “trái” thành “phải” ở một module nhưng giữ matrix cũ, kết quả sẽ đổi nghĩa.

Với mounting có **chip +Y về mũi, chip +X sang phải và chip +Z lên**, thiết kế chốt:

```text
R_BS = [[0,1,0], [−1,0,0], [0,0,1]]
a_B = R_BS * calibrated_a_S
omega_B = R_BS * (gyro_S − bias_S)
p_B = gyroY_S; q_B = −gyroX_S; r_B = gyroZ_S
```

`S` là chip sensor; B là body. Đây là trường hợp có điều kiện, không bằng chứng sensor thật đã lắp hướng đó. Áp cùng phép quay thuần cho accel và gyro đã hiệu chuẩn. Optical flow có ánh xạ có dấu riêng vì dịch chuyển ảnh có thể trái hướng thân.

Scalar adapter legacy chỉ để hiểu dữ liệu cũ: `roll_new=roll_old`, `pitch_new=−pitch_old`, `yaw_new=yaw_old`, `v_left_new=−v_right_old` nếu các định nghĩa legacy đúng như audit. Adapter này **không** là phép quay dữ liệu thô `diag(1,−1,1)`. Không đổi riêng một dấu scalar của dữ liệu IMU thô rồi gọi nó là mounting matrix.

Mã giả dưới đây cho thấy nơi đổi đơn vị/ánh xạ; nó không chứa thuật toán attitude hoàn chỉnh:

```text
gyro_S_rad_s = raw_to_deg_s(raw_gyro) * (pi/180)
accel_S_m_s2 = raw_to_g(raw_accel) * g
omega_B = R_BS * (gyro_S_rad_s − bias_S_rad_s)
a_B = R_BS * accel_calibrate(accel_S_m_s2)
publish(sample_time, omega_B, a_B)
```

Tất cả module tư thế, rate PID và bù flow nhận cùng `omega_B`. Đổi deg→rad nhiều lần hoặc dùng bias riêng ở nhiều module dễ tạo sai số hệ số 57,3 hay độ trôi chậm.

**Thực hành 2.3 — kiểm matrix bằng số.** Đầu vào: Python/máy tính tay, chưa cấp điện.

1. Nhân `R_BS` với chip vector `(0,1,0)`; kết quả phải là body `(1,0,0)`.
2. Nhân với `(1,0,0)`; kết quả phải là `(0,−1,0)`.
3. Kiểm các cột có norm 1, trực giao và cột 1 cross cột 2 bằng cột 3.
4. Nhân `Rz(+pi/2)` với `(1,0,0)`; kiểm kết quả `(0,1,0)`.
5. Thử `diag(1,−1,1)` và so determinant: giải thích vì sao nó không thay thế được `R_BS`.

Mong đợi: matrix giữ norm và thuận tay. Fail nếu yaw +90° body trước thành world phải. Dừng việc nối bộ điều khiển khi toán giá thử chưa qua; bài này không cần đầu ra motor.

## 2.4. Gia tốc kế không trả thẳng gia tốc thế giới

Gia tốc kế đo lực riêng (specific force): gia tốc không do trọng trường trong hệ cảm biến. Với quy ước sách, đứng yên phẳng đọc gần `(0,0,+g)` trong body. Nếu thả rơi lý tưởng, nó đọc gần 0 dù vật đang gia tốc xuống do trọng trường. Vì vậy lấy `accel_z` tích phân thẳng thành tốc độ sẽ sai ngay cả trên bàn.

```text
f_B = specific force đã calibration [m/s²]
a_W = R_WB*f_B + [0,0,−g]
```

Quan hệ bỏ qua bias/scale/rung và cần tư thế cùng thời điểm phép đo. Đứng yên nghiêng có `f_B = R_WB^T*[0,0,g]`. Với góc nhỏ: `f_x≈−g*theta`, `f_y≈+g*phi`. Đây là **phép chiếu trọng lực trong phép đo tĩnh**, khác quan hệ gia tốc do hướng lực đẩy: `a_forward≈+g*theta`, `a_left≈−g*phi` gần hover và góc nhỏ.

**Ví dụ minh họa:** pitch +5° mũi xuống, vật được giữ đứng yên bằng tay/giá thử thì `f_x≈−9,81*0,08727=−0,856 m/s²`. Trong bay gần hover, pitch cùng chiều làm lực đẩy có thành phần trước khoảng `+0,856 m/s²`. Không được thấy accel x âm trên bàn rồi đảo bộ điều khiển ngang; đó là hai tình huống vật lý khác nhau.

Sai tư thế 1° có thể làm phép chiếu trọng lực sai gần `g*sin(1°)≈0,171 m/s²`. Tích phân 5 s cho sai số vận tốc gần 0,86 m/s và vị trí gần 2,14 m nếu lỗi gần không đổi. Đây là lý do thiết kế cơ sở không tuyên bố giải quyết x/y chỉ bằng tích phân gia tốc hai lần. Chương 8 ưu tiên flow đã kiểm chuyển động quay và range cho hover nhỏ.

**Thực hành 2.4 — kiểm specific force.** Đầu vào: logger accel SI, giá thử không cánh, motor vô hiệu, đã qua hiệu chuẩn sáu mặt.

1. Ghi accel khi phẳng đứng yên: z gần +g, x/y gần 0 theo nhiễu đã đo.
2. Hạ mũi góc nhỏ biết trước; kiểm x chuyển âm, không gọi số đó là gia tốc drone đi lùi.
3. Dùng attitude cùng dấu thời gian chuyển `f_B` sang W và trừ gravity; trung bình `a_W` phải gần 0 khi giá thử vẫn đứng yên.
4. So raw và giá trị SI đã đổi ở từng mặt; ghi sai số/độ lệch thay vì chỉ nhìn số làm tròn.

Fail nếu magnitude lệch lớn, một mặt đảo dấu hoặc conversion để lại gần 1g khi phẳng. Dừng hiệu chuẩn và sửa unit/matrix trước khi thêm tích phân; không thử thả rơi thiết bị để làm bài.

## 2.5. Ba mốc cao và lever arm

MTF range là chiều dài dọc tia tới bề mặt. Trên sàn phẳng ngang, sensor hướng theo `−z_B`, `ct=R_WB[2,2]=cos(phi)*cos(theta)`:

```text
h_sensor = range_m * ct
z_CG_measure = h_sensor − e_z^T * R_WB * r_sensor_B
h_bottom = z_CG + e_z^T * R_WB * r_bottom_B
vz_bottom = vz_CG + e_z^T * R_WB * (omega_B cross r_bottom_B)
```

`e_z=(0,0,1)`; range/h/z [m]; `r_sensor_B` là optical origin−CG [m], `r_bottom_B` là điểm đáy−CG [m]. `vz` [m/s]. Lever arm là vector offset từ mốc này tới mốc khác. Observer lưu z/vz tại CG; hiển thị và sai số độ cao dùng đáy. Không đổi định nghĩa giữa hai vòng.

Nếu optical origin cao hơn điểm đáy đúng dọc body z một khoảng `d_sb` [m], quan hệ gọn là `h_bottom=(range−d_sb)*ct`. **Ví dụ minh họa:** range 1,04 m, `d_sb=0,08 m`, khung phẳng cho đáy 0,96 m. Nghiêng roll 5° và pitch 5° cho `ct≈0,9924`, đáy gần 0,953 m. Số `d_sb=0,08` chỉ minh họa; phải đo trên airframe. Beam gặp chân đáp hay sàn nghiêng làm mô hình này không còn đúng.

![Các mốc cao](figures/02_height_datums.svg)

*Hình 2.3. Range, h_sensor, z_CG và h_bottom dùng những điểm khác nhau. Hình không theo tỉ lệ; điểm chuẩn đáy chưa chắc chạm sàn cùng chân đáp. Người học cần đo cả h_bottom_ground và các offset thay vì tự trừ một giá trị 12 cm từ tài liệu cũ.*

Khi quay, một điểm lệch CG có vận tốc `omega × r`. Nếu sensor nằm trước CG 0,05 m và yaw rate 1 rad/s, điểm đó có thành phần vận tốc trái 0,05 m/s dù CG không tịnh tiến. Chương 7–8 dùng lever arm cùng dấu thời gian để quy velocity sensor về CG; đây là hiệu ứng hình học riêng, ngoài chuyển động ảnh do camera quay.

**Thực hành 2.5 — kiểm mốc cao bằng thước.** Đầu vào: thước/thước cặp, giá thử nhiều height/góc, logger range và attitude; không cánh, motor không chạy.

1. Đánh dấu điểm chuẩn đáy; đo `r_sensor_B`, `r_bottom_B`, `d_sb` nếu hai điểm cùng trục z.
2. Đặt trên sàn chuẩn, đo `h_bottom_ground` thật. Không mặc định bằng 0.
3. Nâng giá thử tới ít nhất ba khoảng hở đáy đo bằng thước; ghi raw range, góc và độ cao đã đổi.
4. Giữ mỗi height, nghiêng nhỏ quanh roll/pitch trong miền hoạt động; dùng công thức và so thước.
5. Kiểm tia không gặp chân đáp/dây và ghi sai số theo height/góc, chưa dùng kết quả đã lọc để che outlier thô.

Mong đợi: h_bottom đã đổi khớp thước trong dung sai đã đo. Fail nếu offset thay đổi giữa các height, dấu tilt correction sai hoặc range đang nhìn vật khác. Dừng và sửa hình học, mounting và gates trước ARM tự động. Sàn không ngang cần mô hình khác, không thuộc thiết kế cơ sở v1.0.

## 2.6. Tích phân là cộng chuyển động, cùng lúc cũng cộng sai số

Vận tốc là tốc độ thay đổi vị trí; gia tốc là tốc độ thay đổi vận tốc. Trong dữ liệu rời rạc, tích phân là cộng diện tích dưới đồ thị. Ước lượng dịch chuyển bằng cách cộng vận tốc theo thời gian gọi là odometry. Với các mẫu vận tốc hợp lệ liên tiếp, quy tắc hình thang (trapezoidal integration) dùng:

```text
p_next = p + 0.5*(v_prev + v_new)*dt_flow
```

`p` [m], v [m/s], `dt_flow` [s] lấy từ thời điểm mẫu của hai mẫu, không từ một timer điều khiển bất kỳ. Giả định interval không có khoảng mất mẫu quá lớn và hai velocity đã cùng hệ trục/mốc CG. **Ví dụ minh họa:** v trước 0,10, v mới 0,14 m/s, dt 0,01 s thì tăng vị trí 0,0012 m. Với dt thật 0,015 s, vẫn dùng 0,010 sẽ thiếu 1/3 chuyển động.

Một mẫu flow 100 Hz có thể được điều khiển 250 Hz đọc nhiều lần. Đọc lặp không tạo phép đo mới. Thiết kế tích phân theo sự kiện mẫu mới; interval quá lớn đánh dấu phần dịch chuyển chưa quan sát và không tự “nối đường thẳng” không giới hạn. Đóng băng estimate trong dropout chỉ giữ con số cũ; không chứng minh drone đã đứng yên. Clamp position về một bán kính cũng không tạo geofence đo độc lập.

Nhiễu ngẫu nhiên khác bias hệ thống. Nhiễu có trung bình gần 0 có thể giảm khi lọc/lấy trung bình với chi phí độ trễ; độ lệch nhỏ nhưng cùng hướng tích lũy thành độ trôi. **Ví dụ minh họa:** hệ số velocity lớn hơn thật 5%, quãng đường thật 1 m thành 1,05 m; đi-về có thể triệt một phần lỗi trong đường đối xứng, nhưng một bài đứng im 30 s lại bị độ lệch/yaw chi phối. Mỗi dạng cần một phép thử riêng: đứng yên, tịnh tiến dài, đi-về, quay tại chỗ và dropout.

**Thực hành 2.6 — tính odometry trên giấy.** Đầu vào: bảng mẫu `(t_ms,vx_m_s)` là `(0,0.10)`, `(10,0.14)`, `(20,0.10)`, `(320,0.10)`; giới hạn khoảng mất mẫu để tích phân giả định 30 ms để học.

1. Đổi ms→s, tính increment hai interval đầu bằng hình thang.
2. Cộng với p0=0; kết quả ở 20 ms phải là 0,0024 m.
3. Nhận diện khoảng mất mẫu 300 ms; không dùng mẫu cuối như chứng cứ biết quãng đường khoảng mất mẫu.
4. Ghi `xy_estimate_ok=false` và một event mất quan sát; bàn luận vì sao vẫn giữ số p cũ chỉ là phục vụ chẩn đoán.

Fail nếu dùng dt điều khiển 4 ms cho mọi mẫu flow hoặc cộng 0,03 m qua khoảng mất mẫu rồi gọi đó là phép đo. Dừng bài ở tính/phát lại; giới hạn 30 ms là số giả định của bài, không thay hồ sơ cấu hình flight.

## 2.7. Tự kiểm tra và đáp án

1. Motor trước tăng lực tạo pitch dấu nào? **Đáp án:** âm, vì `tau_y=−xF`; mũi lên. Mixer v1.0 phải giữ dấu này.
2. `Rz(+90°)*(1,0,0)` cho gì? **Đáp án:** `(0,1,0)`, sang trái W tại ARM.
3. Đứng yên mũi xuống, accel body x âm có chứng minh drone đang đi lùi? **Đáp án:** không; đó có thể là gravity projection của specific force.
4. Lỗi accel không đổi 0,02 m/s² sau 10 s tạo lỗi vị trí bao nhiêu nếu tích phân hai lần từ zero? **Đáp án:** `0.5*0,02*10²=1 m`, theo mô hình lỗi hằng.
5. Range 0,98 m, optical origin cao hơn điểm đáy 0,06 m, phẳng. h_bottom bao nhiêu? **Đáp án:** 0,92 m; không phải 0,98 m và chưa phải z_CG.
6. Vì sao không đổi riêng dấu gyro để khớp một mixer? **Đáp án:** gyro phải biểu diễn chuyển động thật trong cùng hệ body frame thuận tay với accel/attitude/flow. Mixer được suy từ lực/moment và wiring; chữa một đường bằng dấu tùy ý làm các đường khác sai.

Nguồn hợp đồng toán là [DESIGN.md](DESIGN.md) §3–6; điều kiện mounting và lỗi legacy được đối chiếu trong [AUDIT_HARDWARE.md](working/AUDIT_HARDWARE.md) §4–7. Các công thức trên là mô hình thiết kế cơ sở trong miền hoạt động nhỏ, chưa thay thế đo airframe, nhiễu, độ trễ và lực đẩy.


# Chương 3. Phản hồi, PID và giới hạn của lệnh điều khiển

Hở vòng gửi lệnh dự tính; vòng kín đo kết quả rồi sửa lệnh. Khi pin, tải hoặc gió thay đổi, phản hồi giúp giảm sai lệch. Nhưng phản hồi sai dấu hoặc quá trễ có thể làm chuyển động tệ hơn. Học cơ chế trước khi đổi hệ số điều khiển (gain).

## 3.1. Sai số và phản hồi âm

Giá trị đặt (setpoint) là mục tiêu; phép đo là giá trị đo/ước lượng. Chọn:

```text
e = x_sp − x
u_P = Kp*e
```

Phản hồi âm nghĩa là lệnh làm sai số giảm; không có nghĩa Kp phải âm. `e` cùng đơn vị x, `u` cùng đơn vị đầu ra, `Kp` có đơn vị u/x. **Ví dụ:** height mục tiêu 0,90 m, đo 0,82 m, `K_pos_z=1,5 1/s` cho vận tốc lên 0,12 m/s. Đầu ra chưa phải PWM. Đổi error thành `height−setpoint` sẽ yêu cầu đi xuống khi đang thấp.

**Thực hành 3.1 — kiểm chiều sửa.** Đầu vào: giấy/phát lại bộ điều khiển, motor vô hiệu.

1. Height thấp/cao hơn target 0,05 m: velocity yêu cầu phải lên/xuống.
2. Drone trước origin 0,10 m: velocity yêu cầu phải về sau.
3. Đang trôi trước nhưng `v_sp=0`: gia tốc về sau, pitch âm/mũi lên gần phẳng.
4. Roll đo lớn hơn giá trị đặt: rate giá trị đặt âm.

Đạt khi lệnh có xu hướng giảm error. Sai nếu dùng hệ số âm hoặc đảo gyro để che ánh xạ. Dừng tích hợp khi dấu chưa đúng; sửa trục/đơn vị trước tuning.

## 3.2. P, I và D qua trực giác và một tick

**P** sửa theo sai số hiện tại. P lớn thường phản ứng nhanh hơn, nhưng cũng dễ vọt/rung khi hệ có trễ. Nếu cần lệnh bền vững chống tải lệch, P có thể phải giữ một sai số khác 0 để tạo lệnh đó.

**I** cộng sai số theo thời gian, tạo phần lệnh bền vững kể cả khi P giảm. Khi motor không làm theo được mà I vẫn cộng, I “ghi nợ” demand lớn; lúc giới hạn hết, drone có thể vượt mục tiêu. **D** chống thay đổi phép đo nhanh, giúp hãm dao động nhưng khuếch đại nhiễu. Nó cần dt và lọc đúng.

Rate PID lưu **đóng góp I vào lệnh**:

```text
e_rate = omega_sp − omega
d_measure = LPF((omega − omega_prev)/dt_rate)
u_raw = Kp*e_rate + I_u − Kd*d_measure
I_u_next = I_u + Ki*e_rate*dt_rate    (chưa có anti-windup)
```

`omega` [rad/s], dt [s], `u_raw/I_u` [µs] là lệnh moment thay thế, chưa phải moment [N·m]. Kp [µs/(rad/s)], Ki [µs/rad], Kd [µs/(rad/s²)]. D trên phép đo tránh xung D do bước giá trị đặt (derivative kick); nhiễu phép đo vẫn tạo xung D.

**Ví dụ minh họa:** sp=0,20, đo=0,10 rad/s; Kp=100, Ki=20, Kd=5 theo đơn vị trên; I=3 µs, đạo hàm đã lọc 0,40 rad/s². P=10 µs, D=−2 µs, tổng=11 µs. dt=0,004 s cho I tăng 0,008 µs. Đây là phép tính học, chưa là hệ số bay.

Đổi input deg/s→rad/s phải đổi hệ số: `Kp_rad=Kp_deg*180/pi`. Ví dụ 1 µs/(deg/s) tương đương 57,30 µs/(rad/s). Ki/Kd cũng đổi theo định nghĩa input/time. Bộ tích lũy legacy `∫error dt` và I contribution không cùng đại lượng (§13.3).

Vòng vận tốc dùng PI với I [m/s²]:

```text
e_v = v_sp − v_measure
a_raw = K_vp*e_v + I_a + a_feedforward
I_a_next = I_a + K_vi*e_v*dt_outer
```

v [m/s], a [m/s²], K_vp [1/s], K_vi [1/s²]. Vòng vị trí chỉ P trong thiết kế cơ sở. Feedforward là phần bù từ quỹ đạo đã giới hạn, không đạo hàm vị trí nhiễu tùy ý.

**Thực hành 3.2 — kiểm tick PID.** Đầu vào: số trên/máy tính tay, không nối ESC.

1. Tính P/I/D và ghi đơn vị: tổng 11 µs, I tăng 0,008 µs.
2. Đổi giá trị đặt nhưng giữ phép đo: P đổi, D phép đo không tự đổi.
3. Measurement tăng 0,004 rad/s trong 4 ms: đạo hàm chưa lọc 1 rad/s². Trong 8 ms: 0,5 rad/s²; error không đổi thì I increment gấp đôi.

Sai nếu I bị nhân Ki hai lần hoặc ms bị dùng như s. Dừng chỉnh hệ số khi đơn vị chưa khớp; kiểm tính toán chưa thay thử đáp ứng.

## 3.3. dt thật và mẫu mới

250 Hz danh định có period 4 ms; 100 Hz có 10 ms. Lịch chạy có dao động thời gian (jitter), driver có thể chờ và chip có thể trả mẫu cũ. Đếm lần gọi hàm chưa chứng minh số phép đo độc lập.

PID dùng dt bộ điều khiển; bộ lọc dùng dt mẫu; odometry dùng thời gian giữa hai flow mẫu mới. Một interval chỉ có một nơi sở hữu tích phân. Không chạy bù nhiều PID bằng cùng mẫu rồi coi là vòng kín nhanh hơn.

**Ví dụ:** chênh rate 0,008 rad/s trong 8 ms cho đạo hàm 1 rad/s². Dùng 4 ms sẽ thành 2 rad/s² và I chỉ cộng nửa thời gian thật. Clamp dt không lấy lại chu kỳ đã mất: log dt/age/hạn xử lý, áp chính sách sức khỏe khi ngoài miền hợp lệ.

Ba mốc cần tách: `t_sample` khi phép đo có hiệu lực, `t_receive` khi nhận, `t_publish` khi công bố. Tuổi mẫu `now−t_sample` tính cả dữ liệu tồn trong hàng đợi; publish mới không làm phép đo mới.

**Thực hành 3.3 — trục thời gian.** Đầu vào: mẫu giả đo 1,000 s, nhận 1,006 s, publish 1,020 s; điều khiển 1,024 s.

1. Tính tuổi vật lý 24 ms, tuổi publication 4 ms.
2. Ngưỡng tuổi mẫu minh họa 15 ms: mẫu đã quá cũ. Chưa kết luận 6 ms đầu chỉ là trễ truyền trên dây khi chưa đo độ trễ bên trong sensor.
3. Phát lại mẫu ID ở nhiều tick; bộ lọc/navigation chỉ correction một lần.

Đạt khi dữ liệu cũ vẫn bị phát hiện dù bản chụp trạng thái mới. Sai nếu age=4 ms được nhận. Dừng automatic hold khi ánh xạ thời gian/age chưa đạt; sửa tồn đọng thay vì nới mốc kiểm tra vô hạn.

## 3.4. Lọc giảm nhiễu nhưng thêm trễ

Bộ lọc thông thấp (low-pass filter, LPF) giảm biến thiên nhanh. EMA/PT1 theo mẫu mới:

```text
alpha = 1 − exp(−dt_sample/tau)
y_new = y_old + alpha*(x_new − y_old)
```

x/y cùng đơn vị; tau [s], alpha vô thứ nguyên. Với bước lý tưởng, một PT1 đạt khoảng 63,2% sau tau, 95% sau 3tau. **Ví dụ:** tau=0,10 s, 100 Hz cho alpha≈0,09516. Lên 200 Hz mà giữ alpha sẽ giảm tau hiệu dụng gần một nửa; tính theo dt giữ hành vi lọc gần ổn định.

Hai PT1 giống nhau nối tiếp có đáp ứng `1−(1+t/tau)*exp(−t/tau)`: sau tau chỉ 26,4%, sau 3tau khoảng 80,1%. Đường mượt hơn nhưng có thể vẫn báo chưa tới khi drone đã đi qua target. Độ trễ L tại tần số f gây pha gần `−2*pi*f*L` rad; 30 ms ở 5 Hz là −54°, chưa tính hệ cơ điện/bộ lọc. Do đó đo nhiễu lẫn độ trễ trước tăng hệ số.

Source hold cũ chồng median/EMA/slope/bộ lọc; thiết kế mới dùng các mốc kiểm tra, median3 tùy chọn, bộ quan sát đứng và một LPF flow sau bù. Chọn từ thô nhiễu/rung và độ trễ; D không được nhận thô nhiễu chỉ để giảm độ trễ.

**Thực hành 3.4 — nhìn trade-off.** Đầu vào: host step 0→1, dt=10 ms; hoặc giá thử/thước đồng bộ, không lực motor.

1. Chạy một EMA tau=0,10 s; ghi đầu ra tại 0,10/0,30/0,50 s.
2. Nối hai EMA, so thời gian đạt 90% và độ mượt.
3. Với log thật, so reference và estimate sau đồng bộ; ghi nhiễu thô, độ trễ và cấu hình.

Đạt khi thấy tăng tau/nối bộ lọc chậm hơn. Sai nếu chỉ chọn đường “đẹp” hoặc dùng variance đã lọc để chứng minh thô sạch. Dừng tuning vòng ngoài khi độ trễ chưa biết hoặc vượt ngân sách.

## 3.5. Vòng nối tầng chia yêu cầu khó thành yêu cầu gần motor

Điều khiển nối tầng (cascade): muốn tới điểm thì chọn velocity; muốn đổi velocity thì chọn acceleration; acceleration ngang chọn góc nghiêng; góc chọn rate; rate chọn chênh motor. Vòng đứng chọn acceleration CG rồi lực đẩy chung (collective).

![Cascade và phản hồi output](figures/03_cascade_aw.svg)

*Hình 3.1. Nhánh ngang/tư thế và phản hồi lệnh cuối cho AW. Nhánh đứng dùng height→velocity→az→collective trước cùng bộ phân bổ. Phản hồi lệnh chưa thay phép đo vật lý.*

```text
XY: position P → velocity PI → a_xy → angles → angle P → rate PID
Z: bottom height P → bottom velocity sp → CG velocity PI → az_CG → collective
Motor allocator/output → final inverse → residual / anti-windup
```

**Ví dụ:** ở trước origin 0,10 m, K_pos_xy=1/s cho vx_sp=−0,10 m/s. Đang trôi trước 0,05 m/s, K_vp=2/s, I=0 cho ax=−0,30 m/s². Yaw=0, az=0, gần hover: pitch≈ax/g=−1,75°, mũi lên để hãm. Tổng tilt ban đầu 5° là đề xuất; cap mỗi trục 5° vẫn có thể cho tổng lớn hơn 5°.

Vòng trong phải ổn và theo được lệnh trước khi vòng ngoài tăng mạnh. Nhịp 250 Hz chưa phải băng thông đáp ứng 250 Hz. Quy tắc inner nhanh hơn outer khoảng 3–5 lần chỉ là điểm phân tích ban đầu; đo đáp ứng có sensor/PWM/cơ khí. Trình tự tuning ở chương 12.

**Thực hành 3.5 — theo một yêu cầu.** Đầu vào: ví dụ trên/host phát lại, motor vô hiệu.

1. Tính position→velocity→acceleration→pitch và ghi từng đơn vị.
2. Đổi yaw +90°: quay a_W về hướng mũi hiện tại trước đổi góc, không coi x_W luôn là mũi.
3. Áp cap norm velocity/tổng tilt và giới hạn tốc độ đổi; log yêu cầu/được chấp nhận riêng.
4. Nếu rate không theo được angle step, giảm demand hoặc quay lại vòng trong.

Đạt khi mỗi stage có dấu/giới hạn riêng. Sai nếu nhân mét thẳng ra xung mà không biết model. Dừng tích hợp vòng ngoài khi vòng trong chưa đạt.

## 3.6. Bão hòa và chống tích phân bão hòa

Bão hòa (saturation): lệnh vượt giới hạn motor, tilt, velocity hoặc giới hạn tốc độ đổi. Clamp giữ đầu ra trong dải nhưng error vẫn có thể làm I tăng. Chống tích phân bão hòa (anti-windup, AW) dùng phần dư **lệnh thực hiện được − lệnh yêu cầu** để tháo phần I đó:

```text
I_u_next = clip(I_u + (Ki*e_rate + Kaw*(u_eff − u_raw))*dt_rate, ±Imax_u)
I_a_next = clip(I_a + (K_vi*e_v + K_aw*(a_feedback − a_raw))*dt_outer, ±Imax_a)
```

Kaw/K_aw [1/s]; rate I/u [µs], velocity I/a [m/s²]. Đây là back-calculation. Giới hạn I là bảo vệ thêm; phần dư cho biết thiếu bao nhiêu. **Ví dụ:** u_raw=30, u_eff=12 µs, Ki*e=2 µs/s, Kaw=5/s, dt=4 ms cho I đổi −0,352 µs, dù error còn dương.

AW phải đọc đầu ra **sau** phân bổ/làm tròn/giới hạn tốc độ đổi/pha chuyển tiếp. Pulse phần dư phải đổi bằng mô hình lực đẩy trước đưa vào velocity I. Error I thuộc dt vòng ngoài; phần dư giữa hai nhịp tích theo dt_rate và được nhận một lần. Trên sàn I=0. Chi tiết cuối suy ngược, bù lực và AW nhiều nhịp nằm ở §9.3–9.4; chế độ/dừng ở §9.5–9.6.

**Thực hành 3.6 — phát lại saturation.** Đầu vào: bộ điều khiển/bộ phân bổ host, giới hạn minh họa ghi rõ; không nối motor.

1. Giữ error làm u_raw vượt giới hạn, log I/thô/cuối/suy ngược/phần dư.
2. So chỉ chặn giới hạn I với AW; trả giá trị đặt về 0, so demand còn giữ.
3. Thêm giới hạn tốc độ đổi: AW phải nhận cuối sau giới hạn tốc độ đổi. Kiểm tích phần dư qua 20 ms không bị cộng nhiều lần.
4. Phát lại trên sàn/chạm sàn/KILL: I không tăng trên sàn; chạm sàn từng motor chỉ giảm; KILL bỏ qua giới hạn tốc độ đổi.

Đạt khi I phục hồi phù hợp phần dư và thời gian chỉ cộng một lần. Sai nếu dùng yêu cầu làm hiệu dụng hoặc motor tăng sau chạm sàn. Dừng thử có lực khi các bất biến chưa qua; hệ số bài chưa là cấu hình bay.

## 3.7. Tự kiểm tra và đáp án

1. P height ra velocity: Kp đơn vị gì? **1/s.** P rate ra µs: **µs/(rad/s).**
2. D trên phép đo loại mọi nhiễu? **Không; tránh kick giá trị đặt nhưng nhiễu và dt sai vẫn bị khuếch đại.**
3. Sample vừa publish có thể cũ? **Có; age tính từ thời điểm hiệu dụng của mẫu.**
4. Kp cũ 0,8 µs/(deg/s) sang SI? **45,84 µs/(rad/s), nếu cùng định nghĩa bộ điều khiển.**
5. Cap roll/pitch mỗi trục 5° giữ tổng ≤5°? **Không; phải cap tổng hướng lực đẩy.**
6. Output chạm giới hạn mà I vẫn windup vì sao? **I chưa biết đầu ra không làm theo; dùng phần dư cuối đúng đơn vị.**
7. Outer 50 Hz, inner 250 Hz: velocity I cộng 5 lần dt20 ms? **Không; error integral thuộc outer, phần dư inner dùng dt_rate rồi nhận một lần.**

Nguồn: [DESIGN §6–7, §9](DESIGN.md); legacy đơn vị/bộ lọc/mixer ở [AUDIT §4–5](AUDIT.md).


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

![Ảnh BMP từ repo với nhãn nhận dạng](figures/04_bmp_identification.svg)

*Hình 4.1. Ảnh gốc `main/BMP388.png` có silkscreen BMP390. Phần ghi chú mới nhắc cách phân biệt chip; các dây màu/đánh số đã có trong ảnh gốc không chứng minh pinout cable thật. Đây là ảnh module tham khảo trong repo, không ảnh module trên airframe đã đo.*

BMP388 có chip ID 0x50, BMP390 có 0x60; BMP3XX hỗ trợ nhiều model nên gọi chung trước khi nhận dạng. Sensor đo áp suất; nhiệt/luồng khí/reference làm số đổi. Tên API altitude chưa tạo mốc đáy chính xác.

[BMP388](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf) có VDD 1,65–3,6 V, VDDIO 1,2–3,6 V. [BMP390](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf) có chip ID khác. Đây là giới hạn chip; VIN/regulator/bộ chuyển mức logic phải theo breakout thật, chưa mặc định cấp 5 V.

![Ảnh MTF từ repo với nhãn nhận dạng](figures/04_mtf_identification.svg)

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

![Bố trí linh kiện minh họa](figures/04_layout.svg)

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

Các nhận dạng/điện áp/giới hạn chứng cứ được tổng hợp trong [AUDIT_HARDWARE.md](working/AUDIT_HARDWARE.md) §3–9 và [DESIGN.md](DESIGN.md) §2. Các link hãng trong chương phục vụ đối chiếu chip/variant; thông số board, ESC và pin thật còn phải hoàn tất trước lắp và cấp điện.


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

![Sơ đồ nguồn có điều kiện](figures/05_power.svg)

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

![Sơ đồ tín hiệu](figures/05_signals.svg)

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

Chứng cứ pin/net và các giới hạn schematic gốc nằm trong [AUDIT_HARDWARE.md](working/AUDIT_HARDWARE.md) §3. Contract nguồn/motor/battery của sách theo [DESIGN.md](DESIGN.md) §2, §7, §10. Chương 6 chuyển bộ lắp đã được ghi nhận thành một firmware có toolchain và module contracts kiểm được.


# Chương 6. Công cụ, firmware và thời gian

Phép tính đúng còn phải đến đúng lúc. Chương này dựng phần khung để chương 7–9 có dữ liệu mới, thời gian rõ và đầu ra kiểm được. Triển khai firmware mới trong thư mục riêng, ví dụ `firmware_rebuild/flight_controller/`; giữ source cũ để đối chiếu. Lịch Hz dưới đây là đề xuất cần đo, chưa có benchmark board cho hệ mới.

## 6.1. Toolchain: từ source tới chương trình có thể truy lại

Bộ công cụ build (toolchain) gồm Arduino CLI, compiler/core hỗ trợ board và thư viện. Khác core có thể khác API LEDC/callback ESP-NOW. Môi trường viết sách có CLI `1.5.2-rc.1` nhưng truy cập core packages bị AccessDenied, nên chưa compile ESP32; chi tiết ở [PROGRESS.md](PROGRESS.md).

Trên máy có core cho board, dùng các lệnh sau. Thay `<...>` bằng giá trị thật; nạp chỉ khi tháo cánh và có đường dừng.

```powershell
arduino-cli version
arduino-cli core list
arduino-cli lib list
arduino-cli board list
arduino-cli board details --fqbn <FQBN_BOARD_DA_NHAN_DANG>
arduino-cli compile --fqbn <FQBN_BOARD_DA_NHAN_DANG> --warnings all --output-dir .\build .\firmware_rebuild\flight_controller
arduino-cli upload --fqbn <FQBN_BOARD_DA_NHAN_DANG> --port <COM_PORT> --input-dir .\build .\firmware_rebuild\flight_controller
```

`FQBN` là định danh board đầy đủ; chọn board/options từ `board details`, không dùng ESP32 Dev Module cho C3/S3. Chốt phiên bản core/thư viện rồi compile. Lưu CLI/core/compiler/FQBN/options, thư viện được link, hash source/config/calibration/binary và log build. API core 2.x/3.x cần adapter trong lớp phần cứng, không rải vào estimator.

**Thực hành 6.1 — build có thể truy lại.** Đầu vào: máy phát triển, board nhận dạng được, firmware riêng; chưa nối nguồn lực motor.

1. Chạy các lệnh liệt kê, chọn FQBN/options, compile với warnings và lưu binary/log.
2. Ghi versions/hashes; kiểm warning về kiểu số, packet đóng gói và thời gian.
3. Nạp không cánh: boot/reset ở DISARMED, bốn output về `pulse_stop`; mất link không tự ARM.

Đạt khi build không lỗi và truy được môi trường của binary. Sai nếu đổi core không ghi lại, callback không khớp hoặc boot làm motor chạy. Dừng bằng đầu ngắt nguồn lực nếu xung ngoài dự kiến; sửa backend trước nối cánh.

## 6.2. Chia module theo hợp đồng dữ liệu

Driver trả “đo gì, khi nào, hợp lệ không”; estimator trả trạng thái; controller trả lệnh; allocator trả lệnh từng motor. Tách trách nhiệm giúp tìm tầng đầu tiên sai.

| Module | Đầu vào → đầu ra | Quy tắc |
|---|---|---|
| `board_config/manifest` | cấu hình → cấu hình được kiểm | danh tính/đơn vị/hash; chưa đo thì chặn ARM |
| `imu_driver` | I2C/DRDY → `ImuSample` | đọc burst; timeout/ID; thời điểm thu mẫu |
| `mtf_driver` | UART → `RangeFlowSample` | sum8; range/flow cùng khung tin; seq/time map |
| `bmp_driver` | AUX → `PressureSample` | mẫu mới/thời gian chuyển đổi; không chặn IMU |
| `calibration` | raw → SI trong B | cùng bias/rates cho AHRS/PID/flow |
| `attitude` | IMU mới → q/rates/history | q_EB liên tục, đổi sang W tại ARM |
| `navigation` | sự kiện + history → trạng thái/sức khỏe | t_h/t_xy riêng; báo mẫu muộn/lặp/gap |
| `controllers` | trạng thái + quỹ đạo → lệnh | dt riêng; một nơi sở hữu mỗi I |
| `allocator/output` | lệnh → final/inverse | giới hạn/slew/blend phản ánh trong residual |
| `modes/safety` | lệnh + sức khỏe → quyền điều khiển | ARM rõ; KILL latch; touchdown không tăng motor |
| `command_link` | packet → lệnh đã xác thực | peer/session/seq/CRC; KILL riêng |
| `log/telemetry` | bản ghi → đường truyền | hàng đợi hữu hạn; bỏ log được, không chặn control |

Đối chiếu phần tái dùng/thay ở [AUDIT §7](AUDIT.md). Dưới đây là mã giả hợp đồng, chưa là C++ firmware:

```text
SampleHeader = {seq, t_sample_us, t_receive_us, t_publish_us,
                valid, flags, stream_id, sensor_epoch}
ImuSample = {header, raw_accel, raw_gyro, temperature, clip_flags}
RangeFlowSample = {header, range_mm, flow_raw_xy, status,
                   strength, quality, protocol_metadata}
StateSnapshot = {q_WB, omega_B, z_CG, vz_CG, h_bottom, vz_bottom,
                 p_W_xy, v_W_xy, t_h, t_xy, ages,
                 imu_ok, height_ok, flow_data_ok, xy_estimate_ok,
                 xy_control_eligible, bounds, source, WHY}
MotorResult = {requested, allocated, final[4], effective, residual}
```

Bản chụp trạng thái (snapshot) phải nhất quán: không đọc q mới với z/age cũ khi writer đang sửa. Dùng mutex ngắn, double buffer hoặc copy có sequence check với đồng bộ/memory ordering đúng. `volatile` không làm nhiều trường thành một giao dịch atomic. Mỗi bus/parser có một chủ sở hữu; OLED bỏ lượt nếu AUX bận, không truyền khi bay.

## 6.3. Một đồng hồ, nhiều trục thời gian

`t_sample/t_receive/t_publish` và tuổi mẫu đã học ở §3.3. MTF có uptime 32-bit ms cần xử lý wrap/reboot rồi map sang đồng hồ MCU 64-bit đơn điệu. Đo offset, drift và trễ bên trong; nếu tạm dùng `receive−latency_estimate` thì ghi độ không chắc. Khung 27 byte ở 115200/8N1 mất `27*10/115200≈2,34 ms` trên dây, chưa tính sensor.

Navigation có hàng đợi hữu hạn sắp lại thứ tự tới watermark `now−reorder_lag`; khởi điểm 10 ms cần đo. **IMU không chờ cửa sổ này:** Core1 cập nhật q/rates/history ngay. Nav nội suy history tại sample time; thiếu hai đầu để nội suy hoặc quá tuổi thì loại. History khoảng 0,5 s chưa cho phép nhận mẫu cũ 0,5 s.

`t_h` cho observer đứng, `t_xy` cho flow/odometry, `t_imu` cho attitude history; mỗi luồng có seq/time đã dùng riêng. Range và flow cùng tin có thể cập nhật cả t_h lẫn t_xy. Baro alignment không làm t_h tiến để loại range/flow. Sự kiện tới ngoài reorder window vẫn nhận được nếu mới hơn trạng thái liên quan và còn fresh; cũ/lặp thì loại có counter. Baseline chưa rewind toàn bộ trạng thái.

## 6.4. Lịch chạy và dt thật

![Timeline đề xuất](figures/06_timeline.svg)

*Hình 6.1. Nhịp danh định minh họa; dùng timestamp thật. PWM 200 Hz không phát mọi command của controller 250 Hz.*

| Công việc | Nhịp đề xuất | Kiểm trên board |
|---|---:|---|
| IMU/q/history | 1 kHz, Core1 | mẫu mới, gap, runtime |
| Rate/allocator/output | 250 Hz, Core1 | period 4 ms; WCET mục tiêu <2 ms khi có tải |
| Angle P | 125/250 Hz đồng bộ | dt_angle riêng |
| z/XY ngoài | 50 Hz, Core1 | khoảng 20 ms; health kiểm mỗi rate tick |
| MTF/nav | sensor khoảng 100 Hz, Core0 | tuổi mẫu/hàng đợi/bỏ mẫu |
| BMP3xx | 25–50 Hz, Core0 AUX | đo conversion/cadence mới |
| Radio status | 10 Hz, Core0 thấp | chỉ giám sát |
| Log chọn theo bài | 100–250 Hz, Core0 thấp | byte budget/drops |
| OLED | ≤4 Hz disarmed/idle | bỏ lượt nếu bus bận |
| PWM | 200 Hz nếu ESC hỗ trợ | scope period/pulse/phase |

`dt=(now_us−previous_update_us)/1e6` [s]. Tick mất 7 ms thì ghi 0,007 s và deadline miss, không clamp về 4 ms hay chạy bù nhiều PID bằng mẫu cũ. Ngoài miền dt hợp lệ áp policy giữ I/hạ cấp/dừng, không tiếp tục vô hạn. Chạy hai core vẫn bị ảnh hưởng bởi Wi-Fi/flash/critical section.

**Thực hành 6.2 — scheduler có tải.** Đầu vào: board không cánh/output stop, diagnostic/logger; analyzer nếu có.

1. Ghi dt/age/runtime, deadline misses, queue depth/drops.
2. Bật BMP, radio, logger từng phần; OLED chỉ disarmed. So phân vị và worst observed với baseline.
3. Scope rate tick/PWM; PWM 5 ms và rate 4 ms có thể ghi đè command trước xung mới.
4. Bơm đầy queue bằng phát lại; counter phải tăng nhưng control không bị chặn, gap được báo.

Đạt khi thỏa budget dưới tải và mất log công khai. Sai nếu backlog mà age≈0 hoặc scope thấy miss nhưng dt luôn 4 ms. Dừng thử/output, sửa lịch/ownership trước tuning.

## 6.5. Cấu hình: biết số nào, đo số nào

Lưu schema version, hardware/build/config/calibration ID và đơn vị. GPIO đã đối chiếu có thể điền; geometry, bias/scale, S_flow/K_rot, noise/latency, ESC bounds, c_hover(V), k_c và gains phải đo. Validator kiểm finite/dải/đơn vị/danh tính/hiệu lực phép đo; thiếu thì chặn ARM có WHY.

Moment trim/feedforward=0 sau cân cơ khí là quyết định baseline; gyro bias=0 chưa chứng minh calibration. Đổi mounting/chip/range làm calibration liên quan hết hiệu lực. Loader production vẫn cần triển khai.

## 6.6. Log phải đủ nhanh và đủ nhỏ

115200/8N1 cần 10 bit/byte: trần `115200/10=11520 byte/s=11,52 kB/s` (kB thập phân). Record 248 byte×250 Hz là 62 kB/s; buffer chỉ trì hoãn tràn. Stream rate 40 byte×250 Hz=10 kB/s cộng nav 64 byte×100 Hz=6,4 kB/s đã 16,4 kB/s trước overhead, không vừa 115200.

Tách binary stream theo bài hoặc đo baud cao hơn: 460800 có trần 46,08 kB/s, chỉ dùng sau kiểm USB bridge/receiver/file writer. Lưu seq/time/schema/unit; không trộn text/CSV vào cổng binary. Logger được bỏ bản ghi có counter, không chặn controller. Status 10 Hz/log lịch sử 2 Hz chưa đủ tuning rate.

Fast log giữ gyro/rate_sp, P/I/D, request/final4/inverse/residual, dt/runtime. Sensor log giữ raw/calibration/time/status/quality/q/geometry/pressure/flow/bounds; event giữ mode/phase/WHY/session/commandseq. Thu tới `stop_commanded/PWM_at_stop` của cả bốn output, rồi chờ/quan sát rotor dừng thật trước lại gần.

**Thực hành 6.3 — byte budget.** Đầu vào: record size/rates thật, receiver/recorder; không cánh.

1. Tính `Σ(record_bytes*Hz)` gồm header/checksum/event.
2. Thu liên tục 60 s; so record dự kiến/nhận, seq gaps, mức đầy ring và file bytes.
3. Giảm/tách stream hoặc đo baud cao hơn nếu có drops; thử dưới tải BMP/radio.

Đạt khi throughput có dự trữ và không deadline miss. Sai nếu buffer tăng mãi/log bị cắt không báo. Dừng capture, giữ output stop, sửa budget trước kết luận PID.

## 6.7. Chạy mã tham chiếu trên host

[reference_core.py](examples/reference_core.py) và [reference_selfcheck.py](examples/reference_selfcheck.py) dùng thư viện chuẩn, Python≥3.10. Từ workspace root:

```powershell
python docs/drone_manual/examples/reference_core.py
python docs/drone_manual/examples/reference_selfcheck.py
```

Đã chạy 7 nhóm PASS: phép quay/ARM, mixer/final AW, observer/dt/duplicates/gap, hình học CG–đáy, flow/lever arm, AW nhiều nhịp và bất biến mode. Đây là kiểm phép tính và phát lại trên host. Chưa có parser/time map/reorder production, đồng bộ MCU, config loader, PWM, FSM đầy đủ, mô phỏng lực đẩy hoặc anchor. `paired_frame` minh họa hai timeline; `TeachingModes` dùng packet đã validate/bool Python, chưa chứng minh atomic ESP32.

## 6.8. Tự kiểm tra và đáp án

1. Sample 100 ms, publish 111 ms, now 112 ms: age? **12 ms; 1 ms chỉ là tuổi publication.**
2. Vì sao reorder 10 ms không áp lên IMU? **IMU age gate đề xuất 8 ms; attitude/rate cập nhật ngay, nav dùng history.**
3. Record 80 byte×200 Hz vừa UART115200? **Không: 16 kB/s vượt 11,52 kB/s trước overhead.**
4. Range đã cập nhật t_h thì bỏ flow cùng tin? **Không; flow có t_xy/dedup riêng.**
5. Python PASS chứng minh LEDC pulse đúng? **Chưa; compile backend và scope trên đúng board/ESC.**


# Chương 7. Cảm biến: phép đo, đơn vị và độ tin cậy

Cảm biến trả số trong một hệ trục, tại một thời điểm và điều kiện hoạt động. IMU đo quay/lực riêng; MTF đo khoảng cách/chuyển động ảnh; BMP3xx đo áp suất. Kiểm danh tính/rail theo §4.1–4.3 và chân §5.3, không suy chip từ tên thư viện.

![Luồng dữ liệu cảm biến](figures/07_sensor_dataflow.svg)

*Hình 7.1. Parser kiểm khung tin, calibration đổi đơn vị/trục, estimator suy trạng thái. Checksum đúng, phép đo đáng tin và điều khiển đủ điều kiện là ba quyết định riêng.*

## 7.1. IMU: vận tốc quay và lực riêng

Theo §2.4, accelerometer đo lực riêng: `a_W=R_WB*f_B+[0,0,−g]`. Phẳng đứng yên đọc gần `(0,0,+g)` m/s², chưa phải đang gia tốc lên. Trong AHRS, tên `a_B` chỉ lực riêng đã hiệu chuẩn.

Gyro đổi đúng một lần từ raw sang rad/s. Với đúng MPU6050 và readback dải ±500 deg/s, scale là 65,5 LSB/(deg/s); ±4 g là 8192 LSB/g theo [TDK register map §4.17/4.19](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Register-Map1.pdf). Raw gyro 3275 cho 50 deg/s≈0,87266 rad/s trước bias; accel z=8192 cho 1 g≈9,81 m/s². ID/config/byte order/dấu phải đúng; chip ID lạ chưa bảo đảm register tương thích.

Đọc burst 14 byte cho accel/nhiệt/gyro; timeout/short-read làm mẫu invalid. DRDY/FIFO giúp xác định mẫu mới nếu triển khai. Poll 1 kHz chưa chứng minh 1000 mẫu mới/s. Ghi acquisition time, mẫu lặp/gap/clip; map accel và gyro bằng cùng `R_BS` ở §2.3.

Gyro bias 0,01 rad/s tích 30 s thành khoảng 17,2° yaw drift. Đo mean/std sau ổn định nhiệt; accel sáu mặt để fit bias/scale. Một `omega_corrected` chung tới AHRS/PID/flow. Bias chỉ cập nhật chậm lúc DISARMED, motor dừng và stillness được xác nhận; freeze khi bay. Đổi nhiệt/mount/dải đo cần kiểm hiệu lực calibration. Clip/rung/norm/dt gap có cờ riêng.

Với mô hình scale chéo bằng 0, tính từng trục từ hai mặt: m_plus/m_minus [m/s²] là trung bình SI danh định khi trục sensor ấy lần lượt hướng lên/xuống. `b=(m_plus+m_minus)/2`, `s=2*g/(m_plus−m_minus)`, `f_corr=s*(f_nominal−b)`; b [m/s²], s vô thứ nguyên. Ví dụ m_plus=10,01 và m_minus=−9,61 cho b=0,20 m/s², s=1,00. Làm cả ba trục, rồi áp R_BS; kiểm một tư thế khác không dùng để fit. Giả định axes/fixture đúng và scale từng trục đủ; ghép chéo lớn cần calibration model/review riêng. Gyro bias là mean stationary, kèm kiểm std/stillness/nhiệt.

**Thực hành 7.1 — đơn vị và sáu mặt.** Đầu vào: không cánh, bệ/thước góc, raw+SI log.

1. Đọc WHO_AM_I và readback dải/filter/sample config, lưu nhiệt/build ID.
2. Sau warmup, ghi mean/std gyro/accel khi đứng yên; không clip/gap.
3. Đặt từng trục lên/xuống, fit bias/scale rồi map R_BS; kiểm vector gravity trong B.
4. Quay roll+ phải xuống, pitch+ mũi xuống, yaw+ CCW nhìn trên; body rates/góc đúng dấu.
5. So rates đã trừ bias ở cả AHRS/PID/flow.

Đạt khi phẳng gần `(0,0,+g)`, các quay ± đúng và noise/bias trong budget. Sai nếu q_B âm khi pitch+, magnitude sai hệ số hoặc gyro còn deg/s. Dừng motor, sửa driver/map/config trước gắn cánh; không đổi mixer để che dấu.

## 7.2. MTF: khoảng cách và tốc độ ảnh

Range là khoảng cách dọc tia tới bề mặt; nghiêng trên sàn ngang làm tia dài hơn chiều cao đứng. Optical flow là chuyển động vân ảnh; tịnh tiến, quay, height và mounting cùng ảnh hưởng nó. Sàn trơn/bóng/tối, vật đi qua hoặc lens bị che có thể làm dữ liệu xấu. Range và flow có chất lượng riêng trong cùng packet. MTF-01/01P có điều kiện khác: chọn gates theo variant thật.

### Khung tin và checksum

Micolink 0x51 có payload 20 byte little-endian, khung đã khảo sát 27 byte. Parser tìm header, kiểm type/length, thu đủ byte, kiểm sum8 rồi giải mã/publish. Không bắt đầu lại vì payload chứa pattern header. Khung thiếu có timeout; khung lỗi tìm lại ranh giới. Kiểm length trước copy vào struct nhỏ. Nguồn layout: [MicoAir decoder](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/).

| Offset payload | Trường/kiểu | Ý nghĩa |
|---|---|---|
| 0–3 | `time_ms`, uint32 | đồng hồ sensor, unwrap/map |
| 4–7 | `distance`, uint32 | mm; 0 là unavailable |
| 8/9/10/11 | strength/precision/distance-status/reserved, byte | metadata range |
| 12–13/14–15 | `flow_x/flow_y`, int16 | có dấu, cm/s tại 1 m |
| 16/17/18–19 | quality/flow-status/reserved | metadata flow riêng |

Distance bytes `E8 03 00 00` cho 1000 mm; flow `EC FF` cho −20 khi đọc int16, chưa phải 65516. Header 6+payload 20+checksum 1=27 byte. Đổi SI sau decode đúng dấu/endian.

Checksum là cộng byte modulo 256 trên vùng protocol quy định:

```text
sum8 = (byte0 + byte1 + ... + byte_before_checksum) mod 256
```

Ví dụ `[0x10,0x20,0xF0]` cho sum8=0x20. Hai byte đổi +1/−1 có thể giữ sum; checksum chưa chứng minh measurement đúng. Parser dùng coverage/order đúng revision, giữ dev/sys/seq/time/status/precision. Radio command dùng CRC16 và xác thực peer/session/type/length/seq riêng (§9.6).

### Đổi đơn vị, ghép range và bù quay

Range mm nhân 0,001 ra m. Flow raw là cm/s tại height 1 m; chuyển thành optical rate rồi nhân chiều cao tại sensor:

```text
u = S_flow * (raw_flow - raw_bias) * 0.01 / 1.0m  [1/s]
v_sensor_xy = h_sensor * u_trans                  [m/s]
```

S_flow là ma trận 2×2 đổi trục có dấu/scale; raw bias cùng đơn vị raw. `u_trans` đã trừ quay. Ví dụ raw=30, map=+1, bias=0 cho u=0,30/s; h_sensor=0,50 m cho v=0,15 m/s. Dùng setpoint 0,90 m thay height thật sẽ phóng đại 80%; dùng h_bottom cũng sai scale khi sensor cao hơn đáy. Chương 8 dùng range cùng khung tin và q/rates history cùng sample time.

Không xóa flow nhỏ bằng vùng chết cứng trước odometry: xóa 0,02 m/s trong 30 s xóa 0,6 m chuyển động. Một LPF theo mẫu mới `alpha=1−exp(−dt/tau_v)` được chọn từ noise/lag; thêm filter không tự chữa drift.

Gates kiểm status/quality/strength, range/tilt, tuổi mẫu và phần dư so dự đoán (innovation). Quality 40/strength 10 trong source cũ chưa là calibration. Median3 tùy chọn phải tính delay; ba khung cùng nhảy chưa chứng minh mặt sàn đã đổi.

Flow cần đo static bias, translation nhiều height để fit S_flow, rồi quay quanh optical origin để fit K_rot. Chỉ đặt K_rot=0 khi đã chứng minh module bù quay nội bộ. Chưa kiểm thì `flow_rotation_verified=false`, LOCAL_HOLD bị chặn.

**Thực hành 7.2 — range đúng mốc.** Đầu vào: thước/bệ nhiều height/góc, MTF nhận dạng và lever arms đã đo; không cánh.

1. Đo raw range/status/strength/time ở nhiều khoảng hở thật trên sàn ngang.
2. Fit offset/scale; dùng geometry sensor/CG/bottom, không zero groundRange tùy ý.
3. Nghiêng nhỏ biết trước, so `range*cos(phi)*cos(theta)` với height sensor bằng thước.
4. Đưa vật vào beam có kiểm soát; kiểm flags/reject, không đổi reference sàn.

Đạt khi sai số/latency trong budget ở nhiều góc. Sai nếu slant gọi là h_bottom hoặc offset thay đổi theo bệ. Dừng khi ngoài envelope; sửa geometry/gates trước observer.

**Thực hành 7.3 — flow tịnh tiến và quay.** Đầu vào: ray/thước/fixture, sàn có texture đủ sáng, raw flow/range/q/rates log; không cánh.

1. Sau warmup giữ stationary, ghi bias/noise; IMU xác nhận stillness.
2. Đi trước/sau, trái/phải với quãng đường/thời gian biết trước ở ít nhất ba h_sensor; fit S_flow và kiểm lượt đi-về.
3. Quay quanh optical origin cố định, đồng bộ rates/time, fit K_rot. Sau bù ảnh quay, `u_trans` và `v_sensor_B_xy` gần 0 theo budget. Lever arm khác 0 thì `v_CG_B_xy=−(omega_B×r_sensor_B)_xy`: CG thật dịch quanh điểm quay; không ép CG về 0.
4. Quay quanh CG cố định; sau bù quay **và** lever arm, v_CG_xy gần 0. Nâng/hạ thẳng để đo ghép chuyển động đứng và envelope tilt/vz của model 2D.
5. Lưu calibration ID, sàn/ánh sáng/height/rates và error budget; chỉ bật rotation_verified sau đạt.

Đạt khi đúng direction/scale/return và đúng điểm cố định ở phép quay. Sai nếu đi trước thành velocity trái, phần dư tại điểm cố định còn tỷ lệ omega hoặc error tăng theo height. Dừng, giữ LOCAL_HOLD chặn; sửa axis/time/K/lever arm trước position gain.

## 7.3. BMP3xx: áp suất thành độ cao tương đối

Áp suất giảm khi lên cao; barometer chưa đo khoảng cách tới sàn. Nhiệt/luồng cánh làm sai tín hiệu nhỏ gần mặt đất. Sau warmup lấy P0 tại mốc biết trước:

```text
h_baro = -(R_air*T_K/g) * ln(P/P0)
R_air ≈287.05 J/(kg·K); T_K = temperature_C +273.15
P và P0 cùng đơn vị, thường Pa; h_baro [m]
```

Ví dụ T=298,15 K, P0=101325 Pa, P=101313 Pa cho h≈1,03 m. Chênh 12 Pa đã gần 1 m; noise vài Pa đáng kể với mục tiêu centimet. Pa/hPa phải đổi cả hai phía nhất quán.

Kiểm ID BMP388=0x50/BMP390=0x60, rail/address/SDO/CSB. `performReading()` có thể chờ conversion tùy library/config; ODR 50 Hz chưa chứng minh 50 mẫu mới/s. Log conversion/read time/seq. BMP chạy Core0 AUX, không chặn IMU.

Range tốt/ổn định thì align baro về z_CG:

```text
b_next = b + alpha_align*(z_CG_range - h_baro_CG - b)
z_CG_baro_aligned = h_baro_CG + b
```

b [m]; h_baro_CG đã đổi datum. Update offset trên mẫu mới, freeze khi bất đồng/transient/range xấu. Baro đã align chưa là phép đo độc lập để correction observer lần hai. Mất range: offset frozen, confidence đủ mới hỗ trợ LAND tạm. Baro không đo clearance tại sensor để scale flow; XY tắt theo policy.

**Thực hành 7.4 — pressure và fallback.** Đầu vào: bệ/thước, BMP+MTF không cánh, log/nhiệt/đồng hồ.

1. Warmup, ghi Pa/°C/P0/ID/library/config và cadence mẫu mới.
2. Đưa bệ lên/xuống known height; so noise/lag/offset với thước.
3. Align z_CG khi range tốt, replay range loss: b frozen, source fallback rõ.
4. Recover range có confirm/blend không bước nhảy output; BMP xấu/range tốt thì vẫn giữ range.

Đạt khi unit/datum/source đúng và hết budget thì hạ cấp rõ. Sai nếu hPa gọi Pa, cached BMP thành mẫu mới hoặc baro được dùng scale flow. Dừng source replay, giữ stop; sửa time/datum/driver trước có lực.

## 7.4. Đọc log cảm biến thành quyết định

Xem raw/status → sample time/age → calibration/trục → residual → state/source → eligibility. Flow tốt nhưng height thấp chưa là mất dữ liệu (§9.5). Quay tại chỗ mà v xuất hiện: đổi tốc độ/điểm quay để tách K_rot, time map và lever arm; bảng module cần sửa ở chương 13.

## 7.5. Tự kiểm tra và đáp án

1. Phẳng đứng yên, accelZ≈g là gia tốc lên g? **Không; lực riêng chống gravity, a_W≈0.**
2. Raw flow=20, h_sensor=0,75 m, bias=0/map+1/no rotation: velocity? **0,20/s×0,75 m=0,15 m/s.**
3. Sum8 đúng chứng minh range đúng sàn? **Chưa; status/geometry/strength/age/innovation còn phải qua.**
4. Vì sao quay trước LOCAL_HOLD? **Ảnh quay bị hiểu thành translation sẽ tạo tilt sai khi đổi tư thế.**
5. Range mất, lấy baro 0,9 m scale flow? **Không; baro relative altitude chưa đo clearance. Tắt XY/LAND có điều kiện.**
6. Aligned baro là reference độc lập nghiệm thu range? **Không; offset đã học từ range. Dùng thước/video độc lập.**


# Chương 8. Ước lượng trạng thái từ mẫu mới

Bộ ước lượng biến các mẫu có nhiễu/trễ thành trạng thái nhất quán và độ tin cậy. Baseline dùng bộ lọc bổ sung (complementary filter) bằng quaternion cho tư thế, observer alpha-beta tại CG cho z/vz, range chính/baro dự phòng và flow cho vận tốc/vị trí tương đối. Gyro/flow chưa biết yaw/vị trí phòng tuyệt đối; p giữ trong RAM sau mất dữ liệu chưa chứng minh drone đứng yên. Kernel host ở [reference_core.py](examples/reference_core.py), giới hạn triển khai ở §6.7.

## 8.1. Tư thế là phép quay, không phải ba dấu độc lập

Theo §2.2–2.4, `v_W=R_WB*v_B`, `R^T*R=I`, `det(R)=+1`, body origin tại CG. Giữ riêng hai quan hệ dấu: chiếu gravity trên accelerometer tĩnh và gia tốc ngang do thrust.

### Quaternion với thành phần scalar đứng trước

q=(w,x,y,z) là bốn số biểu diễn phép quay, norm=1. Quay θ quanh trục đơn vị n: `q=(cos(θ/2),n*sin(θ/2))`. Quaternion tránh điểm kỳ dị của Euler; body rates chưa luôn bằng đạo hàm các góc Euler. Phép nhân ⊗ ghép quay theo thứ tự. Với q body→world và omega_B [rad/s]:

```text
q_dot = 0.5 * q ⊗ [0, omega_B]
q_next = normalize(q + q_dot*dt)
```

Từ identity, yaw rate=1 rad/s trong dt=4 ms cho q chưa normalize≈(1,0,0,0.002), yaw≈0,004 rad=0,229°. Đây là bước Euler integration nhỏ. q không hữu hạn hoặc normalize thất bại là fatal attitude fault. Các hàm qnormal/qmatrix/qmul/attitude_step kiểm math, chưa xử lý clock/deadline.

### Hiệu chỉnh bằng hướng trọng lực

Gyro nhanh nhưng bias tích dần; accelerometer giúp biết hướng đứng khi gia tốc động không chi phối. `g_pred_B=R^T*[0,0,1]`, `a_unit=a_B/norm(a_B)`:

```text
epsilon = cross(a_unit, g_pred_B)
omega_fused = omega_corrected + k_att*w_acc*epsilon
q_next = normalize(q + 0.5*(q ⊗ [0,omega_fused])*dt)
```

k_att [1/s], w_acc∈[0,1], epsilon vô thứ nguyên. Nếu estimated roll=+0,10 rad nhưng thật phẳng, epsilon_x≈−0,10; k_att=2/s sửa p≈−0,20 rad/s về level. Đảo cross thì estimate chạy xa level.

Giảm w_acc khi clip/norm/rung/maneuver không phù hợp. Norm≈g chưa chứng minh không có gia tốc ngang; correction quá nhanh có thể coi gia tốc thrust là nghiêng. Chọn k_att/gates từ fixture có góc tham chiếu và noise/lag, không gán gain Madgwick cũ sang thuật toán mới. Gravity chưa cung cấp yaw tuyệt đối hoặc cho phép học gyroZ khi bay.

**Thực hành 8.1 — quaternion và frame ARM.** Đầu vào: host selfcheck; board không cánh/fixture có góc tham chiếu khi triển khai.

1. Chạy selfcheck; kiểm SO3, dấu correction, ARM yaw.
2. Quay fixture ±roll/pitch/yaw biết trước; so q→Euler, gyro và correction khi về level.
3. Boot ở heading 60°, ARM: lưu psi_arm và áp `q_WB=q_z(−psi_arm)⊗q_EB` cho snapshot **và toàn history** cùng phiên.
4. Heading_W tại ARM≈0, roll/pitch/ct và gyro_B không đổi. ARM phiên mới tạo frame/session/origin mới.

Đạt khi phép quay proper, correction đúng và mọi vector cùng W. Sai nếu chỉ scalar yaw=0 mà q còn 60°. Dừng output, sửa transform/history trước navigation.

## 8.2. Height: observer tại CG, mục tiêu tại điểm đáy

Mô hình thrust tác dụng tại CG; observer lưu z_CG/vz_CG. Điểm đáy còn chuyển động do quay, nên phải đổi cả height và velocity.

![Các mốc cao](figures/08_height_geometry.svg)

*Hình 8.1. Sensor aligned trên sàn ngang. Range, height sensor, CG và đáy khác nhau; lever arm được quay bằng R_WB.*

Beam body-down, `ct=R[2,2]=cos(phi)*cos(theta)`; range/r_sensor_B/r_bottom_B [m], lever arms từ CG:

```text
h_sensor = range_m*ct
z_CG_measure = h_sensor - (R_WB*r_sensor_B)_z
h_bottom = z_CG + (R_WB*r_bottom_B)_z
v_rot_bottom = (R_WB*(omega_B cross r_bottom_B))_z
vz_bottom = vz_CG + v_rot_bottom
```

**Ví dụ geometry:** sensor z=−0,03 m, bottom z=−0,15 m, range=1,02 m. Phẳng: z_CG=1,05 m, h_bottom=0,90 m. Pitch 10°: h_sensor≈1,00450 m, z_CG≈1,03405 m, bottom≈0,88633 m. Case aligned đúng là `(range−0.12)*ct`, không chiếu rồi trừ 0,12. Các offset chỉ minh họa, phải đo airframe.

Pitch rate=+0,4 rad/s tại pitch 10° cho v_rot_bottom=`0.15*0.4*sin(10°)`≈+0,01042 m/s. CG đứng yên nhưng đáy đang lên. Inner dùng `vz_CG_sp=vz_bottom_sp−v_rot_bottom`; baseline chưa thêm angular-acceleration feedforward, sai số còn lại xử lý bằng phản hồi trong envelope nhỏ. Không lấy đạo hàm height rồi bù lever arm hai lần.

Beam khác body-down: `h_sensor=−range*e_z^T*R*b_B`, rồi trừ sensor lever arm. Sàn baseline ngang; tia gặp vật khác/tilt ngoài envelope/extrinsics sai phải reject và sửa geometry.

### Alpha-beta: đo vị trí, suy vận tốc

Dự đoán theo vận tốc vừa biết, rồi dùng residual sửa một phần vị trí và một phần vận tốc; tránh đạo hàm raw range khuếch đại noise. Mẫu mới có dt_m=t_sample−t_h>0, h_measure=z_CG_measure:

```text
h_pred = h + vz*dt_m
residual = h_measure - h_pred
lambda = exp(-omega_z*dt_m)
alpha = 1-lambda²
beta = (1-lambda)²
h_next = h_pred + alpha*residual
vz_next = vz + (beta/dt_m)*residual
```

h [m], vz [m/s], omega_z [1/s], alpha/beta vô thứ nguyên. Với dt cố định, hai cực sai số đều lambda; omega_z lớn sửa nhanh hơn nhưng theo noise mạnh hơn. Chọn từ noise tĩnh/lag chuyển động; đây là observer vận tốc hằng, chưa là Kalman tối ưu.

Ví dụ h=1,000 m, vz=0, dt=20 ms, h_measure=1,010 m, omega_z=8/s: lambda≈0,852144, alpha≈0,273851, beta≈0,0218615, residual=0,010 m. H_next≈1,002739 m, vz_next≈0,010931 m/s. dt đổi thì tính lại coefficients, không chỉ đổi một mẫu số.

Mẫu lặp (dt=0)/muộn bị loại; gap vượt budget làm invalid, cần reacquire/reinitialize rõ và blend output. Prediction `h_now=h+vz*age` chỉ đọc trong coast limit, không tiến t_h. Thiếu history bracket thì reject. Gate residual phải tính động lực thật, không loại mọi chuyển động để giữ estimate đẹp.

### Range chính và baro dự phòng cùng datum

Range tốt cập nhật observer tại CG; BMP chỉ align/monitor, chưa correction độc lập lần hai. Mất range: coast ngắn, aligned baro đủ confidence mới LAND tạm với offset frozen. Range recover có confirm/state-output blend. TAKEOFF_TRANSFER preload controller, giữ q/z/vz; không reset velocity của observer còn valid lúc rời sàn/đổi nguồn.

**Thực hành 8.2 — observer/đổi nguồn.** Đầu vào: host code, replay time/status/noise; bệ/thước khi triển khai, output stop.

1. Dùng `AlphaBeta(8., .10)`, initialize 1 m tại 0 s, update 1,01 m tại 0,02 s; so số trên.
2. Duplicate 0,02 s/late 0,01 s không đổi h/v/t; gap 0,50 s làm invalid.
3. Fixture log raw z_measure/residual/h/v/dt/source cùng reference; chọn bandwidth từ noise/lag trước height PID.
4. Replay range loss/baro good/recover; offset frozen, WHY/confirm/blend đúng, vz không reset ở transfer.

Đạt khi toán/time/gap đúng, source đổi êm trong budget. Sai nếu cached range correction mỗi control tick hoặc v spike khi đổi datum. Dừng replay/output; sửa timestamp/datum/filter trước chương 10.

## 8.3. Flow: từ ảnh tới vận tốc CG

Chuỗi: bias/trục raw → bù quay → scale bằng **h_sensor cùng khung tin** → bù lever arm → gates/LPF → quay vào W.

```text
u = S_flow*(raw_flow-raw_bias)*0.01/1.0m        [1/s]
u_trans = u-K_rot*omega_B                     [1/s]
v_sensor_B_xy = h_sensor_sample*u_trans       [m/s]
v_CG_B_xy = v_sensor_B_xy-(omega_B×r_sensor_B)_xy
v_W_xy = Rz(psi_W)*v_CG_B_xy                  [m/s]
```

S_flow 2×2 đổi trục/scale; K_rot 2×3 sao cho K_rot*omega là optical rate [1/s], rad vô thứ nguyên. Đo calibration; rates/q từ history tại thời điểm mẫu, chưa dùng gyro hiện tại lúc đọc hết UART. Module đã chứng minh bù quay thì K_rot=0 tránh bù hai lần; lever arm vẫn phải đổi sensor→CG.

**Ví dụ synthetic:** S=identity, bias=0, h_sensor=1,02 m; omega=(0;0,4;0) rad/s, r_sensor=(0;0;−0,03) m; K_rot dòng x=(0;0,5;0), dòng y=0. CG đi trước 0,30 m/s; sensor lever velocity x=−0,012 nên sensor translation=0,288 m/s. Optical translation=0,282353/s, rotation=0,20/s; raw_x≈48,2353 cm/s@1 m.

Tính lại: raw→u=0,482353/s; trừ quay→0,282353/s; nhân height→0,288 m/s; trừ lever −0,012→CG=0,300 m/s. Yaw_W=90° đưa body forward thành world-left: v_W≈(0;0,300) m/s. Scale bằng bottom 0,90 m sẽ cho CG≈0,266118 m/s, thiếu khoảng 11,3%. Không copy K minh họa vào config.

Model 2D gần phẳng bỏ ghép chuyển động đứng/phối cảnh; đo sai số tilt×vz/yaw drift trong envelope. Tilt tổng ban đầu 5° là đề xuất. Nếu model chưa đạt thì sửa projection hoặc thêm anchor, chưa tăng gain che sai số.

LPF sau velocity SI đã bù dùng `alpha_v=1−exp(−dt/tau_v)` theo sample mới. `flow_velocity` chỉ làm math transformation; gates/LPF/history/parser production cần triển khai riêng.

## 8.4. Odometry: cộng một lần và công khai phần chưa quan sát

ARM lưu W và p=(0,0) một lần. Trên sàn không tích noise; liftoff mở odometry, khởi tạo timestamp/velocity đủ điều kiện, không nối qua interval ground chưa quan sát. Origin giả định không trượt trước liftoff; muốn đo trượt cần mốc ngoài. Vào hold không reset p.

Hai mẫu mới hợp lệ:

```text
p_next = p + 0.5*(v_prev+v_new)*dt_flow      [m]
```

v_prev=(0,10;0), v_new=(0,14;0) m/s, dt=10 ms cho Δp=(0,0012;0) m. Seq/time lặp không cộng thêm. Gap vượt integration_gap_max: không nối thẳng hai đầu; đặt xy_estimate_ok=false và LAND/policy. Flow fresh trở lại chưa lấy lại displacement đã mất.

Không clamp p hoặc reset p_sp để làm error nhỏ. Giữ target theo origin; estimate relative chưa là geofence độc lập.

### Noise, drift hệ thống và thời lượng local

Bias velocity 0,005 m/s trong 30 s tạo khoảng 0,15 m drift. Cận chẩn đoán đơn giản:

```text
sigma_p² += sigma_v²*dt²
B_p += b_v_bound*dt
yaw_bias_bound ≈ b_gyro_z_bound*elapsed
```

sigma_p² [m²], sigma_v² [m²/s²], B_p [m]. LPF làm noise tương quan; bias/scale chưa độc lập, nên đây chưa là covariance EKF tối ưu. Ví dụ noise độc lập sigma_v=0,02 m/s, dt=0,01 s trong 3000 mẫu cho sigma_p≈0,01095 m; bias bound=0,003 m/s lại cho B_p=0,09 m. Chưa đo bias bound thì báo unknown, chưa nghiệm thu chặt.

LOCAL_HOLD chỉ trong duration/budget đã đo. Anchor cần pose phòng x/y/yaw, T_WA, marker→CG, timestamps/covariance và correction history/quaternion theo chương 11. Magnetometer chưa tạo x/y reference; host chưa có anchored estimator.

**Thực hành 8.3 — odometry/outage.** Đầu vào: host tests; fixture/thước/video độc lập khi triển khai; output stop.

1. v=0,3 m/s tại 1,00/1,02 s cho Δp=0,006 m; duplicate không cộng.
2. Mẫu 1,50 s với gap limit 0,10 s minh họa: giữ p để chẩn đoán nhưng invalid; mẫu 1,51 s không tự phục hồi p.
3. Đi-về nhiều height/rates/ánh sáng; so p với thước/video, đo bias/scale/drift budget.
4. Replay outage/queue overflow khi đang dịch; WHY/bounds/XYoff/LAND rõ.

Đạt khi tích mẫu duy nhất/gap đúng và dự báo được duration local. Sai nếu hold trên p invalid, reset/clamp để pass. Dừng output; sửa time/quality/model hoặc thêm anchor trước đòi hold lâu.

## 8.5. Theo dõi một snapshot

MTF tại 2,000 s có range/flow valid: lấy q/rates history cùng lúc, cập nhật t_h và t_xy riêng. BMP 2,005 s chỉ alignment khi range primary. Control 2,012 s đọc prediction z với age=12 ms; measurement timelines vẫn 2,000 s. Rate dùng gyro mới từ IMU ngay, chưa bắt IMU đợi nav.

Snapshot giữ q/rates, z_CG/vz_CG, h_bottom/vz_bottom, p/v_W, source/ages/bounds/data_ok/eligibility/WHY. Flow khỏe nhưng ground/height chưa eligible thì XY tắt, loss timer không tăng. Kiểm validity lẫn khả năng chấp hành; không bỏ metadata khi đọc một số height.

## 8.6. Tự kiểm tra và đáp án

1. Nhân body-rate phía nào? **q⊗[0,omega_B] cho body→world; đổi convention phải đổi toàn contract.**
2. ARM yaw_E=60°, chỉ psi=0 đủ? **Chưa; left-transform q/R và history cùng phiên.**
3. Sensor cao hơn đáy 0,12 m, range=1,02 m, phẳng: bottom? **0,90 m; z_CG còn tùy lever arm sensor.**
4. Vì sao velocity observer tại CG? **Thrust model tại CG; đáy thêm vận tốc quay, phải đổi setpoint trước inner PI.**
5. Duplicate update? **Không; dt≤0 không sửa h/v/t.**
6. Bias 0,004 m/s trong 25 s? **Khoảng 0,10 m drift dù noise ngẫu nhiên nhỏ.**
7. Flow trở lại sau gap 0,5 s khôi phục p? **Không; displacement mất quan sát, XY invalid cần disarmed/anchor reacquire.**


# Chương 9. Điều khiển tư thế, phân bổ motor và chế độ vận hành

Vòng góc chọn tốc độ quay (rate); rate PID chọn lệnh moment; bộ phân bổ (allocator) đổi lực đẩy chung/moment thành bốn lệnh ESC. Khi giới hạn tác động, lệnh cuối khác yêu cầu: PI cần biết phần chênh đó để không tích phần khả năng đã mất. Dùng FLU/đơn vị theo DESIGN v1.0; gains/pulse dưới đây minh họa, chưa là tuning bay.

## 9.1. Nối gia tốc, góc và tốc độ quay

Cascade đã học ở §3.5; ở đây nối với motor. Đo khả năng bám vòng trong trước tăng yêu cầu vòng ngoài; nominal 250/50 Hz chưa chứng minh băng thông gấp năm.

![Cascade và AW](figures/09_cascade.svg)

*Hình 9.1. Yêu cầu đi xuống, residual từ inverse motor cuối đi về AW. Mỗi I cập nhật đúng dt của nó, sau round/clamp/slew/blend.*

Quay a_W_xy về hệ trục theo hướng mũi nhưng nằm ngang: `(a_f,a_l)=Rz(−psi_W)*a_W_xy`. Với A_req=g+az_CG_request>0:

```text
theta_raw = atan2(a_f, A_req)
phi_raw = -atan2(a_l, sqrt(A_req²+a_f²))
```

a [m/s²], góc [rad]. a_f=+0,30 m/s², A=9,81 cho pitch+≈1,75°, mũi xuống. Hãm trôi trước cần a_f<0, pitch âm/mũi lên. Gia tốc trái dương cần roll âm/phải lên. Cap **tổng** tilt rồi slew theo elapsed thật, chưa cap từng trục 5° để tổng thành 7,1°.

Angle P gần phẳng:

```text
rate_sp = limit_and_slew(K_angle*wrap(angle_sp-angle))
```

K_angle [1/s], rate [rad/s], yaw error wrap vào [−pi,pi]. Pitch error=−0,02 rad, K_angle=5/s cho q_sp=−0,10 rad/s. Body rates chỉ gần phẳng mới xấp xỉ Euler derivatives; envelope/extreme tilt theo safety policy.

## 9.2. Rate PID và đơn vị từng phần

So gyro đã bù bias với rate_sp, e=omega_sp−omega:

```text
d_measure = LPF((omega_measure-omega_prev)/dt_rate)
u_PID_raw = Kp*e + I_u - Kd*d_measure
```

u/I [µs proxy], Kp [µs/(rad/s)], Ki [µs/rad], Kd [µs/(rad/s²)]. D trên measurement; LPF dùng dt thật và reset history phù hợp khi đổi mode. Chọn D/cutoff từ noise/dynamics, chưa tăng D để chữa packet trễ.

Ví dụ sp=0,20, đo=0,10 rad/s, Kp=100, I=2 µs, derivative=1 rad/s², Kd=3 cho u=9 µs. Lưu I contribution, chưa nhầm `∫e dt` [rad]. Đổi deg/s→rad/s cần đổi gain (§3.2).

Sau inverse final, khi airborne/healthy:

```text
I_u_next = clip(I_u + (Ki*e + Kaw*(u_eff-u_total_request))*dt_rate,
                -Imax, +Imax)
```

Kaw [1/s], residual [µs]. Baseline trim/moment feedforward=0 sau cân CG. Nếu phiên bản sau có u_ff, total_request=PIDraw+u_ff; hoặc trừ u_ff khỏi effective trước so PIDraw. FF=10, PID=20, final=30 µs chưa bão hòa thì residual=0. AW chưa làm actuator mạnh hơn; residual lớn kéo dài cần giảm demand/LAND.

**Thực hành 9.1 — dấu và đơn vị.** Đầu vào: host replay, sau đó fixture không cánh; log góc/rates/terms/request, stop sẵn.

1. Feed error roll/pitch/yaw dương riêng: rate_sp cùng dấu FLU.
2. Rate_sp dương/đo 0: P dương; đo vượt sp thì P âm. Measurement tăng thì D âm.
3. Đổi sp giữ measurement: D không kick. Ép bounds rồi bỏ: kiểm AW từ final, I bounded/phục hồi.

Đạt khi dấu/đơn vị đúng; sai nếu trộn độ/radian hoặc đảo gyro để cứu map. Dừng output, sửa convention trước có lực.

### 9.2.1. Đổi P/D bằng chứng trước và sau

Trước khi có một hệ số để thử, cần đo đáp ứng. Trên giá thử **cho phép quay một trục**, fit gần điểm làm việc `dot(omega)≈k_omega*u_eff`, với k_omega [rad/s²/µs], u_eff [µs] từ suy ngược lệnh cuối. Ghi quán tính, tải và bậc tự do của giá thử, đồng bộ dữ liệu và sai số fit; giá thử khóa cứng không đo được slope quay. Nếu lực cản nhỏ hoặc đã được mô hình riêng, chỉ P cho hằng số thời gian gần `tau≈1/(k_omega*Kp)`. Từ tau mục tiêu chọn theo đáp ứng/độ trễ đã đo, tính **ứng viên** `Kp≈1/(k_omega*tau_target)`, rồi phát lại với độ trễ, bộ lọc, PWM, giới hạn và bất định. Ví dụ học: k_omega=0,3 rad/s²/µs, tau_target=0,10 s cho Kp≈33,3 µs/(rad/s); đây chưa là hệ số an toàn cho drone.

Nếu đã có cấu hình bench đạt, bắt đầu từ ID đó. Trước một bước đổi P, tính `delta_u=delta_Kp*e_rate` trên miền error của bài để kiểm dự trữ/giới hạn/slew. D chọn từ dao động sau bước và nhiễu đạo hàm; I thêm sau P/D để xử lý sai lệch kéo dài khi còn khả năng chấp hành. D đang bằng 0 thì phải ghi giá trị tăng có đơn vị, không ghi “tăng 20%”. Quy trình thực hiện và mốc kiểm tra xem chương 12.

![So sánh đáp ứng rate và nhiễu khi đổi P/D](figures/09_rate_tuning.svg)

*Hình 9.2. Dữ liệu mô phỏng của mô hình một trục giả định. Phần trên thấy tăng P làm đáp ứng nhanh hơn nhưng vọt mục tiêu; hai phần dưới phóng to 120 ms thấy tăng D thêm biến động nhanh. Đây là lệnh moment sau giới hạn, chưa là xung/lực/rung motor đo thật.*

Case tính lại bằng [09_rate_case.py](figures/09_rate_case.py), lưu đầy đủ [250 Hz traces](figures/09_rate_traces.csv) và [metrics](figures/09_rate_metrics.json). Mô hình `dot(omega)=0,3*u_applied−0,5*omega`, delay đầu ra 16 ms, dt=4 ms; bước 0→0,5 rad/s lúc 0,10 s; I=0, D trên phép đo với LPF tau=8 ms. Gyro nhiễu là `0,006*sin(2*pi*65*t)+0,003*sin(2*pi*100*t)` rad/s. Lệnh moment giới hạn ±80 µs. P [µs/(rad/s)], D [µs/(rad/s²)]. Toàn bộ hằng số là giả định để học, không fit airframe repo.

| Lượt chỉ đổi một hệ số | P; D | Thời gian tăng 10–90% [ms] | Vọt [%] | D RMS [µs] | RMS biến động lệnh cuối [µs] |
|---|---|---:|---:|---:|---:|
| A: trước chỉnh | 65; 0 | 68 | 0,0 | 0,00 | 0,32 |
| B: tăng P từ A | 125; 0 | 24 | 16,8 | 0,00 | 0,63 |
| C: thêm D nhỏ từ B | 125; 0,5 | 24 | 7,3 | 0,31 | 0,96 |
| D: tăng D từ C | 125; 2,0 | 68 | 0,7 | 1,36 | 2,06 |

Thời gian tăng đo lần vượt 10% và 90% mục tiêu, độ phân giải 4 ms; overshoot dùng peak toàn trace. D RMS và RMS biến động lệnh cuối (đã trừ trung bình) cùng cửa sổ 1,2–2,0 s. Cả bốn lượt có 0/500 mẫu bị giới hạn. B đổi P nhiều để hình thấy rõ; thực tế bước hệ số phải nhỏ và được guard theo phép đo. I=0 còn sai lệch tĩnh, chưa dùng bài này để đánh giá giữ góc lâu dài.

**Quyết định:** B nhanh nhưng dao động sau bước lớn; C giảm vọt với chi phí nhiễu vừa phải. D làm đường tốc độ quay ít vọt nhưng lệnh nhiễu nhanh hơn và thời gian tăng chậm lại; quay về C rồi kiểm nhiễu/cơ khí/bộ lọc trước chỉnh tiếp. C là lựa chọn trong bài học này, chưa là tuning khuyến nghị cho phần cứng.

Phân biệt ba dấu hiệu: **Ringing** là dao động sau bước; **nhiễu do D** là biến động nhanh vẫn còn ở cửa sổ ổn định và tăng theo Kd; **bão hòa** có chênh lệch request−final hoặc giới hạn góc/giới hạn tốc độ đổi rõ. Residual≈0 chỉ cho biết lệnh không bị limiter giảm, chưa loại thiếu lực thật, độ trễ hoặc lỗi hệ cơ điện. Nếu lệnh cuối đúng mà đáp ứng sai, đo nguồn/bộ lực/mount trước.

**Thực hành 9.2 — chọn một bước tuning có lý do.** Đầu vào: generator/CSV trên host; với phần cứng cần G0–G6 đã qua, giá thử có tải/quyền quay xác định cùng guard và đầu ngắt theo G7; kết quả bài này là bằng chứng để chốt G7; không bay tự do để tìm hệ số ban đầu.

1. Chạy generator, tính lại thời gian tăng/đỉnh và RMS đúng cửa sổ; giải thích vì sao không chọn D chỉ từ overshoot.
2. Với giá thử, giữ bước rate/điện áp/tải/bộ lọc giống nhau, ghi ID và gyro thô/P/I/D/final/residual/nhiệt độ ở nhịp log đủ nhanh.
3. Chỉ đổi một hệ số nhỏ đã kiểm dự trữ, so bám lệnh lẫn nhiễu và thời gian; trước thử ghi điều kiện quay về cấu hình cũ.
4. Quay về hệ số trước nếu nhiễu/nhiệt/dao động sau bước/phần dư tăng quá ngân sách; nếu dấu thời gian, nguồn hoặc dấu sai thì sửa module đó trước hệ số.

Đạt khi quyết định có số trước/sau và log đủ nhanh. Sai nếu lấy trạng thái 10 Hz đánh giá nhiễu nhanh hoặc đổi P/D/bộ lọc cùng lúc. Dừng bằng đường dừng/đầu ngắt khi giá thử lỏng, rung/nóng bất thường, chạm giới hạn hoặc mất dữ liệu; giữ phiên lỗi để chẩn đoán.

## 9.3. Mixer suy từ hình học

Motor tại (x_i,y_i), thrust+z_B tạo tau_x=y_iF_i, tau_y=−x_iF_i. Bên trái tăng tạo roll+; trước tăng tạo pitch−. Rotor CW nhìn từ trên tạo phản lực yaw CCW lên khung. Kiểm vị trí/rotation thật, không học thuộc dấu thay phép đo.

![Mixer FLU](figures/09_mixer.svg)

*Hình 9.3. Nhìn từ trên, mũi ở đầu. Mapping đề xuất theo source; pitch+ tăng phía sau. Kiểm GPIO/vị trí/rotation thật ở §5.4.*

```text
m1 = c+r_u-p_u+y_u    FL/CW/GPIO26
m2 = c-r_u-p_u-y_u    FR/CCW/GPIO13
m3 = c-r_u+p_u+y_u    BR/CW/GPIO14
m4 = c+r_u+p_u-y_u    BL/CCW/GPIO27
```

c/r_u/p_u/y_u đều [µs], c chưa là tổng thrust [N]. c=1450, r=10, p=−20, y=5 cho m=(1485;1455;1425;1435) µs: trước tăng vì muốn mũi lên. Suy ngược:

```text
c_eff = (m1+m2+m3+m4)/4
r_eff = (m1-m2-m3+m4)/4
p_eff = (-m1-m2+m3+m4)/4
y_eff = (m1-m2+m3-m4)/4
```

Dùng **final** sau slew/blend; stage trước đó có thể che giới hạn. Host mix/inverse kiểm đại số, chưa đo moment hay phi tuyến PWM→thrust/motor mismatch.

## 9.4. Phân bổ khi thiếu dự trữ và AW từ lệnh cuối

Airborne ưu tiên roll/pitch, rồi yaw, rồi collective. Bounds [L,U] đã đo; L là minimum airborne, chưa nhất thiết pulse_stop. Chặn độc lập từng motor dễ làm mất moment không rõ.

1. Tạo rp=(r−p,−r−p,−r+p,r+p); nếu span(rp)>U−L thì scale r/p cùng tỷ lệ.
2. s=(+1,−1,+1,−1). Giao các interval yaw từ `−(U−L)≤rp_i−rp_j+(s_i−s_j)*y≤U−L`; clip yaw vào giao. Cặp cùng s đã thỏa RP span.
3. `c_low=max_i(L−rp_i−s_i*y)`, `c_high=min_i(U−rp_i−s_i*y)`; clip c vào interval khả thi.
4. Round/clamp, slew/blend theo dt thật; inverse final và log residual. Mất khả năng kéo dài thì giảm demand/LAND.

**Ví dụ:** L=1100, U=1800, c=1750, r=200, p=150, y=100 µs. rp=(50;−350;−50;350), span=700. Yaw 100 còn khả thi; offsets=(150;−450;50;250), c bị buộc thành 1550. Final=(1700;1100;1600;1800), inverse giữ r/p/y nhưng mất collective 200 µs. zPI chưa thể coi đã nhận 1750.

Slew cũng tạo residual: previous=1400 µs, slew=1000 µs/s, dt=4 ms thì mỗi motor chỉ đổi 4 µs dù allocated đòi 1700. Inverse dùng 1404. Phân biệt residual lượng tử hóa nhỏ với authority loss đáng kể bằng tolerance đã đo.

Ground khác: I=0, không tilt boost, giới hạn moment quanh ramp collective; chưa đẩy collective lên để cứu floor. TRANSFER blend từng motor từ ground sang airborne, inverse kết quả. TOUCHDOWN bỏ controller/mixer/boost, mỗi motor chỉ giảm. `allocate()` host chỉ là airborne kernel, chưa là ground/transfer backend.

### Phản hồi collective và XY cùng tầng

Quanh hover đã đo c_hover(V), k_c [µs/(m/s²)]:

```text
c_raw = c_hover + k_c*((g+az_CG_request)/ct-g)
az_fb = ct*(g+(c_eff-c_hover)/k_c)-g
A_eff = g+az_fb
af_fb = A_eff*tan(theta_accepted)
al_fb = -A_eff*tan(phi_accepted)/cos(theta_accepted)
```

ct từ q hiện tại; góc accepted sau cap/slew. az_fb/axy_fb là proxy từ mô hình lệnh, **chưa** là gia tốc đo. Chỉ dùng airborne trong envelope ct/az/thrust slope. XY dùng A_eff từ final collective, chưa dùng A_req khi collective bị giảm. Residual roll/pitch/collective đáng kể ở allocation/slew chặn cộng error I XY; một bool chưa cho biết đầy đủ hướng khả năng lực thật.

### Hai nhịp, mỗi khoảng thời gian cộng một lần

Rate PID 250 Hz cập nhật I sau final với dt_rate. Velocity PI 50 Hz giữ a_raw/e_v giữa tick ngoài. Mỗi interval rate cộng `residual_integral+=(a_fb−a_raw_held)*dt_rate` và lưu cờ mất khả năng chấp hành. Tick ngoài nhận/xóa tổng một lần:

```text
I_next = clip(I + Ki*e_v_held*dt_outer + Kaw*residual_integral, ±Imax)
```

Kvp [1/s], Ki [1/s²], Kaw [1/s], I_a [m/s²]. Mất khả năng thì bỏ phần Ki*e, AW vẫn có thể tháo I. Năm tick 4 ms, a_raw=1,0/a_fb=0,5 m/s² cho residual_integral=−0,01 m/s; Kaw=2/s sửa −0,02 m/s². Error=0,2 m/s, Ki=1/s², dt_outer=20 ms cho +0,004; I đổi −0,016 m/s². Khi authority loss chặn Ki, đổi −0,020. Nhân mỗi tick với dt_outer sẽ cộng thời gian gấp năm. `ResidualWindow` chỉ minh họa cộng/nhận, scheduler/gating còn triển khai riêng.

**Thực hành 9.3 — final inverse và saturation.** Đầu vào: host replay; board không cánh khi scope PWM, log request/allocated/final/inverse/residual.

1. Kiểm ví dụ mixer và allocator/slew; inverse phải từ final.
2. Replay FF biết trước: total=PIDraw+FF, không giới hạn thì residual≈0 trừ quantization.
3. Replay 5×4 ms rồi nhận tại 20 ms; so −0,016 hoặc −0,020 khi Ki bị chặn.
4. Scope từng GPIO; kiểm ESC nhận 200 Hz/3V3. PWM 5 ms và rate 4 ms thêm phase/delay/overwrite vào budget đáp ứng.

Đạt khi final bounds/slew/units khớp backend. Sai nếu I tăng mãi khi collective hụt hoặc lấy inverse trước slew. Dừng bằng stop/đầu ngắt, sửa backend/AW trước thử lực.

## 9.5. Chế độ vận hành quyết định quyền điều khiển

Máy trạng thái (state machine) định quyền PID/observer/output; thao tác khi vào state chỉ chạy một lần. Không bật mọi PID lúc ground hay sau touchdown.

![State machine](figures/09_mode_state.svg)

*Hình 9.4. Các chuyển chính. LAND lặp không vào lại state; KILL/fatal bỏ mọi ramp; touchdown bỏ quyền tăng motor.*

| State | Hành vi/bất biến | Chuyển chính |
|---|---|---|
| BOOT/DISARMED | stop trước sensor/network; phiên mới; reset I; không tự ARM | ARM rõ→PREARM |
| PREARM | kiểm ID/axes/voltage/link/calibration/timing, flat/stationary; auto cần range/flow verified | xác nhận liên tục→ARMED_IDLE; xấu→DISARMED/WHY |
| ARMED_IDLE | lưu W/origin/h_ground một lần; spool giới hạn; I=0 | TAKEOFF rõ; timeout/LAND/linkloss→stop |
| TAKEOFF_GROUND | h_sp=bottom hiện tại, vz_sp=0, I=0, no boost; ramp/moment giới hạn | lift confirmed→TRANSFER; no lift/unsafe→abort |
| TAKEOFF_TRANSFER | giữ q/z/vz/origin; preload từ effective; mở odometry eligible | tăng dần h_sp/quyền điều khiển→ALT_HOLD |
| ALT_HOLD | height, level/yaw tương đối; XY khi eligible | chế độ chọn/health hoặc LAND |
| LOCAL_HOLD | p_sp origin cố định; velocity/position trong quality/duration/bounds | flow/gap/budget xấu→level dần+LAND |
| LAND | lưu bottom h_sp lần đầu; giảm cao có giới hạn/êm; XY damping khi khỏe | approach/touchdown guards→TOUCHDOWN |
| TOUCHDOWN | latch, không PID/boost/mixer; từng motor chỉ giảm | stop→DISARMED |
| FAULT_LATCH | KILL hợp lệ/fatal IMU/nonfinite/extreme: stop ngay | reset, phiên mới và kiểm rõ |

Lift/contact không chỉ một height threshold: dùng demand, range change/velocity, debounce/contact/geometry. Đo h_bottom_ground vì đáy có thể cao hơn chân đáp. Ramps/timeouts/thresholds cần đo. ANCHORED chỉ khi extension chương 11 được kiểm, chưa tự enable từ enum.

**Health khác eligibility:** flow_data_ok dựa status/age/quality/model verified; xy_control_eligible thêm airborne/height/mode/bounds. Spool 3 s với flow khỏe: loss timer=0 dù XY bị chặn. WHY_HEIGHT_NOT_ELIGIBLE khác WHY_FLOW_LOST. Production không reset timer từ heartbeat invalid hoặc publish mới của cached sample.

**LAND lặp:** lần đầu lưu timestamp/phase/trajectory/preload; lần sau chỉ ACK, chưa reset elapsed/I/target/phase. Có thể nâng severity, không khởi tạo lại đường hạ. Reset timeout mỗi packet có thể làm LAND không kết thúc.

**Touchdown chỉ giảm:** `stop≤final_i_next≤final_i_previous` từng motor. Latch bỏ đường PID/boost/mixer; collective giảm chưa bảo đảm từng motor giảm. `TeachingModes` kiểm bất biến, chưa mô phỏng dynamics contact.

## 9.6. Emergency và failsafe

Lệnh thường qua queue hữu hạn. Callback KILL kiểm packet nhỏ với peer/length/magic/version/CRC/session/command, rồi release-store atomic kill_latched riêng. Rate tick acquire-load **trước** PID/allocator; stop bỏ slew. Queue thường đầy chưa làm rơi KILL. Sau callback hợp lệ, stop chậm nhất một period 4 ms+jitter đã đo; radio delivery/delay chưa được bảo đảm, cần đầu ngắt vật lý. Heartbeat/lệnh thường không xóa latch.

Host `TeachingModes` giả định packet đã validate/bool Python. Board phải dùng đúng callback API, validation bounded, memory ordering và scope latency; host PASS chưa chứng minh thời gian thực.

Threshold đề xuất ban đầu: heartbeat 20 Hz/linkloss 0,5 s; range/flow fresh 50 ms, invalid 0,10 s thì LAND, reacquire 0,2 s; coast≤0,10 s; IMU age>8 ms fatal. Chốt sau đo loaded schedule, chưa nới để che backlog. Reorder nav 10 ms không trì hoãn IMU.

| Lỗi | Ground | Airborne |
|---|---|---|
| Link loss | abort/stop | LAND nếu height/attitude còn tốt; không tự resume |
| Flow loss/gap/scale xấu | chặn auto-flight | chặn cộng error I XY, level dần rồi LAND |
| Range loss | chặn TAKEOFF | XYoff; aligned baro đủ confidence mới LAND tạm |
| BMP xấu/range tốt | báo giảm chất lượng | giữ range; policy có thể LAND |
| Cả hai nguồn height mất | abort | coast ngắn; blind descent giới hạn chỉ khi attitude/path đã thử; hết budget stop |
| IMU mất/nonfinite | stop/latch | stop ngay/latch vì chưa biết tư thế để hạ có điều khiển |
| Battery low/sag | chặn ARM | LAND theo ngưỡng chemistry/cell/load đã đo |
| Saturation/tilt kéo dài | abort | giảm demand/LAND nếu còn điều khiển; extreme fatal stop |
| Deadline miss | chặn prearm | một miss giữ I; lặp thì LAND nếu state còn tốt; fatal age stop |
| KILL | stop ngay | stop ngay, mất thrust có thể rơi; operator chủ ý |

Không giữ lastPWM vô hạn hoặc gọi ramp khi mất IMU là hạ có điều khiển. PWM_at_stop xác nhận lệnh điện, chưa chứng minh rotor dừng; chờ/quan sát spin-down trước lại gần.

**Thực hành 9.4 — replay mode trước có lực.** Đầu vào: host rồi firmware không cánh; event log session/seq/state/phase/WHY/time/final4.

1. Flow khỏe, ground spool>2 s: XY chặn nhưng không FLOW_LOST.
2. Lặp ARM/TAKEOFF, phiên cũ: không duplicate entry. LAND lặp giữ first timestamp/trajectory/I.
3. Queue thường đầy, valid KILL vẫn tới slot: scope next-tick stop bỏ slew. CRC/session sai chưa là KILL hợp lệ.
4. Touchdown với attitude demand cố tăng: từng motor chỉ giảm; LAND lặp không mở mixer.
5. Replay loss/deadline/nonfinite/reset/wrap ở output stop; kiểm WHY/severity/latch/config gates.

Đạt khi invariant/time/output đúng và KILL latency board được đo. Sai nếu flow khỏe abort, LAND reset timer hoặc output tăng sau touchdown. Dừng bằng stop/nguồn lực, sửa safety path trước bay.

## 9.7. Theo dõi một chu kỳ đầy đủ

Ví dụ hover gần phẳng, LOCAL_HOLD khỏe: h_bottom=0,90 m, vz_CG=0, p_W=(0,0), q identity, gyro=(0,0,0), target origin; v_W=(+0,30;−0,10) m/s. I/D history/trim/FF=0. Gain học: Kvp_xy=1/s, Kangle=5/s, Kp_rate=100 µs/(rad/s), Ki_rate=20 µs/rad, Kaw_rate=2/s, c_hover=1450 µs, k_c=20 µs/(m/s²), bounds 1100–1800 µs. Caps/slew chưa tác động; dt_rate=4 ms, dt_outer=20 ms.

| Stage | Kết quả | Kiểm |
|---|---|---|
| Safety/snapshot | KILL=false; data/eligibility/bounds tốt | safety trước control, snapshot nhất quán |
| XY PI | e_v=(−0,30;+0,10) → a_W=(−0,30;+0,10) m/s² | velocity/accel caps |
| Z | h_sp=h_bottom, v_rot=0 → az_req=0 | velocity inner tại CG |
| Gia tốc→góc | phi≈−0,010189 rad (−0,584°), theta≈−0,030572 rad (−1,752°) | tổng tilt dưới 5° đề xuất |
| Angle P | p_sp≈−0,050943; q_sp≈−0,152858 rad/s | rate/slew caps |
| Rate/collective | r≈−5,0943; p≈−15,2858; y=0; c=1450 µs | ct=1, proxy units |
| Mixer/round | allocated≈(1460,191;1470,380;1439,809;1429,620) → final=(1460;1470;1440;1430) µs | inverse sau round |
| Inverse | c=1450, r=−5, p=−15, y=0 µs | residual r≈+0,0943, p≈+0,2858 µs trong tolerance lượng tử hóa |
| AW | Iroll≈−0,003321; Ipitch≈−0,009943 µs; az_fb=0, A_eff=9,81 | af_fb=−0,30/al_fb=+0,10 nên XY residual=0; outer nhận window một lần |
| Output/log | final4 + time/terms/inverse/WHY | PWM 200 Hz có thể chưa phát xung mới |

Flow mất: bỏ nhánh LOCAL_HOLD khỏe, chặn error I XY/hạ cấp LAND. KILL: bỏ control/allocator, stop ngay. Final mất collective/roll-pitch đáng kể: inverse stage mới và authority bit chặn Ki XY. Log mode/health/final cùng lúc để giải thích đúng nhánh.

## 9.8. Tự kiểm tra và đáp án

1. Pitch+ tăng motor nào? **Sau M3/M4; trước tăng tạo pitch−.**
2. c_req=1750, inverse final=1550: zAW dùng gì? **1550 để suy az_fb bằng mô hình local đúng.**
3. Năm residual tick dùng dt nào? **dt_rate mỗi tick; outer nhận tổng một lần, error Ki dùng dt_outer.**
4. FF10+PID20, final30 không limit: residual? **0.**
5. LAND lần hai capture target mới? **Không; giữ timestamp/phase/trajectory/I, ACK hoặc tăng severity.**
6. Collective giảm đủ chứng minh touchdown? **Không; từng final_i chỉ giảm, bỏ mixer.**
7. Queue đầy được rơi KILL? **Không; slot atomic riêng, next tick bỏ slew. Radio delivery vẫn có giới hạn.**
8. Ground chưa height eligible, flow khỏe: timer loss tăng? **Không; health riêng eligibility.**


# Chương 10. Giữ khoảng hở đáy 80–100 cm

Giữ cao độ cần đo đúng điểm đáy, biết vận tốc đứng và đổi yêu cầu gia tốc thành lực đẩy mà motor có thể tạo ra. Cùng một xung PWM có thể cho lực khác khi điện áp pin giảm; khi drone nghiêng, phần lực hướng lên cũng giảm. Vì vậy hãy kiểm hình học, bộ quan sát và mô hình lực đẩy trước khi chỉnh hệ số điều khiển.

Trước ARM, chọn giá trị đặt trong 0,80–1,00 m; bài tích hợp dùng 0,90 m. Đây là miền mục tiêu, không phải dung sai. Tiêu chí nghiệm thu đề xuất cho đoạn đã ổn định 30 s là RMS sai số cao độ ≤0,05 m và p95 sai số tuyệt đối ≤0,10 m, đo bằng tham chiếu độc lập. Thời gian thử thực tế còn phải nằm trong ngân sách độ trôi ở chương 11.

## 10.1. Nội bộ đúng 0,90 m nhưng đáy thấp 8 cm

Nếu vòng kín so khoảng cách thô với 0,90 m, cảm biến cao hơn đáy 8 cm sẽ khiến đáy chỉ ở 0,82 m. Tăng P vẫn không sửa được vì sai số mà bộ điều khiển nhìn thấy bằng 0. Cần sửa mốc đo trước.

Với sàn ngang và tia cảm biến theo −z_B, dùng tư thế và vận tốc quay tại cùng thời điểm đo hiệu dụng để tính:

```text
ct = R_WB[2,2] = cos(phi)*cos(theta)
h_sensor = range_m*ct
z_CG_measure = h_sensor − e_z^T*R_WB*r_sensor_B
h_bottom = z_CG + e_z^T*R_WB*r_bottom_B
v_rot_bottom = e_z^T*R_WB*(omega_B cross r_bottom_B)
vz_bottom = vz_CG + v_rot_bottom
```

Các khoảng cách và vector r dùng mét; vận tốc quay dùng rad/s, vận tốc tịnh tiến dùng m/s; e_z=(0,0,1). Trong FLU, r_sensor_B đi từ CG tới gốc quang học của cảm biến, r_bottom_B đi từ CG tới điểm đáy. Nếu hướng tia lệch so với thân, dùng công thức vector tổng quát ở chương 8 §8.2. Lấy giá trị 0 khi đặt trên sàn không tự xác định được các khoảng lệch này.

**Thực hành 10.1 — hình học và bộ quan sát G4.** Chuẩn bị giá thử không cánh, thước đứng hoặc video đồng bộ và sàn phẳng. Log cần khoảng cách thô, trạng thái/số thứ tự mẫu, t_sample/receive, q/rates tại thời điểm đo, các vector lệch và h_bottom từ tham chiếu. Ví dụ tổng hợp dùng r_sensor_z=−0,02 m, r_bottom_z=−0,10 m: range 0,98 m → z_CG 1,00 m → khoảng hở đáy 0,90 m.

1. Đánh dấu điểm đáy, đo h_bottom_ground và các vector lệch từ CG. Giữ ba độ cao trong miền hoạt động, so thước với khoảng cách thô và khoảng hở đáy đã đổi.
2. Sai số gần hằng theo độ cao gợi ý lỗi khoảng lệch hoặc mốc tham chiếu; sai theo tỉ lệ gợi ý lỗi đơn vị hoặc hệ số tỷ lệ. Giữ độ cao rồi nghiêng nhỏ để kiểm hướng tia và phép chiếu cosine. Sửa hiệu chuẩn/hình học, giữ PID.
3. Khi hình học đúng, di chuyển giá thử với tham chiếu đồng bộ. Phát lại **cùng dữ liệu thô** qua vài băng thông bộ quan sát; giữ điều kiện nhận mẫu và thời gian mẫu cố định. So nhiễu đứng yên, sai số khi chuyển động và độ trễ, không chỉ độ mượt.
4. Thử mẫu lặp, mẫu mất và mẫu đến muộn; mỗi phép đo chỉ cập nhật một lần. Khoảng mất mẫu vượt giới hạn cấu hình phải dẫn tới đánh giá sức khỏe và quy trình nhận lại dữ liệu; không cắt dt thành một khoảng ngắn giả.
5. Kiểm ở độ cao/góc chưa dùng để chỉnh. Nếu sai số lệch còn đổi theo góc, hoặc tuổi mẫu/dữ liệu tồn đọng chưa rõ, dừng G4 và giữ vòng cao độ tự động tắt. Hoàn tác thay đổi bộ lọc; sửa cách lắp, driver hoặc ghép thời gian trước.

Bộ quan sát alpha-beta lưu z/vz tại CG:

```text
dt_m = t_sample_new − t_h
prediction = z_CG + vz_CG*dt_m
residual = z_CG_measure − prediction
lambda = exp(−omega_z*dt_m)
alpha = 1 − lambda²; beta = (1 − lambda)²
z_CG = prediction + alpha*residual
vz_CG = vz_CG + beta/dt_m*residual
```

omega_z [1/s], alpha/beta vô thứ nguyên. Ví dụ z=1,000 m, vz=0,020 m/s, dt=0,010 s, phép đo=1,0102 m, omega_z=10 1/s: dự đoán=1,0002 m, phần dư=0,0100 m, alpha≈0,18127, beta≈0,009056; sau cập nhật z≈1,002013 m, vz≈0,029056 m/s. Tăng băng thông làm giảm trễ nhưng truyền thêm nhiễu. Điều kiện kiểm phần dư không được liên tục loại chuyển động có gia tốc thật chỉ vì nó khác mô hình vận tốc không đổi.

![Kiểm mốc đáy, bộ quan sát và lực đẩy](figures/10_tuning_height_thrust.svg)

*Hình 10.1. MINH HỌA — dữ liệu giá thử tổng hợp. A: sửa hình học xóa sai lệch 8 cm. B: cùng dữ liệu thô qua hai omega_z, tham chiếu làm rõ độ trễ. C–D: khớp lực đẩy tại đúng điện áp thay đổi cả lệnh hover và độ dốc. Các đường không chứng minh hệ số điều khiển hoặc mô hình khung thật đã được kiểm khi bay.*

Trong [tuning_height.csv](examples/tuning_height.csv), tham chiếu giữ 0,90 m tới 1 s rồi dao động ±0,04 m tại 0,7 Hz; nhiễu thô là 0,003·sin(2π·17t) m, dt=0,01 s. Dùng raw range làm khoảng hở đáy cho sai số trung bình 0,080 m; sau sửa hình học, sai số trung bình của phép đo thô gần 0. Phát lại toàn 0–7 s với omega_z 4 và 20 cho RMS sai số lần lượt khoảng 0,013453/0,001263 m. Đây là so sánh trên cùng tín hiệu tổng hợp, chưa chọn băng thông cho drone; dữ liệu thật còn cần kiểm nhiễu đứng yên, độ không chắc và sai số đồng bộ.

**Sửa ở đâu:** hình học trong calibration/manifest, thời điểm đo trong mtf_driver, omega và điều kiện nhận mẫu trong navigation. Các trường mẫu tương ứng là r_sensor_B_m, r_bottom_B_m, observer_omega_z_s_inv và latency_clock_map_and_uncertainty. Chỉ giữ thay đổi sau khi phép kiểm độc lập ở nhiều độ cao/góc đạt; không chép số minh họa vào cấu hình.

## 10.2. Từ độ cao tới vận tốc rồi gia tốc

Vòng cao độ P yêu cầu tốc độ lên/xuống; vòng vận tốc PI yêu cầu gia tốc CG. Giới hạn giá trị và tốc độ đổi giúp quỹ đạo đặt nằm trong khả năng chấp hành.

```text
vz_bottom_sp_raw = K_pos_z*(h_bottom_sp − h_bottom)
vz_bottom_sp = asymmetric_limit_and_slew(vz_bottom_sp_raw)
vz_CG_sp = vz_bottom_sp − v_rot_bottom
e_v = vz_CG_sp − vz_CG
az_raw = K_vp*e_v + I_a + az_feedforward
```

K_pos_z/K_vp [1/s], Ki của vòng vận tốc [1/s²], I/az [m/s²]. Tốc độ lên/xuống có giới hạn riêng; giới hạn đổi vận tốc bằng acceleration limit×dt_outer. Ví dụ minh họa: mục tiêu đáy 0,90 m, đo được 0,84 m, K_pos=1,5 1/s → vz_bottom_sp=0,09 m/s. v_rot_bottom=0,01 m/s → vz_CG_sp=0,08 m/s; vz_CG=0,02 m/s, K_vp=2 1/s và I=0,02 m/s² → az_raw=0,14 m/s². Đây là bài tính, không phải bộ hệ số ban đầu.

**Hệ số đầu tiên đến từ đâu?** Sau hiệu chuẩn lực đẩy và đo đáp ứng thực, nếu gần hover, gia tốc thật bám yêu cầu với hệ số gần 1, có thể dùng mô hình lý tưởng vdot≈az_request. Với vòng vận tốc chỉ P, vdot=K_vp·(v_sp−v), nên hằng số thời gian dự kiến tau_v≈1/K_vp. Quan hệ này tạo **hệ số dự kiến để kiểm trên máy tính** từ tau_target bạn chọn theo đáp ứng, độ trễ, bộ lọc và PWM đã đo. Phát lại cả độ trễ L và độ không chắc, rồi thử trên giá có giới hạn và đường dừng đã xác minh. Mô hình lý tưởng chưa gồm trễ motor, lực cản, nhiễu và các giới hạn; hệ cơ điện không gần mô hình này thì phải khớp mô hình riêng. Tần số chạy danh định 250/50 Hz không phải băng thông đã đo.

Khi vòng vận tốc đã nhanh và ổn trong miền thử, hdot≈K_pos_z·(h_sp−h), nên tau_h≈1/K_pos_z gợi ý hệ số cho vòng cao độ chậm hơn. Hướng dẫn tách băng thông 3–5 lần trong DESIGN hỗ trợ chọn vùng thử, không bảo đảm ổn định. Một bước đổi P vận tốc làm yêu cầu gia tốc đổi Δaz=ΔK_vp·e_v; dùng miền sai số đã đo để kiểm giới hạn, dự trữ và tốc độ đổi trước thử. Không suy bộ hệ số bay chỉ từ khối lượng hoặc số ví dụ.

**Thực hành 10.2 — vận tốc trước, cao độ sau G8.** Cần G4/G6/G7 đạt, tư thế được điều khiển tốt, XY tắt, tham chiếu cao độ đồng bộ, miền thử và đường dừng rõ.

1. Kiểm dấu bằng phát lại, sau đó thử hệ số P dự kiến với v_sp nhỏ có giới hạn. So vz tham chiếu/ước lượng, az_raw, c_eff và phần dư.
2. Chỉ thêm I khi bám lệnh, độ trễ và dự trữ đã tốt nhưng còn sai lệch lúc ổn định. Thiếu lực hoặc sụt áp kéo dài cần quay lại kiểm hệ cơ điện, không tăng Ki.
3. Vòng vận tốc đã kiểm thì bật P cao độ; tăng dần giá trị đặt từ độ cao hiện tại, mở rộng miền thử theo từng mốc tới 0,80–1,00 m.
4. Mỗi lượt chỉ đổi một nhóm. Nếu tham chiếu dao động/vượt miền thử, nguồn đo/điện áp xấu hoặc đầu ra cuối thiếu kéo dài, dừng theo chính sách và hoàn tác. Dữ liệu chỉ ra độ trễ thì quay G4; tư thế/dự trữ thì quay G7. Lặp cấu hình gốc để xác nhận trước bước tiếp.

## 10.3. Đo c_hover và k_c từ giá đo lực đẩy

Phần bù biết trước (feedforward) tạo lực nền để PI chỉ sửa phần nhỏ. c_hover(V) là lệnh lực đẩy chung hiệu dụng cân mg khi gần phẳng tại điện áp đã đo. k_c=dc/daz_CG [µs/(m/s²)] là độ dốc cục bộ quanh hover.

**Thực hành 10.3 — giá đo lực đẩy G7.** Chuẩn bị giá có bảo vệ và gá đúng tải, đúng motor/ESC/cánh, cân toàn bộ khối lượng, logger lực/dòng/điện áp và đường dừng đã kiểm. Số dưới là **tổng lực bốn motor** tại cùng lệnh chung, không phải lực một motor. Nếu đo riêng, cộng bốn đường cong tại cùng xung/điện áp và tính cả độ không chắc, sai khác motor. Không nhân bốn lực của một motor bất kỳ rồi coi là khung thật đã xác minh. Cân trả kgf phải đổi T_N=9,80665·T_kgf; số gram trên cân chưa tự là N.

1. Ghi cánh/khối lượng/Vbat/nhiệt độ, đo điểm 0 và hệ số tỷ lệ của phép đo lực. Đo ít nhất ba điểm gần mg ở điện áp cố định; lấy cả chiều tăng/giảm sau khi đã ổn định. Không khớp độ dốc từ giai đoạn motor đang tăng tốc.
2. Khớp T_total=slope·c+intercept [N]. Hover nằm **trong** khoảng đo thì c_hover=(m·g−intercept)/slope, k_c=m/slope. Độ dốc/điện áp/lực không đáng tin thì dừng; không ngoại suy hover ngoài các điểm đo.
3. Lặp tại các điện áp cần dùng. Ghi độ không chắc, chênh lệch khi tăng/giảm lệnh, dòng/nhiệt/dự trữ và khoảng đo. Mô hình phi tuyến rõ thì thu hẹp khoảng hoặc xem lại cách đổi lệnh thành lực.
4. Đưa đường cong đã đo vào board_config/manifest và phép đổi lệnh lực chung trong controllers; giữ vòng rate, bộ quan sát và các hệ số ở lượt này. Đổi cánh/khối lượng/nguồn phải đánh giá lại.
5. Kiểm điểm lực chưa dùng để khớp, rồi kiểm trạng thái ổn định bằng tham chiếu sau các mốc thử. Giá rung, điện áp sụt, dòng hoặc nhiệt vượt định mức thì dừng/ngắt và quay nguồn/cơ khí. Khớp sai thì hoàn tác đường cong, không tăng I để bù.

| Dataset tổng hợp, m=0,60 kg | c [µs] | T_total [N] | Kết quả fit |
|---|---|---|---|
| Vbat 11,4 V | 1440 / 1450 / 1460 | 5,586 / 5,886 / 6,186 | slope=0,030 N/µs; c_hover=1450 µs; k_c=20 |
| Vbat 10,8 V | 1452 / 1462 / 1472 | 5,616 / 5,886 / 6,156 | slope=0,027 N/µs; c_hover=1462 µs; k_c≈22,22 |

Dùng g=9,81 m/s² cho bài: mg=5,886 N. Ở 11,4 V, ΔT=0,60 N khi Δc=20 µs, nên k_c=0,60/0,030=20 µs/(m/s²). Khung phẳng, az_request=0,14 m/s² → c_raw=1452,8 µs. Cùng yêu cầu tại 10,8 V cho 1465,11 µs. Các số tổng hợp nằm trong [tuning_thrust.csv](examples/tuning_thrust.csv); không phải số đo motor của bạn.

```text
c_raw = c_hover + k_c*((g+az_request)/ct − g)
az_feedback = ct*(g+(c_eff−c_hover)/k_c) − g
```

Bù lực khi nghiêng chỉ dùng lúc đã rời sàn, ct đủ lớn và góc/gia tốc trong giới hạn; không chia toàn xung 1000–2000 theo cos. az_feedback là **gia tốc suy từ lệnh cuối theo mô hình**, không phải gia tốc đo thật. Cấu hình mẫu cần số đo ở c_hover_vs_voltage_us, k_c_us_per_m_s2 và thrust_current_thermal_headroom; phép khớp trên máy tính chưa xác minh độ trễ động của motor.

## 10.4. Chống tích phân quá mức, chuyển chế độ và mất nguồn đo

Vòng đứng lấy c_eff bằng phép suy ngược **đầu ra cuối** sau phân bổ, giới hạn và giới hạn tốc độ đổi. Phần dư gia tốc được cộng với đúng đơn vị:

```text
residual_integral = sum((az_feedback−az_raw_held)*dt_rate)    [m/s]
I_a_next = clip(I_a + K_vi*e_v*dt_outer + K_aw*residual_integral, ±Imax)
```

K_aw [1/s], I [m/s²]. Vòng ngoài đọc và xóa tổng phần dư đúng một lần. Khi mất quyền chấp hành, chặn tích phân sai số theo chính sách; nhánh tính ngược vẫn có thể tháo I. Ví dụ az_raw=0,30 m/s², gia tốc suy được=0,10 m/s² trong 20 ms: residual_integral=−0,004 m/s; K_aw=4 1/s cho ΔI=−0,016 m/s². Không nhân dt_outer ở từng nhịp vòng trong.

![Vòng đứng](figures/10_height_loop.svg)

*Hình 10.2. Bộ quan sát làm việc tại CG, vòng cao độ so điểm đáy; giá trị đặt vận tốc chuyển về CG trước PI. Lệnh lực chung cuối trả gia tốc suy đúng đơn vị cho AW.*

Khởi tạo đóng góp I (preload) từ đầu ra hiện tại giúp chuyển chế độ êm:
I_preload=clip(az_from_current_output−K_vp·e_v−az_feedforward, ±Imax).
Ví dụ c_eff=1452 µs, c_hover=1450 µs, k_c=20 µs/(m/s²), ct=1 → az_current=0,10 m/s²; K_vp=2 1/s, e_v=0,03 m/s → I_preload=0,04 m/s². Mô hình hệ cơ điện và điện áp phải hợp lệ; vẫn giữ giới hạn và chuyển dần quyền điều khiển.

**Phép kiểm đối chiếu G6/G11:** dùng bài phát lại/thử không cánh đầy đủ ở [chương 9](#chuong-9-ieu-khien-tu-the-phan-bo-motor-va-che-o-van-hanh), với trạng thái/chế độ/WHY, nguồn đo/độ tin cậy/tuổi mẫu, yêu cầu/đầu ra cuối và sự kiện. Kiểm thêm vòng đứng: rời sàn vẫn giữ q/z/vz; preload và tăng dần lệnh; phần lực mất do phân bổ/tốc độ đổi được phản hồi bằng đơn vị gia tốc. Các điều kiện chung phải giữ là sức khỏe dữ liệu khác quyền sử dụng, origin lưu một lần, LAND lặp không khởi động lại, mỗi motor chỉ giảm sau touchdown và KILL đi qua đường riêng, bỏ giới hạn đổi thông thường. Sai thì chặn bài có lực, sửa modes/safety hoặc allocator/output; mã host không thay máy trạng thái đầy đủ trên firmware.

| Nguồn đo/lỗi thử riêng | Hành vi phải xác nhận |
|---|---|
| Range tốt, BMP xấu | Tiếp tục dùng range theo chính sách; không bỏ range tốt |
| Mất range, baro đã căn mốc đủ tin cậy | Giữ cố định khoảng bù, tắt XY, LAND tạm; không tiếp nhiệm vụ |
| Mất range, baro trước đó không đồng thuận | Mẫu baro mới chưa đủ chứng minh nguồn dự phòng dùng được |
| Mất cả hai nguồn cao độ | Dự đoán ngắn/hạ không có phép đo chỉ trong giới hạn đã kiểm |
| Mất IMU/giá trị không hữu hạn | Dừng ngay và chốt lỗi; mất tư thế không phải LAND có kiểm soát |
| Range trở lại | Xác nhận rồi chuyển dần; không nhảy lệnh hoặc đặt lại origin tùy tiện |

Giới hạn tuổi mẫu và thời gian chờ đề xuất trong DESIGN phải được đo khi hệ thống chịu đầy đủ tải trước khi chọn cấu hình thật. Baro đã căn mốc không là tham chiếu độc lập; mất range cũng mất hình học để đổi flow thành vận tốc. Dừng thử tự động nếu chính sách mất dữ liệu chưa kiểm. Thử lỗi có lực chỉ sau phát lại/thử bàn và trong miền đã xác minh.

## 10.5. Tự kiểm tra

1. Cảm biến cao hơn điểm đáy 8 cm, range 0,90 m khi phẳng thì khoảng hở đáy bao nhiêu? **0,82 m; sửa hình học, không tăng P.**
2. Độ dốc 0,025 N/µs, khối lượng 0,50 kg cho k_c? **20 µs/(m/s²), cục bộ tại điện áp/khoảng đo.**
3. Rời sàn có đặt vz=0? **Không; giữ bộ quan sát, khởi tạo thời gian odometry rồi preload/chuyển dần lệnh.**
4. Bộ quan sát càng mượt càng tốt? **Phải so cả nhiễu thô và độ trễ so với tham chiếu chuyển động.**
5. K_vp=1/tau có cấp hệ số bay không? **Chỉ tạo hệ số dự kiến trên mô hình lý tưởng đã đối chiếu hệ cơ điện; còn cần kiểm độ trễ/độ không chắc và giá thử.**

Theo [DESIGN.md](DESIGN.md) §4–6, §8–10. [Công cụ trên máy tính](examples/tuning_workbench.py) dùng CSV đã giải mã/đồng bộ; cách chạy với dữ liệu của bạn ở chương 12.


# Chương 11. Giữ vị trí ngang và giới hạn trôi

Drone đúng cao độ vẫn có thể trôi. Hãm cần biết vận tốc; quay về cần biết vị trí so với một mốc. MTF đo chuyển động ảnh, kết hợp khoảng cách tới sàn để suy vận tốc. Tích phân tạo vị trí tương đối (odometry), nhưng độ lệch, hệ số tỷ lệ, hướng yaw và khoảng mất mẫu làm nó khác vị trí thật. Chương này xây LOCAL_HOLD trong thời lượng có thể kiểm chứng; giữ theo mốc phòng lâu hơn cần nguồn mốc ngoài (anchor).

## 11.1. Đi 20 cm mà ước lượng chỉ đi 16 cm

Flow thô theo cm/s tại 1 m chưa phải vận tốc CG. Cần đổi đúng trục/hệ số tỷ lệ, dùng độ cao tại cùng mẫu và bù chuyển động quay:

```text
u = S_flow*(raw_flow−raw_bias)*0.01 / 1.0m        [1/s]
u_trans = u − K_rot*omega_B                       [1/s]
v_sensor_B_xy = h_sensor_sample*u_trans           [m/s]
v_CG_B_xy = v_sensor_B_xy − (omega_B cross r_sensor_B)_xy
```

S_flow là ma trận 2×2 gồm dấu đổi trục và hệ số tỷ lệ, vô thứ nguyên. K_rot là ma trận 2×3 có đơn vị 1/rad; omega [rad/s], h_sensor/r [m]. Dùng **độ cao cảm biến của chính mẫu**, không dùng độ cao đáy, giá trị đặt hoặc range EMA bị trễ. Nếu đầu ra đang dùng đã được chứng minh bù quay nội bộ thì K_rot có thể bằng 0 để tránh bù lần hai; repo chưa có bảo đảm ấy. Chưa xác minh bù quay thì chặn LOCAL_HOLD.

**Thực hành 11.1 — dấu, tỷ lệ và bù quay G5.** Chuẩn bị giá thử không cánh, ray/thước hoặc video đồng bộ; ghi điều kiện vân sàn/ánh sáng. Range/q/rates phải cùng thời điểm đo. Log cần flow thô x/y, trạng thái/chất lượng/số thứ tự, h_sensor, thời điểm hiệu dụng, gyro đã hiệu chỉnh, vận tốc tham chiếu tại CG và r_sensor. Gyro phải dùng cùng phép sửa độ lệch với bộ ước lượng tư thế.

1. Giữ cả khung đứng yên: đo độ lệch/nhiễu thô sau ổn định nhiệt; vận tốc tham chiếu và vận tốc quay phải trong dung sai đã đo. Không học chuyển động thật thành mức 0.
2. Tịnh tiến trước và trái, không quay; đo đường/thời gian/độ cao rồi đi-về. Khớp ánh xạ/hệ số tỷ lệ từ hai hướng độc lập, lặp ở nhiều độ cao. Sai theo tỉ lệ quãng đường thì kiểm tỷ lệ/độ cao; sai số sau đi-về tăng theo thời gian thì kiểm độ lệch.
3. Quay quanh gốc quang học để cảm biến không tịnh tiến; khớp K_rot từ vận tốc quay dương/âm trên từng trục. CG có thể chuyển quanh điểm quay, nên tham chiếu phải theo đúng điểm.
4. Quay quanh CG để kiểm cả K_rot và vector lệch cảm biến. Thêm nâng/hạ, nghiêng nhỏ để kiểm sự ghép giữa các chuyển động. Đánh giá bằng lượt **chưa dùng để khớp**, đồng bộ độ trễ trước khi so.
5. Sửa S_flow/K_rot/độ lệch/r_sensor trong calibration và driver/ánh xạ thời gian nếu cần; giữ hệ số XY và vùng chết. Sai tỷ lệ theo độ cao, vận tốc giả do quay, mất/tồn đọng mẫu hoặc mô hình 2D vượt ngân sách sai số thì dừng G5, giữ LOCAL_HOLD tắt. Kiểm lại ở độ cao/hướng/điều kiện chưa dùng để chỉnh.

Hai lượt không quay có r_j=(raw_j−bias)·0,01/1 m và b_j=v_ref_sensor_j/h_sensor, đều [1/s]. Ghép các vector thành cột: R_raw=[r_1 r_2], B_ref=[b_1 b_2], rồi S_flow=B_ref·inverse(R_raw). Hai hướng đồng tuyến không đủ; nhiều lượt dùng bình phương tối thiểu rồi kiểm bằng lượt độc lập, không chỉ nhìn phần dư trên dữ liệu dùng để khớp.

**Ví dụ tổng hợp có thể tính lại:** bias raw=(1,−2). Tại h_sensor=0,80 m, đi trước 0,20 m/s cho raw−bias=(0,20); đi trái 0,20 m/s cho (−25,0). B_ref=[[0.25,0],[0,0.25]], R_raw=[[0,−0.25],[0.20,0]], nên S_flow=[[0,1.25],[−1,0]]. Nếu chỉ đổi trục mà dùng scale=1, vận tốc trước thành 0,16 m/s, thấp 20%. Giữ đều 1 s sẽ ước lượng 0,16 m khi thước đo 0,20 m; tăng P vị trí không sửa đơn vị phép đo.

Đo mỗi cột K_rot bằng quay quanh gốc quang học cố định:
K_rot[:,j]=(u_plus−u_minus)/(omega_j_plus−omega_j_minus).
Ví dụ pitch ±0,4 rad/s cho u_x ±0,20 1/s → K_xq=0,5 1/rad. Đo cả hai thành phần flow cho roll/pitch/yaw, lặp vận tốc quay/độ cao. Ma trận cố định không mô tả được miền hoạt động thì thu hẹp miền hoặc xem lại mô hình.

**Phân biệt điểm quay:** r_sensor=(0.05,0,-0.02) m, pitch +0,4 rad/s cho omega×r=(-0.008,0,-0.020) m/s. Quay quanh gốc quang học: sau bù K_rot, v_sensor_xy≈0 nhưng v_CG_x=+0,008 m/s vì CG chuyển quanh điểm quay. Quay quanh CG: v_sensor_x=−0,008 m/s; phần chuyển động ảnh do quay là u_x=0,5·0,4=0,20 1/s, nên tổng u_x=−0,008/0,80+0,20=0,19 1/s. Trừ K_rot rồi nhân độ cao cho v_sensor_x=−0,008 m/s; trừ phần omega×r → v_CG_x≈0. Không kết luận mọi phép quay tại chỗ đều có vận tốc CG bằng 0.

![Hiệu chuẩn XY và giới hạn độ trôi](figures/11_tuning_xy.svg)

*Hình 11.1. DỮ LIỆU MÔ PHỎNG. A: trước/sau S_flow trên lượt tịnh tiến chưa dùng để khớp. B: quay quanh CG, bù K_rot và vector lệch xóa vận tốc giả. C: độ lệch giả định 0,010→0,003 m/s kéo dài thời lượng cho phép nhưng vẫn có giới hạn. D: hai đường chồng nhau vì cùng độ lệch/phép đo; đây không là mô phỏng hai PID.*

[tuning_xy.csv](examples/tuning_xy.csv) tái tạo bias=(1,−2), S_flow=[[0,1.25],[−1,0]], K_rot=[[0,0.5,0],[0.4,0,0]] bằng công cụ của sách. Các lượt tịnh tiến/quay dành riêng để kiểm có sai số gần 0 trong số học; check_static cố ý thêm độ lệch vận tốc 0,003 m/s sau hiệu chuẩn. Phần cứng thật còn nhiễu, độ không chắc và sai khác mô hình; khớp chính xác dữ liệu tổng hợp không chứng minh cảm biến thật.

## 11.2. Đổi sang W và lưu origin một lần

Hệ thân FLU quay theo drone; W giữ hướng mũi/trái tại ARM. Tư thế tính từ lúc boot chuyển sang W bằng phép biến đổi cố định cho cả quaternion và lịch sử trạng thái. Khi gần phẳng:

```text
[vx_W,vy_W] = [[cos(psi),−sin(psi)],[sin(psi),cos(psi)]] * [vx_B,vy_B]
p_new = p_old + 0.5*(v_prev_W+v_new_W)*dt_flow
```

psi [rad], p [m], v [m/s], dt [s]. Tích phân chỉ dùng hai mẫu mới hợp lệ liên tiếp và khoảng thời gian không vượt giới hạn mất mẫu đã kiểm. Ví dụ yaw +90°, vận tốc thân về trước 0,20 m/s → W(0,+0.20). Hai mẫu vận tốc y 0,18/0,20 m/s, dt 0,01 s cho Δy 0,0019 m. Dữ liệu cũ theo forward/right phải đổi right→left ở lớp giao tiếp. Trong vector/tuple dùng dấu chấm thập phân để phân biệt với dấu phẩy ngăn thành phần.

Origin p=(0,0) được lưu một lần tại ARM. Trên sàn không tích phân nhiễu; rời sàn mới khởi tạo thời gian odometry và tích phân với origin ấy, giả định drone không trượt trước lift. Bật hold giữ mục tiêu origin và tăng dần quyền điều khiển, không đặt lại p ở lần khóa đầu. Khoảng mất mẫu lớn làm dịch chuyển không biết được: p cũ chỉ phục vụ chẩn đoán, xy_estimate_ok=false. Flow trở lại không tự tìm được quãng đường đã mất. Chặn số ước lượng ở một giới hạn không tạo hàng rào vị trí thật.

**Phép kiểm đối chiếu G6:** dùng bài phát lại origin/chế độ ở [chương 9](#chuong-9-ieu-khien-tu-the-phan-bo-motor-va-che-o-van-hanh), với trạng thái/sự kiện và chuyển động biết trước. Sau tịnh tiến, bật hold phải giữ dịch chuyển; yaw +90° và đi trước theo thân phải cho W y dương. Mất mẫu vượt cấu hình rồi nhận lại phải vẫn báo dịch chuyển chưa biết và chất lượng/giới hạn sai số xấu. Sai thì sửa navigation/modes/calibration, giữ hệ số; chặn thử giữ điểm tới khi phát lại và thử không cánh xác nhận lại.

![Luồng XY](figures/11_xy_pipeline.svg)

*Hình 11.2. Flow/range/gyro cùng mẫu qua hiệu chuẩn rồi mới đổi hệ trục và tích phân odometry. Position P và velocity PI dùng trạng thái CG cùng origin ARM.*

## 11.3. Hãm vận tốc rồi quay về điểm

Khi drone đang đi trước, v_sp=0 tạo sai số âm, yêu cầu gia tốc về sau và pitch âm/mũi lên. Thử hãm trước giúp kiểm riêng vòng vận tốc, chưa bị độ trôi vị trí chi phối.

```text
v_sp_raw = K_pos_xy*(p_sp−p_W)
v_sp = norm_cap_and_slew(v_sp_raw)
a_W_raw = K_vp*(v_sp−v_W) + I_a + a_feedforward
a_level_B = Rz(−psi)*a_W_xy
A_req = g + az_CG_request > 0
theta_raw = atan2(a_forward,A_req)
phi_raw = −atan2(a_left,sqrt(A_req²+a_forward²))
```

Kpos/Kvp [1/s], Ki [1/s²], a/I [m/s²], góc [rad]. Thiết kế cơ sở giữ I vị trí=0. Giới hạn vận tốc/gia tốc theo độ dài vector; tổng góc nghiêng đề xuất 5° không phải 5° mỗi trục. Ví dụ v_before +0,15 m/s, sp 0, Kvp 2 1/s, I 0 → a_f −0,30 m/s²; khung phẳng az 0/yaw 0 → theta≈−1,75°. Gia tốc trái +0,30 m/s² cho phi≈−1,75°. Vector vận tốc (0.30,0.40) m/s có độ dài 0,50; giới hạn 0,20 phải đổi cả vector thành (0.12,0.16), không chặn từng trục riêng.

Hệ số P vận tốc/vị trí dự kiến lấy từ mô hình và đáp ứng đã đo như chương 10 §10.2, sau khi kiểm phép đổi gia tốc x/y thành góc. Các vòng tư thế/rate/cao độ là động học bên trong; không giả đáp ứng gia tốc→vận tốc lý tưởng khi chúng còn trễ hoặc mất quyền chấp hành. Phát lại Δa=ΔKvp·e_v và các giới hạn trước giá thử; không dùng hệ số ví dụ làm cấu hình gốc.

**Thực hành 11.2 — hãm rồi giữ điểm nhỏ G9.** Cần G5/G6/G7/G8 đạt, sàn/ánh sáng như lượt gốc, camera XY/tham chiếu cao độ, giới hạn sai lệch và đường dừng.

1. Phát lại chuỗi dấu vận tốc→gia tốc→góc nghiêng. Giữ P vị trí=0, thử v_sp=0 với nhiễu động nhỏ được tạo có kiểm soát; không đẩy tay gần cánh.
2. Chỉnh P vận tốc từ hệ số dự kiến đã kiểm hoặc cấu hình đã đạt trên giá thử. Chỉ thêm I nhỏ sau khi bám lệnh, nhiễu, bù quay và dự trữ tốt. So vận tốc **thật**, góc đã chấp nhận, yêu cầu thô và lệnh cuối.
3. Bật P vị trí nhỏ, p_sp tại origin, tăng dần tốc độ/gia tốc/góc nghiêng. Theo dõi cao độ đồng thời; yêu cầu nghiêng có thể làm thiếu quyền tạo lực đứng.
4. Vận tốc đã hiệu chỉnh không khớp tham chiếu thì hoàn tác và quay G5; tư thế trễ thì G7; mất cao độ/thiếu dự trữ thì G8 và mô hình lực. Flow xấu, mất mẫu, hết ngân sách sai số hoặc vượt vùng thử thì đưa về phẳng rồi LAND theo chính sách. Chỉ giữ thay đổi sau khi thử lặp và tham chiếu xác nhận.

AW ngang dùng góc đã chấp nhận sau giới hạn/tốc độ đổi và lệnh lực chung cuối:
A_eff=g+az_feedback;
af_feedback=A_eff·tan(theta_accepted);
al_feedback=−A_eff·tan(phi_accepted)/cos(theta_accepted);
a_W_feedback=Rz(psi)·a_level_feedback.
Đây là gia tốc suy theo khả năng **lệnh**, không phải gia tốc đo thật. Phần dư cùng m/s² được cộng mỗi dt_rate rồi vòng ngoài đọc một lần; bộ phân bổ làm thiếu quyền sửa roll/pitch hoặc lực chung thì chặn tích phân sai số theo chính sách. Yêu cầu 0,60 m/s², giá trị suy sau giới hạn 0,40 m/s² trong 20 ms cho tích phân phần dư −0,004 m/s; K_aw=4 1/s tháo I 0,016 m/s². Phát lại giới hạn giá trị/tốc độ đổi/mất flow trước bài có lực; không dùng theta_raw hoặc phần dư [µs] trong AW vận tốc.

## 11.4. Nội bộ báo giữ điểm tốt nhưng camera thấy trôi

Độ lệch nhỏ tích thành sai vị trí: e_position_bias≈b_velocity·t. Flow không đo x/y tuyệt đối; IMU sáu trục không đo yaw tuyệt đối. Tăng hệ số không bổ sung phép đo bị thiếu.

**Thực hành 11.3 — độ trôi và thời lượng G10.** Chuẩn bị giá thử/camera/lưới độc lập, log đứng yên và đi-về ở nhiều độ cao/điều kiện. Log vận tốc đã hiệu chỉnh, yaw, p_est/p_ref, khoảng mất mẫu, chất lượng và giới hạn sai số. Camera phải quy điểm đánh dấu về CG, có độ không chắc/đồng bộ thời gian; không lấy ước lượng làm sự thật tham chiếu.

1. Đo vận tốc dư khi đứng yên theo thời gian sau hiệu chuẩn; đi-về quãng đường biết trước theo hai hướng. Lỗi tăng theo đường gợi ý tỷ lệ, theo thời gian gợi ý độ lệch, theo yaw gợi ý bù quay/hệ trục/thời gian.
2. Chọn giới hạn độ lệch bảo thủ từ các lượt/điều kiện đã đo, không chỉ trung bình một lượt. Phân ngân sách sai số cho hình học/tham chiếu/nhiễu/tỷ lệ/yaw; chưa biết thì ghi chưa biết.
3. Tính thời lượng riêng độ lệch từ phần ngân sách còn lại. Ví dụ tổng 0,10 m, đã dành 0,03 m cho nguồn khác → còn 0,07 m. Độ lệch trước 0,010 m/s cho 7 s, sau 0,003 m/s cho 23,3 s; không tự dùng bài 30 s khi ngân sách chỉ cho 23,3 s.
4. Trong bài local đã đủ mốc kiểm tra, so camera/ước lượng ở thời lượng đã chọn. Tham chiếu trôi mà sai số nội bộ nhỏ thì giữ hệ số vị trí, sửa phép đo/mô hình hoặc giảm thời lượng; cần lâu hơn thì thêm anchor.
5. Hết ngân sách, mất dịch chuyển trong khoảng mất mẫu hoặc ra vùng đã đánh dấu thì LAND. Xác nhận hiệu chỉnh bằng điều kiện chưa dùng để chỉnh và nhiều lượt; chưa có giới hạn sai số thì chưa nghiệm thu local chặt.

Yaw sai 5° trộn vận tốc trước 0,20 m/s sang trục kia khoảng 0,0174 m/s. Để theo dõi sai số, B_p tăng với b_v_bound·dt; sigma_p² cộng sigma_v²·dt² chỉ là gần đúng, không phải hiệp phương sai tối ưu của EKF và chưa gồm tương quan/sai số hệ thống. Đừng thêm tích phân vào vòng điều khiển vị trí hoặc chặn p để “khóa độ trôi”.

Sửa calibration/navigation và điền số đo ở local_duration_radius_and_uncertainty_budget, flow_bias_bound_m_s, gyro_yaw_bias_bound_rad_s. Module modes/safety phải dùng chất lượng/ngân sách để giảm cấp điều khiển. Chỉ ARM phiên mới sau khi kiểm đã disarmed; phiên ấy tạo origin nhiệm vụ mới, không khôi phục điểm tuyệt đối cũ.

## 11.5. Bổ sung mốc ngoài có điều kiện

ANCHORED_HOLD cần x/y/yaw theo mốc phòng cố định, chẳng hạn camera đã hiệu chuẩn với marker và phép biến đổi giữa các hệ trục lắp đặt (extrinsics). Định vị quán tính–thị giác tương đối (VIO) vẫn có thể trôi; từ kế không đo x/y. Repo chưa có anchor thật, nên chỉ chọn đường truyền/chân/nguồn sau khi lập BOM và đo ngân sách đường truyền.

```text
ExternalPoseSample = {
  t_sample_us, frame_id, x_m, y_m, yaw_rad,
  covariance: [var_x_m2,var_y_m2,var_yaw_rad2], valid, tracking_quality
}
```

Pose của marker được quy về CG; T_WA đổi hệ trục phòng A sang W, cố định theo phiên. Chọn ANCHORED trước ARM cần hệ trục, extrinsics, thời gian và chất lượng đã kiểm. Lưu mục tiêu CG theo mốc phòng; sửa ước lượng không đặt lại mục tiêu.

Sửa từng trục tại đúng thời điểm pose:
innovation=p_anchor−p_est; K=P/(P+R);
p_corrected=p_est+K·innovation; P_corrected=(1−K)·P.
P/R [m²], K vô thứ nguyên. Minh họa P=0,04, R=0,01, estimate=0,20 m, anchor=0,10 m → K=0,8, corrected=0,12 m. Đây chưa là bộ ước lượng anchored đầy đủ. Phần dư yaw phải được đưa về khoảng góc quy ước, phương sai dùng rad²; phép sửa yaw phải nhân bên trái q/R và cập nhật/phát lại lịch sử liên quan, không sửa riêng scalar psi.

**Thực hành 11.4 — bổ sung anchor có điều kiện.** Cần anchor thật, mốc phòng/mẫu hiệu chuẩn, log thời gian/chất lượng; không cánh lúc setup.

1. Nhận dạng phần cứng/đường truyền; đo vùng phủ, tốc độ mẫu, độ trễ, điện áp, hiệu chuẩn camera/extrinsics và marker→CG.
2. Kiểm vị trí/hướng biết trước, khớp ánh xạ đồng hồ/độ không chắc và T_WA; xác nhận cùng đơn vị/hệ trục/phiên và cách lưu mục tiêu.
3. Phát lại pose trễ, ngoại lai, mất rồi nhận lại; ước lượng/q/vận tốc/lịch sử phải nhất quán, sửa trạng thái có giới hạn. Thiết kế cơ sở sắp thứ tự mẫu nhưng không quay lại toàn lịch sử; chưa có cơ chế phát lại lịch sử thì chỉ nhận trong miền độ trễ đã khai báo/đo.
4. Thử đầy đủ trên bàn rồi thử có lực trong vùng phủ đã xác minh. Anchor mất thì local tạm khi còn ngân sách, vượt thì LAND; không đổi origin/mục tiêu để che bước nhảy lúc nhận lại.

Sai hệ trục/thời gian/vùng phủ/khôi phục thì giữ phần bổ sung tắt và quay calibration/navigation. Mã host phục vụ học tập chưa cung cấp cơ chế khôi phục anchored hoàn chỉnh cho firmware.

## 11.6. Tự kiểm tra

1. Đổi flow bằng mục tiêu 0,90 m? **Dùng h_sensor cùng mẫu, không dùng mục tiêu.**
2. Quay quanh gốc quang học có vận tốc CG=0? **Không nhất thiết; cảm biến đứng yên nhưng CG=−omega×r. Quay quanh CG thì vận tốc CG đã bù gần 0.**
3. Yaw +90°, vận tốc thân trước 0,20 m/s thành W? **(0,+0.20), y trái ARM.**
4. Ngân sách còn 0,06 m, giới hạn độ lệch 0,004 m/s? **Riêng độ lệch cho 15 s; còn xét yaw và nguồn khác.**
5. Flow trở lại sau mất mẫu tự biết origin cũ? **Không biết dịch chuyển đã mất; cần chính sách/anchor, không đặt lại trạng thái để che sai số.**

Theo [DESIGN.md](DESIGN.md) §4–6, §8–10; nguồn nguyên lý: [MicoAir decoder](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/), [ArduPilot flow fixture](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html), [PX4 optical flow](https://docs.px4.io/main/en/sensor/optical_flow). Các hệ trục khác không cung cấp dấu/hệ số cho FLU của sách.


# Chương 12. Hoàn thiện, đọc log và xác nhận thay đổi

Mỗi lượt thử cần một giả thuyết, một nhóm được đổi, dữ liệu để bác giả thuyết và cấu hình để quay lại. Trong cấu hình mẫu, các mục cần đo còn null, cờ xác minh còn false và arm_allowed=false. Firmware mới phải kiểm đủ phần cứng, đơn vị và giới hạn; điền bảng không tự làm cấu hình đủ điều kiện ARM.

Dùng [phiếu đo](examples/measurement_forms.md) ghi mã phần cứng/bản build/hiệu chuẩn/cấu hình, pin/cánh/khối lượng, sàn/ánh sáng/gió, bậc tự do và tải của giá thử, log/video và cách dừng. Không cần lực thì tháo cánh. LAND dùng khi còn điều khiển được; KILL dừng ngay có thể làm drone rơi. Giá thử/dây giữ thay đổi động học, nên cần xác nhận lại kết quả trong môi trường cuối.

## 12.1. Lộ trình từ bàn tới giữ đủ tư thế/độ cao/vị trí

Bảng dưới dẫn tới bài đầy đủ; không cần làm lại phép đo đã có bằng chứng đúng phiên/phần cứng. Mốc nào chưa đạt thì quay nơi được chỉ ở cột cuối; chưa thử cánh khi nguồn, dấu hoặc đường dừng còn lỗi.

| Mốc | Đầu vào và phép kiểm chính | Đạt khi / chưa đạt thì quay | Bài đầy đủ |
|---|---|---|---|
| G0: cơ khí/nguồn | Nhãn/định mức, khối lượng/CG/vector lệch; thông mạch rồi điện áp/tải/ripple/nhiệt | Đúng phần cứng, không reset/nóng; lỗi→nguồn/cơ khí | [Chương 4–5](#chuong-5-lap-rap-au-noi-va-kiem-tra-tung-buoc) |
| G1: build/boot | Phiên bản toolchain/mã cấu hình; build board và đo boot/reset không cánh | Dừng trước cảm biến/link, từ chối cấu hình thiếu, không tự ARM; lỗi→lớp xuất/cấu hình | [Chương 6](#chuong-6-cong-cu-firmware-va-thoi-gian) |
| G2: motor/dừng | G0–G1; từng GPIO, hướng quay, chu kỳ/xung, KILL hợp lệ/hàng đợi/link/reset | Đúng motor/đầu ra, đã đo chốt dừng/PWM; lỗi→dây/lớp xuất/link | [Chương 5 và 9](#chuong-9-ieu-khien-tu-the-phan-bo-motor-va-che-o-van-hanh) |
| G3: IMU | Giá sáu mặt/quay ±trục; độ lệch/phương sai/rates/DRDY và thời gian khi đầy tải | FLU đúng, gyro sửa chung, không chạm giới hạn đo; lỗi→driver/hiệu chuẩn/cách lắp | [Chương 7–8](#chuong-7-cam-bien-phep-o-on-vi-va-o-tin-cay) |
| G4: cao độ | G3; thước nhiều độ cao/góc, tham chiếu đứng yên/chuyển động, phát lại bộ quan sát | Mốc/tỷ lệ/thời gian/trễ đúng; lỗi→hình học/đồng hồ/bộ quan sát | [Bài cao độ, chương 10](#chuong-10-giu-khoang-ho-ay-80100-cm) |
| G5: flow | G4; tịnh tiến đi-về, quay quanh gốc quang học rồi CG, độ cao/trễ | S/K/vector lệch được kiểm trên lượt độc lập; lỗi→hiệu chuẩn/quang học/thời gian | [Bài XY, chương 11](#chuong-11-giu-vi-tri-ngang-va-gioi-han-troi) |
| G6: chế độ/AW | Phát lại/thử bàn với đầu ra tắt: flow khỏe, spool>2 s, origin/chuyển chế độ/suy ngược/lỗi | Sức khỏe≠quyền dùng, giữ bộ quan sát, LAND lặp không khởi động lại, motor không tăng sau touchdown/KILL; lỗi→chế độ/AW | [Chương 9–10](#chuong-9-ieu-khien-tu-the-phan-bo-motor-va-che-o-van-hanh) |
| G7: tư thế/hệ cơ điện | G0–G6; giá bảo vệ, raw rate/PID/đầu ra cuối/dòng/điện áp/tham chiếu | Đáp ứng vòng trong đo được, dập dao động/nhiễu/dự trữ tốt, mô hình lực có số đo; lỗi→G0/G3/rate/hệ cơ điện | [Rate chương 9](#chuong-9-ieu-khien-tu-the-phan-bo-motor-va-che-o-van-hanh), [lực đẩy chương 10](#chuong-10-giu-khoang-ho-ay-80100-cm) |
| G8: vận tốc z→cao độ | G7/G4; XY tắt, quỹ đạo có giới hạn, tham chiếu độc lập | Bám lệnh không dao động/vượt miền thử, chuyển chế độ/LAND tốt; lỗi→G4/G7/lực đẩy/AW | [Chương 10](#chuong-10-giu-khoang-ho-ay-80100-cm) |
| G9: hãm XY→vị trí | G5/G8; v_sp=0, P vị trí=0 trước, camera XY/cao độ | Hãm vận tốc thật đúng hướng, giữ được cao độ/dự trữ; lỗi→G5/G7/G8 | [Chương 11](#chuong-11-giu-vi-tri-ngang-va-gioi-han-troi) |
| G10: thời lượng local | G9; đứng yên/đi-về/tham chiếu, giới hạn độ lệch/yaw/mất mẫu | Thời lượng/bán kính có ngân sách, không đặt lại origin che trôi; lỗi→phép đo/anchor | [Độ trôi chương 11](#chuong-11-giu-vi-tri-ngang-va-gioi-han-troi) |
| G11: lỗi/LAND/chạm sàn | Phát lại rồi không cánh; có lực chỉ trong miền đã đo | Đúng mức lỗi/xác nhận tiếp xúc/dừng, mỗi motor không tăng sau touchdown; lỗi→sức khỏe/máy trạng thái | [Chương 9–10](#chuong-10-giu-khoang-ho-ay-80100-cm) |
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

RMS=sqrt(sum(e_i²)/501); B/A=1,75 đúng tỉ lệ biên độ. 0,90 s là cận dưới thời gian bão hòa; không biết lỗi giữa các bản ghi. [tuning_rollback.csv](examples/tuning_rollback.csv) dùng schema bài học rút gọn, không là đầu vào của log_analysis.py. Dữ liệu tổng hợp không chứng minh tăng P là nguyên nhân duy nhất.

![Đọc kết quả rồi hoàn tác cấu hình](figures/12_tuning_rollback.svg)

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

[tuning_workbench.py](examples/tuning_workbench.py) là công cụ trên máy tính, chỉ dùng thư viện chuẩn, cho **ba phép tính**: phát lại bộ quan sát cao độ, khớp lực đẩy cục bộ và khớp S/K flow rồi kiểm trên dữ liệu riêng. CSV phải được giải mã và đồng bộ trước. Công cụ không giải mã firmware/telemetry cũ, căn đồng hồ/trích camera hoặc tự chọn hệ số/kết luận đạt.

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

[log_analysis.py](examples/log_analysis.py) đọc schema drone_manual_log_v1, units SI_m_s_rad_us, tham chiếu h/x/y đầy đủ đã đồng bộ và thông tin lượt đo; khác schema giá thử của workbench. Xem help để đổi tên trường. ref_independent=1, nguồn và độ không chắc phải có bằng chứng thật; công cụ kiểm khai báo, bạn kiểm phép đo.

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
4. Lặp nhiều lượt cùng cấu hình, ghi cả lượt không đạt vào [phiếu D/E](examples/measurement_forms.md), đính kèm log/video/cấu hình/báo cáo. Kiểm 4 xung cuối/PWM_at_stop và rotor dừng cơ học thật.
5. Lỗi nào quay mốc có dữ liệu phân biệt; p95 đạt mà sai lệch lớn nhất ra vùng thử thì vẫn không đạt giữ vùng. Chỉ chốt tổng thể khi sai số, thời gian/sức khỏe/dừng và nhiều lượt đều đạt trong miền đã đo.

## 12.6. Tự kiểm tra

1. Rate chậm nhưng đầu ra cuối thiếu yêu cầu: tăng P ngay? **Kiểm quyền chấp hành/lực đẩy/điện áp/đơn vị trước.**
2. 16,4 kB/s trên UART115200/8N1? **Vượt 11,52 kB/s lý thuyết trước overhead.**
3. ref_independent=1 đủ chứng minh tham chiếu? **Cần nguồn gốc/hiệu chuẩn/mốc/độ không chắc/đồng bộ.**
4. Hoàn tác A nhưng A_RETURN khác A? **Điều kiện/hệ cơ điện/hiệu chuẩn có thể đổi; chưa quy hết về hệ số.**
5. Khớp lực dùng cân kgf như N? **Phải đổi đơn vị; tổng bốn motor khác một motor.**

Theo [DESIGN.md](DESIGN.md) §9–10. [Chương 13](#chuong-13-tra-loi-tu-du-lieu-va-tu-hoc-tiep) giúp tìm tầng đầu tiên sai khi các bài trên chưa phân biệt đủ.


# Chương 13. Tra lỗi từ dữ liệu và tự học tiếp

Tra lỗi bằng cách tìm tầng sai có thể giải thích sai lệch. Chuỗi cần đối chiếu là dữ liệu thô → dữ liệu đã hiệu chuẩn → trạng thái ước lượng → lệnh yêu cầu → lệnh cuối → chuyển động đo độc lập. Nếu trạng thái đã sai, đổi PID ở phía sau khó sửa đúng nguyên nhân. Chương này là bảng khoanh vùng; trình tự thử và phiếu ghi kết quả dùng chung ở [chương 12](#chuong-12-hoan-thien-oc-log-va-xac-nhan-thay-oi).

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

![Windup và phục hồi](figures/13_windup.svg)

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

Datasheet chip giải thích điện/thanh ghi; manual breakout giải thích VIN/connector; driver giải thích API/timing. Đọc đúng model/phiên bản đã ghi ở chương 4–7. Các nguồn gốc được tập hợp trong [DESIGN §11](DESIGN.md).

- [MicoAir Micolink](https://micoair.com/docs/decoding-micolink-messages-from-mtf-01/): layout/đơn vị; kiểm lại trạng thái/trục với module thật.
- [ArduPilot flow setup](https://ardupilot.org/copter/docs/common-optical-flow-sensor-setup.html), [PX4 optical flow](https://docs.px4.io/main/en/sensor/optical_flow): thử hệ số tỷ lệ/quay/offset; đổi trục đúng FLU của sách.
- [PX4 EKF/vision concepts](https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf): pose, độ trễ, hệ trục và chất lượng để học mở rộng anchor; thiết kế cơ sở chưa dùng EKF2.

Đọc thêm [PX4: tuning PID multicopter](https://docs.px4.io/main/en/config_mc/pid_tuning_guide_multicopter) về vòng rate, D và nhiễu/nhiệt motor; [ArduPilot: trình tự tuning](https://ardupilot.org/copter/docs/tuning-process-instructions.html) và [lọc notch IMU](https://ardupilot.org/copter/docs/common-imu-notch-filtering.html) về trade-off nhiễu/độ trễ. Học cơ chế và cách thử, giữ FLU/API của sách; không chép hệ số hoặc miền hoạt động từ các hệ này.

Học tiếp bằng đáp ứng bước/Bode của vòng đã đo, rồi bộ ước lượng trạng thái trễ/anchor nếu yêu cầu cần. Giữ log thô, hiệu chuẩn/hệ trục/thời gian và bất biến dừng khi mở rộng. Kết luận “bay đạt” cần phép đo và phiếu nghiệm thu của đúng bộ lắp.

# Phụ lục — thuật ngữ, nguồn và cách duy trì sách

## A. Từ điển dùng khi đọc code

| Thuật ngữ | Nghĩa trong sách |
|---|---|
| Attitude | Tư thế: hướng của thân trong không gian; không phải vị trí |
| Angular rate | Vận tốc góc, đo bằng rad/s trong thiết kế mới |
| Bias | Độ lệch có hệ thống; giá trị khác 0 ngay cả khi đại lượng thật bằng 0 |
| Calibration | Hiệu chuẩn: xác định offset, scale và quan hệ trục từ phép đo có tham chiếu |
| Collective | Lệnh lực nâng chung cho cả bốn motor; c [µs] là đại lượng lệnh, chưa phải lực đo [N] |
| Controller | Bộ điều khiển: dùng sai số và phản hồi để tính lệnh |
| Deadline | Thời điểm muộn nhất một tác vụ phải hoàn thành |
| Derivative | Đạo hàm: tốc độ thay đổi của một đại lượng |
| Drift | Độ trôi: sai số tích lũy theo thời gian |
| Estimator / observer | Bộ ước lượng: kết hợp phép đo và mô hình để suy ra trạng thái |
| Feed-forward | Lệnh dự đoán trước từ mô hình, bổ sung cho phản hồi sai số |
| Freshness / age | Độ mới / tuổi dữ liệu; phải tính từ timestamp thích hợp |
| Ground truth | Phép đo tham chiếu độc lập dùng đánh giá sai số |
| Innovation / residual | Chênh lệch giữa phép đo và giá trị dự đoán, hoặc giữa lệnh yêu cầu và lệnh đạt được |
| Integral | Tích phân: cộng dồn một đại lượng theo thời gian |
| Jitter | Độ biến động thời gian chạy hoặc khoảng lấy mẫu |
| Latency | Độ trễ từ sự kiện vật lý tới nơi sử dụng dữ liệu |
| Mixer / allocator | Bộ phân phối tổng lực và moment tới từng motor |
| Observability | Khả năng suy ra một trạng thái từ các phép đo sẵn có |
| Odometry | Ước lượng chuyển động tương đối bằng tích lũy phép đo chuyển động |
| Optical flow | Chuyển động của ảnh nền qua cảm biến; cần độ cao và quy ước trục để suy ra vận tốc |
| p95 | Phân vị 95%: ngưỡng chứa khoảng 95% mẫu; trong nghiệm thu dùng độ lớn sai số. Không thay thế báo sai số lớn nhất |
| RMS | Căn trung bình bình phương: `sqrt(sum(e_i²)/N)`, cùng đơn vị với sai số e; phản ánh mức sai số chung và nhạy với mẫu sai lớn |
| Saturation | Bão hòa: chạm giới hạn lệnh hoặc khả năng cơ cấu chấp hành |
| Setpoint | Giá trị mong muốn đưa vào vòng điều khiển |
| Slew limit | Giới hạn tốc độ thay đổi của một lệnh |
| Timestamp | Dấu thời gian gắn với sự kiện lấy mẫu/nhận/xử lý dữ liệu |
| WCET | Thời gian thực thi trong trường hợp xấu nhất; giá trị lớn nhất quan sát trong một lần đo chưa chứng minh cận cho mọi trường hợp |
| Windup / anti-windup | Tích phân tiếp tục tăng khi lệnh không thực hiện được / cơ chế hạn chế hiện tượng đó |

## B. Đường về bằng chứng gốc

Sách được xây dựng từ một snapshot workspace. Các dẫn dòng trong audit chỉ có ý nghĩa với snapshot đó; sau khi sửa firmware, dùng thêm tên hàm và hash để tìm lại bằng chứng.

| Nguồn | Vai trò |
|---|---|
| [Main](../../main/drone_espnow_final/drone_espnow_final.ino) và [bản backup](../../main/drone_espnow_final/drone_espnow_final.ino.bak) | Đối chiếu tư thế, rate, mixer và throttle hở vòng |
| [Firmware hold](../../drone_alt_hold_1m/drone_alt_hold_1m.ino) | Hành vi hiện tại của range/flow/barometer, điều khiển và máy trạng thái |
| [Sender](../../drone_alt_hold_1m/sender_1m/sender_1m.ino) | Command, radio và giới hạn của log hiện tại |
| [Pin mapping cũ](../../main/PIN_MAPPING.md) | Ý định đấu nối; đối chiếu với code và kiểm tra trên board |
| [Sketch calibration](../../main/cali/cali.ino) | Nghiên cứu quy trình ESC hiện có; không coi tên biến là thứ tự motor vật lý |
| [Phân tích log cũ](../../drone_alt_hold_1m/FLIGHT_LOGS_ANALYSIS.md) | Trích dữ liệu lịch sử và giả thuyết; không thay cho raw log và phép đo tham chiếu |
| [AUDIT](AUDIT.md) | Bằng chứng đã đối chiếu và giới hạn của khảo sát |
| [DESIGN](DESIGN.md) | Quyết định kỹ thuật dùng thống nhất cho sách và ví dụ |

Nguồn thông số thiết bị chính thức được dẫn ở các chương cảm biến/phần cứng và trong DESIGN. Ảnh, tên file và linh kiện trong sơ đồ chỉ là bằng chứng về nội dung repo; nhận dạng model thật cần đọc nhãn, chip ID hoặc kiểm tra thiết bị.

## C. Sửa sách sau một lần thử

1. Giữ log gốc, file cấu hình, hash firmware, thông tin pin/cánh/khối lượng và phép đo tham chiếu trong cùng một run. Ghi riêng nhận xét; không sửa dữ liệu thô để khớp giả thuyết.
2. Dùng tiêu chí ở chương 12 để phân loại kết quả. Một lần thành công chưa xác lập toàn bộ miền hoạt động; ghi rõ điều kiện thử.
3. Khi chỉ bổ sung kết quả đo, cập nhật bảng kết quả và ghi nguồn. Khi đổi kiến trúc, trục, đơn vị, giới hạn hoặc policy chuyển chế độ, cập nhật DESIGN trước, rồi sửa chương, hình và ví dụ liên quan.
4. Dựng lại sách bằng [quy trình build](README.md), chạy lại các ví dụ bị ảnh hưởng và kiểm tra bản PDF mới. Không sửa riêng PDF vì lần build tiếp theo sẽ ghi đè.

`build/source_manifest.json` và `tools/verify_sources.py` kiểm tra 27 file gốc được bảo toàn trong task viết sách này. Khi bạn chủ động triển khai firmware mới, lưu phiên bản mới riêng và tạo provenance cho từng lần thử; manifest ban đầu tiếp tục đại diện cho snapshot khảo sát, không phải bản firmware mới.


<div class="measurement-forms" markdown="1">

## D. Phiếu đo và nghiệm thu để in, điền

Mỗi phiếu gắn với hardware/build/calibration/config ID. Không chép số minh họa vào ô đo. `PASS` phải có measurement/log/source; chưa đo ghi `CHƯA ĐO`.

### D.1. Phiếu A — Nhận dạng, nguồn và cơ khí

| Mục | Giá trị đo/nhãn | Unit | Method/source | Uncertainty | PASS/FAIL |
|---|---|---|---|---|---|
| Board / revision / USB nguồn | | | | | |
| IMU ID / config / axes | | | | | |
| BMP ID / breakout / rail | | | | | |
| MTF variant / firmware / cable | | | | | |
| ESC / motor / cánh | | | | | |
| Pin chemistry / cell / full voltage | | V | | | |
| 5V / 3V3 min-max dưới load | | V | | | |
| Rail ripple / load step | | V / s | | | |
| Mass đầy đủ | | kg | | | |
| CG / motor coordinates | | m FLU | | | |
| r_sensor_B / r_bottom_B | | m FLU | | | |
| h_bottom_ground | | m | | | |
| Pulse stop / minrun / max / period | | µs / s | | | |
| Voltage monitor calibration / sag | | V | | | |

### D.2. Phiếu B — Sensor và plant

| Run ID | Input/fixture | Noise / bias / scale | Latency / sample age | Residual / reference | Gate / action |
|---|---|---|---|---|---|
| | Stationary IMU/flow | | | | |
| | Six-face / axes ± | | | | |
| | Height / tilt ruler | | | | |
| | Translation + return | | | | |
| | Pure roll/pitch/yaw rotation | | | | |
| | Vertical motion | | | | |
| | Small collective / thrust stand | | | | |
| | PWM / stop / reset | | | | |

| Vbat | mass kg | c_hover µs | dT_total/dc N/µs | k_c µs/(m/s²) | Current A / thermal | Method/uncertainty |
|---|---|---|---|---|---|---|
| | | | | | | |

### D.3. Phiếu C — Phiếu thay tham số và rollback

| Run/config trước | Giả thuyết | Duy nhất nhóm đổi + before/after/units | Log/video ID | Rise/overshoot/RMS | Sat/age/voltage/temp | Quyết định / rollback |
|---|---|---|---|---|---|---|
| | | | | | | |

### D.4. Phiếu D — Nghiệm thu độc lập

Run ID: ______; date/time: ______; hardware/build/calibration/config IDs: ______.

Reference: ______; point/datum: ______; calibration/extrinsics: ______; synchronization method/error: ______.

Lighting/floor/wind: ______; battery start/end V: ______; mass/prop/mount: ______.

Window steady start/end s: ______; record/sample rate: ______; missing/gaps/drops: ______.

| Metric | Proposed criterion | Result | Reference uncertainty | PASS/FAIL |
|---|---|---|---|---|
| Height RMS | ≤0.05 m | | | |
| Height p95 absolute | ≤0.10 m | | | |
| XY RMS radius | ≤0.10 m | | | |
| XY p95 radius | ≤0.20 m | | | |
| Height overshoot / transient | Report separately | | | |
| Max XY radius / marked area | Must not leave tested area | | | |
| Drift stationary/return | Report cm/s or m/min | | | |
| Ages/WCET/deadline/PWM | Measured manifest bounds | | | |
| Mode/WHY/fault/stop | Required transitions/invariants | | | |

Stop reason/event: ______; PWM_at_stop all four confirmed: ______; observed mechanical spin-down: ______.

Failures and gate to return to: ______. Overall interpretation: ______. Multiple repeated runs attached: ______.

### D.5. Phiếu E — Fault replay/bench

| Fault injected | Ground/airborne simulated state | Expected mode/WHY/severity | Actual event/time | Final pulses/stop | PASS/FAIL |
|---|---|---|---|---|---|
| Healthy flow + slow spool >2 s | | No false FLOW_LOST | | | |
| Link / flow / range / BMP loss | | | | | |
| Duplicate / gap / clock reset | | | | | |
| IMU age / nonfinite / deadline | | | | | |
| Queue full + valid KILL | | KILL slot bypass queue | | | |
| Touchdown latch | | Each output only decreases | | | |
| Reboot / brownout | | No auto ARM/spool | | | |


</div>
