# Hướng dẫn Drone Tuning Lab 1.1

Mở `dist/index.html` bằng Chrome, Edge hoặc Firefox. Nếu đang mở bản cũ, tải lại trang. Không cần Internet hoặc cài thư viện. Nút **Hướng dẫn sử dụng** trên đầu trang có hướng dẫn tích hợp.

## Thử trong một phút

1. Chọn **01 · Rate PID — chống nhiễu moment**. Trang tự giữ cấu hình ban đầu làm **A**; **B** là cấu hình đang chỉnh.
2. Bấm **Thử P roll: 55 → 100**. Đây là số giả định để học trên model, không phải gain bay.
3. Đọc các thẻ góc lệch lớn nhất, RMS sai số rate, thời gian về vùng cân bằng và tỷ lệ lệnh bị giới hạn. Dòng **Δ B−A** cho biết thay đổi so với A.
4. Xem đồ thị: **A xám nét đứt**, **B xanh**, lệnh nét chấm. Hai lượt dùng chung trục và cùng thời điểm. Trang tự đưa con trỏ đến chỗ chênh lệch lớn nhất.
5. Bấm **Phát đoạn đáp ứng**. Hình drone, motor và con trỏ chạy đồng bộ; tốc độ mặc định0.5×. Kéo timeline hoặc bấm trên đồ thị để xem thời điểm cụ thể.
6. Bấm **Quay lại A** để đối chiếu lại. **Lấy B làm mốc A** lưu kết quả đã tính hiện tại làm mốc mới. **Đặt lại bài thử** phục hồi toàn bộ cấu hình của bài; đổi bài cũng khởi tạo lại A/B.

Mỗi thay đổi sẽ tính lại toàn lượt với tham số cố định. Animation là phát lại kết quả, không phải vặn gain giữa chuyến bay. Cấu hình không tự lưu khi đóng/tải lại trang; dùng xuất JSON nếu cần lưu hồ sơ.

## Chọn bài đúng hiện tượng

| Muốn khảo sát | Bài thử | Quan sát chính |
|---|---|---|
| Chống nhiễu, rung góc | 01 Rate PID | Roll, rate, motor trái/phải, thời gian trở về |
| Bám cao độ | 02 Độ cao | Rise10–90%, vượt lố, cao độ và collective |
| Giữ điểm trước gió | 03 Giữ XY | Quỹ đạo mặt bằng, độ trôi, tilt bù gió |
| Cảm biến gây trôi | 04 Flow bias | Chênh lệch estimate–truth; bật ước lượng B |
| Gain phản ứng xấu khi trễ | 05 Trễ actuator | Final/applied command, góc và rate |
| Hover model sai | 06 Khối lượng | Cao độ, collective, I vận tốc z và mode |
| Phản ứng khi mất dữ liệu | 07 Mất flow | Mốc data BAD, LAND, touchdown và timeout |
| Pitch/yaw, lỗi khác hoặc toàn bộ model | 08 Tự chọn | Chọn kịch bản và tín hiệu phù hợp |

Chỉ sáu đến tám tham số liên quan hiện ở mỗi bài. Bật **Hiện toàn bộ tham số** để truy cập đủ116 mục trong9 nhóm; tìm kiếm luôn tìm toàn bộ danh mục. Đổi từng tham số để biết nguyên nhân. Ô số sai miền được đánh dấu và không thay kết quả đã tính.

## Đọc màn hình

- **Đáp ứng A/B:** chọn cao độ, roll/pitch/yaw, rate, độ trôi, sai lệch vị trí, vận tốc đứng hoặc command. **Cận đoạn tác động** giúp nhìn quá độ; bỏ chọn để xem toàn lượt. KPI vẫn dùng cửa sổ ghi phía trên đồ thị.
- **Trạng thái mô phỏng:** nhìn từ trước để đọc roll; từ bên để đọc pitch; từ trên để đọc quỹ đạo XY; phối cảnh để xem tư thế tổng thể. Góc không phóng đại, vì vậy thay đổi nhỏ nên đọc bằng đồ thị và số. Front/side căn tại CG, không diễn tả độ cao tuyệt đối.
- **Motor & chuỗi điều khiển:** requested là controller muốn; final là sau allocation/giới hạn/quantization/slew; applied là command qua PWM và delay; force là lực model sau lag. Lệnh µs không phải moment N·m. A có marker riêng trên mỗi motor.
- **Cảm biến, estimate và tích phân:** mở phần chi tiết để xem dữ liệu đang hợp lệ, tuổi mẫu, nguồn độ cao và tích phân. Truth là trạng thái vật lý trong model; estimate là trạng thái controller suy ra.
- **Diễn biến:** bấm sự kiện để nhảy tới thời điểm đó. LAND hoặc FAULT có thể làm gain hết tác dụng do đổi mode/tắt controller.

FLU: +x trước, +y trái, +z lên; roll phải xuống dương, pitch mũi xuống dương, yaw CCW nhìn từ trên. Model dùng m/s/rad; biểu diễn góc bằng độ và cao độ bằng cm trên đồ thị có nhãn.

## Khi đổi tham số mà không thấy rõ tác động

Hover yên có sai số rất nhỏ nên gain mới có thể gần như không tác động. Dùng xung moment, bước cao độ hoặc gió. Chọn đúng đại lượng: yaw bias cần xem yaw và ước lượng; flow map cần chuyển động; hệ số bù điện áp chưa tác động khi điện áp bằng mốc11.6V; anti-windup cần có giới hạn/residual. Nếu sự kiện nằm sau thời lượng mô phỏng, tăng thời lượng hoặc giảm thời điểm tác động. Trang hiển thị các gợi ý này cạnh tham số.

“—” ở KPI nghĩa là chưa đạt hoặc không áp dụng, không phải0. Ví dụ: chưa đạt90% bước lệnh, target bị clamp làm bước0, không giữ vùng góc đủ lâu, hoặc đã rời HOLD. Tăng gain không bảo đảm tốt hơn; độ trễ, noise, giới hạn lực và estimator đều có thể chi phối đáp ứng. Khi đổi gió, target hoặc thời điểm tác động, A/B đã khác điều kiện thử; trang ghi rõ điều này.

## Lưu kết quả và phạm vi sử dụng

**Xuất cấu hình JSON** lưu A/B, metadata synthetic, bài thử và cửa sổ KPI. **Xuất trace/CSV** lưu state50Hz; **Xuất rate/motor250Hz** lưu động học và command nhanh để thấy rung/trễ. Hai CSV có schema riêng, không nhập trực tiếp vào công cụ flight-log hoặc firmware. Không có chức năng import/configure drone thật.

Đây là model giáo dục chưa hiệu chuẩn trên airframe: hover khởi tạo giả định, force tuyến tính cục bộ, contact/FSM teaching subset. Có thể nghiên cứu quan hệ nhân quả, chưa dùng dự báo bay thật hoặc chọn gain nghiệm thu. Các trường chưa đo của cấu hình thật vẫn null, flagsfalse, arm_allowed=false. Xem [MODEL.md](MODEL.md) cho hợp đồng và các phần chưa mô hình hóa.
