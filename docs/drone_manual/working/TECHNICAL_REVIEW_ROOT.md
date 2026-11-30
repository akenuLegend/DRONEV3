# Kiểm tra nội dung, ví dụ và bản xuất v1.1 của root

Ngày 02-10-2026. Root điều phối và kiểm độc lập; API không công bố model/effort của phiên root. Review kỹ thuật `gpt-6.1-sol/xhigh` ở [REVIEW_V1_1.md](REVIEW_V1_1.md) và biên tập `gpt-6.1-sol/high` ở [EDITORIAL_V1_1.md](EDITORIAL_V1_1.md) đều **PASS**. Bản báo cáo root 1.0 đã được giữ trong archive `releases/manual_v1_0.zip`.

## Kết quả review và chỉnh sửa

Bản trước nhìn chung đáp ứng task về thiết kế, 13 chương, mã host và bản xuất. Lần review này phát hiện phần tuning cần case cụ thể hơn, một câu về quay thuần trong chương 11 chưa phân biệt tâm cảm biến với CG, và một số thuật ngữ/ký hiệu trở nên khó hiểu khi rút gọn. Đã sửa cả nội dung, ví dụ lẫn cách trình bày; 14 finding được đóng trong báo cáo xhigh.

Root đã đọc 13 chương qua các lượt biên tập và đối chiếu các phần quan trọng với DESIGN: FLU/dấu/đơn vị, mốc sensor–CG–đáy, quaternion/ARM, observer theo mẫu mới, flow/gyro/lever arm đúng thời điểm, mixer/inverse cuối, AW nhiều nhịp, origin, LAND/touchdown/KILL. Các sửa cuối của tác giả được reviewer và editor đọc lại trước freeze. Không thay DESIGN hoặc firmware gốc.

Năm hình mới gắn trực tiếp với lực nghiêng, P/D, cao độ/lực đẩy, XY và hoàn tác. Bổ sung case sửa sụt áp connector, phép tính hiệu chuẩn sáu mặt, cách chọn ứng viên gain có điều kiện, fit lực đẩy theo điện áp, kiểm hai tâm quay và giới hạn thời lượng local. Mọi số chưa đo mang nhãn minh họa; code host không tự cấp gain bay hoặc kết luận nghiệm thu.

## Các phép kiểm đã thực hiện

- Root chạy 19 known-answer/negative cases của workbench, gồm đáp án độc lập về mốc cao độ, lực đẩy và ma trận flow; schema/time/nonfinite, dung sai fixture, singularity, output collision, prevalidation và ngắt đồ thị qua block/gap. **PASS**, evidence `build/workbench_selfcheck_v1_1.json`.
- Root chạy đúng ba lệnh height/thrust/XY trong examples README; số RMS, c_hover/k_c, S/K và bias dư khớp bài học. Đã render/xem hai đồ thị xuất từ CSV. Evidence `build/tuning_cli_checks_v1_1.json`, `build/workbench_gallery_1.png` và `_2.png`.
- Reviewer tự kiểm thêm 37 trường hợp workbench và toàn bộ 2.000 dòng case rate; chạy reference 7 nhóm, log 10 checks và analysis selfcheck, đều PASS. Root không nhận các lượt này là do root chạy lại; reference/log source giữ nguyên từ các kiểm root 1.0 đã PASS.
- Kiểm số mục/dẫn chéo, thứ tự bài/caption: 82 mục đánh số, 44 dẫn §, 54 bài, 23 caption; không lỗi. Dẫn §4.17 trong chương 7 thuộc datasheet TDK, không phải mục sách. Evidence `build/editorial_references_v1_1.json`.
- `verify_sources.py`: 27/27 file gốc không đổi. DESIGN cùng 9 file reference/log/config/forms/CSV cũ của sách khớp archive 1.0; evidence `build/source_integrity.json`, `build/baseline_integrity_v1_1.json`.

Helper SHA-256: `8f267f12a8ba9cdeaa9709238264650613d7106d50f966ffb6ed7b09e9f46156`. Không đổi math/code sau kiểm. Cấu hình mẫu và phiếu trống được bảo toàn; các mục chưa đo vẫn null/false, arm_allowed=false.

## Bản xuất và kiểm trực quan

**94 trang**, giảm 16 trang từ 110; body vẫn 10,5 pt. Đủ 13 chương, 23 hình nhúng và 54 bài thực hành; 26 SVG nguồn gồm 3 đồ thị cũ không còn nhúng. Thân chương giảm 17,84% đơn vị tách theo khoảng trắng; không dùng số của bản nén trung gian làm kết quả cuối.

Build/check/render đã hoàn tất: 13 bookmark, 36 liên kết nội bộ có đích, render 94/94 trang. Không lỗi local-link/anchor/XML, trang rỗng, ký tự thay thế hoặc chữ vượt trang. Root sửa khoảng cách mục lục để toàn mục lục nằm ở trang 2 và giữ tên Kind liền dòng; sửa này chỉ thuộc trình bày HTML/PDF.

Root đã xem cả **6 contact sheets bản cuối 94 trang** và mở full trang **2, 8, 26, 43, 47, 56, 59, 66, 72, 80, 81, 93, 94**: lộ trình/mục lục, lực nghiêng, nguồn, sáu mặt, quaternion, P/D, AW, height/thrust, XY, rollback, CSV/schema và biểu mẫu. Trước đó đã xem gallery 26 SVG, đủ 5 hình mới ở kích thước lớn và hai đồ thị workbench. Không thấy cắt/đè hoặc lỗi nhãn trong phạm vi đã xem. Không tuyên bố đọc mọi trang PDF ở kích thước lớn; editor ghi phạm vi độc lập của mình.

PDF cuối: **2.275.309 byte**, SHA-256 `7468c4164288f68cd0fe2718c0d9e6e7a731def2ce8a0c298e4ac29c7b372108`. Đối chiếu nguồn/bản xuất với validation và 42 hash review kỹ thuật được lưu trong `build/completion.json`.

## Phạm vi hoàn tất

**PASS và hoàn tất nhiệm vụ thiết kế/manual/công cụ học tập.** Chưa compile/nạp firmware production, đo rail/PWM/timing/lực thật hay nghiệm thu bay. Sách hướng dẫn triển khai và các phép đo đó, có tham số cần xác minh, trình tự thử, tiêu chí đề xuất, điều kiện dừng và hoàn tác. Không còn công việc viết, review hoặc xuất sách phải chờ phần cứng.
