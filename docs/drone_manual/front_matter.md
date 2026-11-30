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
