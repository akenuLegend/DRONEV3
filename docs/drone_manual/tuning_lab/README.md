# Drone Tuning Lab — simulation v1.0

Ứng dụng web một trang tại `dist/index.html`, xây riêng sau khi manual v1.1 đã hoàn tất. DESIGN frozen 1.0, nguồn sách, ví dụ và firmware gốc không đổi. Ngày: **2026-10-03, Asia/Saigon**.

Mở `dist/index.html` trực tiếp bằng Chrome/Edge/Firefox: JavaScript classic và tài nguyên tương đối, không cần cài dependency, Internet hay server. Bản hosted dùng Sites private; project ID được lưu tại `.openai/hosting.json`. Không có telemetry hoặc command link tới drone thật.

**Trạng thái bàn giao: local hoàn tất, chưa hosted.** Đăng ký Sites đã có; bước upload/publish bị auto-review từ chối vì yêu cầu thiết kế chưa đủ authorization xuất dữ liệu ra dịch vụ ngoài. Đã hỏi người dùng lựa chọn publish private hoặc local-only. Expected origin trong checkpoint chưa phải URL đã deploy. Không thử workaround hoặc gửi source khi chưa được phép.

116 tham số mô phỏng trong 9 nhóm, 10 kịch bản. Thay giá trị sẽ tính lại toàn lượt; phát/kéo thanh thời gian là replay. Scene/đồ thị tách ground truth của plant và estimated state; motor tách final command/delayed applied/force model. Lưu A để so sánh cùng seed, kịch bản và thời lượng hiện tại; quay lại A phục hồi tham số. Không lưu state lên server/browser storage.

Đọc [MODEL.md](MODEL.md) về phương trình, mapping toàn bộ 41 mục cần đo trong template, units và phần không hỗ trợ. 116 trường là bộ tham số mô phỏng, không tuyên bố tất cả thuộc tính phần cứng hoặc firmware production đã được mô hình hóa.

Giới hạn: plant tuyến tính cục bộ giả định, không được identify trên airframe; khởi tạo hover sau liftoff giả định; near-level flow/angle control; mode lỗi teaching subset. Chưa có boot/ARM/takeoff transfer, parser/realtime/concurrency firmware, anchored estimator/history replay, nguồn/thermal/propwash/ESC thực hoặc nghiệm thu bay. Ground contact dùng trạng thái plant, không phải touchdown detector đo thật. Mô phỏng chỉ minh họa nguyên nhân và đáp ứng dưới các giả định đã khai báo.

`actual-config.js` là snapshot JSON của `examples/sample_config.json`: 41 measurement fields giữ `null`, validation flags giữ `false`, `arm_allowed=false`. Mặc định mô phỏng được tạo riêng, không sinh flight gains và không thay template. Export `drone_tuning_sim_v1` JSON/CSV có `source_kind=synthetic`, khác schema flight-log của `examples/log_analysis.py`; không đưa thẳng CSV này vào tool cũ hoặc firmware.

Kiểm tra từ workspace:

```powershell
python -B -X utf8 docs/drone_manual/tuning_lab/tools/check_sim.py
node docs/drone_manual/tuning_lab/tools/browser_qa.cjs
```

Check math dùng fixtures Python độc lập từ `reference_core.py` cho 970 parity cases + behavioral invariants. Browser QA dùng Chrome headless cục bộ, profile riêng trong `artifacts/`, không phải phiên preview của người dùng; script cần Chrome tại đường dẫn Windows đã ghi và port loopback 9227 còn trống. Có kiểm inputs, A/B, dialogs, responsive, console và WebMCP test registry. Chrome ở host chưa có native `document.modelContext`: native WebMCP validation unavailable; shim chỉ kiểm schema/execute/readback, không chứng nhận browser integration production.

Evidence nằm trong `artifacts/` (không đóng gói/deploy): checks JSON, UI QA JSON, screenshots. Review độc lập: [TUNING_LAB_REVIEW.md](../working/TUNING_LAB_REVIEW.md), actual `gpt-6.1-sol/xhigh`; root triển khai/kiểm/tích hợp, không tự gán model/effort không được API xác nhận. Không dùng sub-agent viết/biên tập.
