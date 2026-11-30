# Biên tập manual v1.1

Ngày: 2026-10-02. Agent `/root/edit_foundations_v11`, `gpt-6.1-sol/high` theo cấu hình được giao. Phạm vi nội dung ban đầu: chương 01–09 và 13, hình 01–09; sau bàn giao đọc liền toàn 13 chương. Kiến trúc giữ DESIGN frozen v1.0, firmware gốc không sửa.

## Bản nguồn nhóm nền tảng đã ổn định

**OWNERSHIP_FREEZE 01–09/13**: hoàn tất biên tập nội dung, liên kết file, ký tự UTF-8 và thứ tự bài thực hành. Chưa phải verdict bản in; chờ root ghép/xuất v1.1 để xem contact sheets và trang kỹ thuật ở kích thước thật.

| Chương | Byte v1.0 | Byte mới | Thay đổi chính |
|---|---:|---:|---|
| 01 | 17 973 | 15 298 | Mục tiêu, audit theo 5 nhóm lỗi; metrics chi tiết dẫn chương 12 |
| 02 | 21 111 | 22 131 | Giữ nền lực/trục/đơn vị/mốc; thêm hình lực nghiêng trực giác |
| 03 | 20 979 | 13 546 | Tutorial PID/dt/lọc/cascade/AW gọn; chi tiết final/multi-rate dẫn chương 9 |
| 04 | 19 836 | 17 880 | Chọn bộ phần cứng; case sửa connector trước/sau cùng tải |
| 05 | 18 169 | 17 750 | Giữ pin/nguồn/output không cánh; gate tổng hợp dẫn chương 12 |
| 06 | 17 821 | 12 294 | Module/time/build/log rõ; môi trường đầy đủ dẫn PROGRESS |
| 07 | 18 799 | 12 286 | Driver/units/calibration, công thức sáu mặt; giữ hai điểm quay F08 |
| 08 | 19 417 | 13 456 | Giữ quaternion/observer/flow/odom và ví dụ số; nền trục dẫn chương 2 |
| 09 | 24 646 | 23 138 | Mixer/mode/AW đủ; thêm case rate P/D có traces/metrics tái tính |
| 13 | 26 437 | 14 558 | Bảng triệu chứng/phép phân biệt/module sửa; giữ bài tập và đáp án |
| **Tổng** | **205 188** | **162 337** | **Giảm 20,88% byte UTF-8** |

Đếm token theo khoảng trắng đơn giản: 30 680→24 599, giảm 19,82%. Đây là số đo nguồn nhóm sở hữu, chưa là số trang hoặc toàn sách. Nhóm hiện có 42 bài thực hành đánh số; chương 13 giảm bài lặp để dùng quy trình và biểu mẫu chương 12. Các bài còn lại giữ đầu vào, bước thao tác, kết quả/dấu sai và điều kiện dừng; mỗi chương có tự kiểm/đáp án.

Không cắt vật lý cơ bản, công thức/đơn vị/dấu, giả định mô hình, ví dụ số, sự khác nhau giữa phép tính host và triển khai MCU, output stop/rotor spin-down, KILL và điều kiện thử phần cứng. Nội dung lặp được thay bằng locator tới đoạn nguồn: trục/force chương 2, final/multi-rate/modes chương 9, gate/log/rollback/acceptance chương 12.

## Minh họa và thực hành bổ sung

- `figures/02_forces_tilt.svg`: SVG code-native viết trực tiếp, bản SVG là nguồn editable. Hình 2.1 cho thấy Tcos(theta), Tsin(theta), cân trọng lực và điều kiện tăng thrust khi nghiêng. Axes/datums đổi thành Hình 2.2/2.3; dẫn trong chương 5 đồng bộ.
- `figures/09_rate_case.py`: stdlib generator cho toy plant một trục có damping/delay, D measurement/filter/noise. Sinh `09_rate_tuning.svg`, `09_rate_traces.csv`, `09_rate_metrics.json`. Hình 9.2; mixer/modes đổi thành 9.3/9.4 trong SVG và generator.
- Rate §9.2.1: ứng viên P từ slope đo khi fixture có quyền quay; fit theo u_eff, điều kiện damping/delay/uncertainty. Case A/B/C/D so rise/overshoot/D RMS/final ripple cùng điều kiện; phân biệt ringing/noise/limiter residual, có rollback và stop. Thực hành theo thứ tự 9.1–9.4; case rate là 9.2 và tạo evidence G7 sau G0–G6.
- Connector §4.5/Thực hành 4.4: ví dụ cùng 20 A, drop 0,40→0,10 V cho R 20→5 mΩ, loss 8→2 W; dòng thử thật theo rating, đo bằng sensor/clamp phù hợp, không series DMM generic 20 A. Sửa connector/đường dây, giữ PID, lặp rail/nhiệt/stop. Bài nguồn/layout tiếp theo đánh số 4.5/4.6.
- Sáu mặt §7.1: diagonal affine bias/scale từ cặp hướng lên/xuống, hiệu chỉnh trước R_BS, cả ba trục và kiểm tư thế không dùng fit. Nêu giới hạn cross-axis; gyro stationary mean/std/nhiệt.

Reviewer xhigh đã đọc và xác nhận toán case rate, connector và six-face trong hội thoại; bằng chứng kỹ thuật/hashes cuối do reviewer và root lưu riêng. Rate CSV được reviewer tự tính lại 2 000 rows, mọi số bảng khớp. Không coi toy plant hoặc synthetic CSV là log bay.

## Kiểm nguồn và việc chờ bản in

Kiểm cục bộ nhóm 01–09/13: không thiếu file-link; không ký tự U+FFFD; thứ tự nhãn thực hành liên tục; tất cả SVG XML parse được. Root đã xem full-size năm hình mới và chạy workbench 19 known-answer/negative checks PASS; đây là việc root thực hiện.

Sửa cuối sau lượt review thuật ngữ/G7: chương 4 định nghĩa PDB, DMM và BEC tại lần đầu dùng; chương 5 định nghĩa buck/PDB/BEC và tách đúng dụng cụ: máy hiện sóng đo điện áp/ripple, máy phân tích logic đo xung số/timing. Không đổi toán, case, code hoặc generator. Đây là bổ sung đáp ứng finding V11-14, tránh hiểu nhầm logic analyzer đo ripple analog.

Chương 13 làm rõ mở đầu là tìm tầng sai giải thích được sai lệch, phù hợp bài khoanh vùng đi ngược từ tham chiếu; dòng chẩn đoán nguồn dùng rõ “dòng điện/góc nghiêng”. Không thay đổi trình tự xử lý hay phép tính.

**CHAPTERS_FREEZE toàn 13 chương**: đã nhận CH10_12_PROSE_FREEZE của practical_v11 và đọc liền chương 10–12 sau biên tập câu Việt. Lộ trình chương 12 dẫn tới bài nguồn, G7 không tạo vòng prerequisite với bài rate, F08 giữ riêng hai điểm quay; không có finding yêu cầu đổi nội dung. Toàn sách có 54 bài thực hành đánh số liên tục theo từng chương. Chương 10–12 dùng 9 085 từ so 10 319 từ v1.0; tổng thân 13 chương 33 684 so 40 999 từ, giảm 17,84%. Phần giải thích thuật ngữ và giả định địa phương được giữ thay vì cắt để ép số trang.

Chưa đánh dấu PASS editorial PDF v1.1 trước export/render. Sau export phải đọc đủ contact sheets, full pages chứa hình mới/công thức/bảng chẩn đoán và phụ lục, đối chiếu font 10,5 pt/page count/hashes. Mọi finding bố cục còn mở sẽ ghi tiếp ngay trong báo cáo này.

## Verdict bản in cuối

**EDITORIAL PDF v1.1 — PASS**, ngày 2026-10-02. Bản cuối có **94 trang** so 110 trang v1.0, giảm 16 trang (14,55%); đạt mục tiêu dưới 100 trang. Body vẫn 10,5 pt: đã kiểm CSS in và trực tiếp span SegoeUI 10,5 pt bằng PyMuPDF tại trang 3. Có 23 hình nhúng, 13 bookmark chương và 36 liên kết nội bộ theo validation; không thiếu liên kết/anchor, lỗi XML, trang rỗng, ký tự thay thế hoặc chữ nằm ngoài trang.

Tôi đã xem cả sáu contact sheets của bản 94 trang, bao phủ toàn sách. Vòng 95 trang trước chỉnh khoảng cách mục lục đã mở full các trang 9, 27, 44, 48, 57, 60, 67, 73, 79, 81, 82, 87, 91 và 94: lực nghiêng, connector, sáu mặt, quaternion, rate P/D, AW, height/thrust, XY, gates, rollback, schema/CLI, bảng chẩn đoán, glossary và phiếu nghiệm thu. Sau chỉnh riêng mục lục/bảng HTML, nội dung chương và hình giữ nguyên, các trang từ chương 1 lùi một trang. Đã xem lại toàn bộ contact sheets và mở full trang **2, 47, 81, 93, 94** của bản cuối: mục lục/phụ lục vừa trang 2, tuple quaternion đúng bốn thành phần, cột Kind giữ height/thrust một dòng, phiếu đo và xử lý lỗi không cắt/chồng chữ. Phạm vi này là review bố cục toàn sách ở contact và các trang kỹ thuật tiêu biểu ở full-size, không tuyên bố đọc mọi trang PDF full-size.

Không còn finding bố cục mở trong phạm vi đã xem. Các hình mới, trục/đơn vị, chú thích và cửa sổ so sánh đọc rõ; code CLI dài tự xuống dòng trong khối. Bảng chẩn đoán có locator, phiếu có ô đo/tham chiếu/dừng phù hợp. Nội dung số tổng hợp được nhận diện rõ và không biến thành hệ số phần cứng mặc định.

Finding cuối về tuple chương 8 đã sửa đúng một ký tự: `(1,0,0,0,002)` → `(1,0,0,0.002)`, không đổi toán. SHA-256 chương 08 cuối là `2171df3bcbf1687473de3394c5c8e74faef4e91902110552928de879682238ff`. Tự tính SHA-256 cả **13 nguồn chương và ba artifact MD/HTML/PDF** đều khớp `build/validation.json` bản 94 trang; không có mismatch. PDF cuối dài **2 275 309 byte**, SHA-256:

`7468c4164288f68cd0fe2718c0d9e6e7a731def2ce8a0c298e4ac29c7b372108`

Verdict này xác nhận biên tập và bản in. Toán/code/helper đã được reviewer/root kiểm riêng; không phải kết quả triển khai firmware hoặc nghiệm thu bay.
