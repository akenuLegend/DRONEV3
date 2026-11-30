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
