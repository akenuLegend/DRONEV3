# Rà biên tập tiếng Việt và bản in

Người thực hiện: agent `author_systems`, model `gpt-6.1-sol`, reasoning effort **High**. Ngày: 2026-10-02. Đây là lượt biên tập High; review kỹ thuật xhigh do agent khác thực hiện.

## Phạm vi và trạng thái

Đã đọc đủ 13 chương và biên tập nội dung được bàn giao. Đối chiếu các thuật ngữ, ví dụ, giới hạn của reference code và chú thích với DESIGN v1.0/PASS cùng các quyết định R01–R07 đã đóng. Không sửa firmware, DESIGN, bộ build sách hoặc mã nguồn biểu mẫu. Không coi lượt biên tập là chứng nhận firmware chạy trên bo mạch hay nghiệm thu bay.

Nguồn chương 01–13 đã freeze và khớp manifest của PDF cuối. Reviewer `audit_control` xhigh đã xác nhận phần hướng dẫn fit `S_flow`/`K_rot` mới bổ sung ở 11.1: thứ tự phép nhân, dấu, đơn vị và số minh họa đúng; điều kiện đo/loại dữ liệu/kiểm độc lập đủ rõ. Đã rà PDF nháp 108 trang và PDF cuối 110 trang. **Verdict biên tập: PASS**, trong phạm vi nội dung và bố cục đã ghi dưới đây.

## Các điểm đã sửa

- Chuẩn hóa tiêu đề chương/mục, nhãn thực hành và caption dạng *Hình N.n.*. Bổ sung thuật ngữ tiếng Việt ở lần giải thích đầu, giữ tên field/API/contract tiếng Anh khi cần đối chiếu mã và log. Sửa khoảng trắng giữa số và đơn vị; giữ dấu chấm thập phân trong tuple/code để không lẫn dấu phẩy ngăn thành phần.
- Chương 01–05: làm rõ vòng phản hồi, khung tọa độ, giới hạn chấp hành, dấu và đại lượng PID. Chương 04 nhấn mạnh thử ESC không cánh chỉ xác minh xung/stop/phản ứng trên bàn; chưa chứng minh tương thích 200 Hz dưới tải. Nếu thiếu bằng chứng, phải dùng rate hãng xác nhận, cập nhật manifest/backend/timing và đo trước khi bay.
- Chương 06–09: làm rõ phạm vi toolchain chưa compile bo mạch, firmware riêng cần triển khai, tính thời gian thật và mẫu đo duy nhất, mốc CG/sensor/bottom, feedback AW từ inverse đầu ra cuối, KILL callback đã xác thực so với mô hình bool trên host. Sửa ví dụ chu kỳ điều khiển và chú thích để người học theo được từng lệnh/trạng thái.
- Chương 10–11: phân biệt điều khiển đáy với observer CG, PWM/gia tốc proxy với lực đẩy đã đo, nguyên điểm ARM với reset ở hold. Bổ sung cách tính ma trận `S_flow` từ hai hướng độc lập và `K_rot` từ các cặp rate trái dấu; nêu loại dữ liệu suy biến, kiểm lượt độc lập và giữ cấu hình chưa xác minh. Số minh họa không phải calibration bay.
- Chương 12: giải thích các chỉ số log, đồng bộ tham chiếu, throughput và cận dưới. Các budget UART ghi số nguyên rõ ràng. RMS theo mẫu, khoảng mất bản ghi và dữ liệu synthetic không bị diễn giải thành độ chính xác bay hoặc thời lượng sự kiện đã đo đầy đủ.
- Chương 13: Việt hóa phần chẩn đoán, thực hành và lời giải; tách bão hòa, windup, thiếu lực; tách lag, bias, scale; tách mất cảm biến, điều khiển chưa đủ điều kiện và logger mất bản ghi. Giữ chính xác đơn vị bộ tích lũy rate cũ `[deg]` và công thức độ lớn sai số do độ lệch thời gian.
- Finding F08 ở chương 07 và gate G5 chương 12 đã sửa đồng bộ: quay quanh optical origin cố định thì vận tốc sensor sau bù gần 0, còn vận tốc CG có thể bằng `−(omega×r_sensor)_xy`; quay quanh CG cố định thì vận tốc CG cuối gần 0. Đây là sửa điểm tham chiếu của tiêu chí thực hành, không đổi kernel hay mô hình.

## Chất lượng tutorial và thực hành

Mỗi chương có giải thích cơ chế, ví dụ số, liên hệ phần cứng/firmware đang thiết kế và bài tự kiểm có đáp án. Các bài thực hành nêu đầu vào, hành động có thứ tự, kết quả mong đợi, trường hợp không đạt và điều kiện dừng. Các gain, pulse, mô hình plot và thông số đề xuất có nhãn minh họa/giới hạn; không được trình bày như cấu hình bay đã nghiệm thu.

Reference Python được giới thiệu là các kernel giáo dục trên host, không phải firmware board. Các chương phân biệt helper đã thực hiện với pseudocode production. Clock mapping/unwrap/reorder, driver/parser thực, backend thời gian thực, cấu hình production, FSM đầy đủ, concurrency atomic và anchor chưa được helper triển khai đầy đủ. Các kiểm tra host không chứng minh chất lượng phần cứng hoặc khả năng bay.

Kiểm tra link Markdown cục bộ trên đủ 13 chương đã chạy: **0 link hỏng**. Đếm caption: **21**, khớp bộ hình hiện tại; đếm thực hành: **60**. Các nguồn ngoài giữ đường dẫn tài liệu gốc; lượt biên tập này không tuyên bố đã truy cập lại mọi nguồn ngoài.

## Rà hình và PDF nháp

Đã xem toàn bộ 7 contact sheets của bản nháp 108 trang để rà bố cục, trang trắng, bảng/công thức bị cắt và hình bị đè. Đã đọc ở kích thước trang các trang 62 (cascade), 73 (height), 78 (preload và bảng lỗi range), 99 (bảng tra triệu chứng). Các hình 06–09 trước đó được xem bản render SVG riêng ở kích thước lớn.

Không thấy lỗi cắt/đè trong các trang đã xem. Bảng tra lỗi 5 cột trang 99 vẫn đọc được; công thức preload trang 78 đủ ký hiệu và đơn vị. Đường phản hồi AW về Rate PID đã được thêm vào hình 9.1 và hiển thị rõ ở trang 62. Chú thích hình phân biệt minh họa với kết quả đo. Hình chiều cao chương 10 đang được root đưa bản nhãn xuống dòng mới vào export cuối.

Root báo bộ kiểm tự động bản nháp có 13 bookmarks và không có lỗi link/anchor/XML/trang rỗng/ký tự thay thế/vượt biên. Đây là kết quả do root thực hiện, tách khỏi việc xem trang chọn lọc ở trên. Root đang cải thiện khoảng trống biểu mẫu và ngắt trang phụ lục D cho bản in.

## Kiểm PDF cuối và verdict

Đã xem lại **đủ 7 contact sheets của 110 trang** sau các sửa nguồn F08, bổ sung hiệu chuẩn và prose chương 13. Đã đọc full page 52 (F08), 73 (hình height mới), 108–110 (biểu mẫu). Hình height có nhãn xuống dòng và hộp cao hơn, không bị cắt; bài thử optical-origin/CG ở trang 52 dùng đúng điểm tham chiếu. Biểu mẫu bắt đầu ở trang riêng, có ô trống để điền và tiêu đề D/D.1–D.5 đúng.

Phát hiện một lỗi bố cục nhỏ ở header cuối trang 110: `PASS/FAIL` bị ngắt giữa từ. Root đã sửa CSS cột cuối, giữ nguyên nguồn chương/code/hình. Sau export CSS cuối, đã đọc lại **full page 108, 109, 110**: header `PASS/FAIL` liền mạch; không phát hiện clip/đè mới. Bản CSS cuối vẫn 110 trang, nên bằng chứng xem đủ contact sheets và trang 52/73 của lượt ngay trước vẫn áp dụng cho nội dung đã freeze. Không tuyên bố đã đọc toàn bộ 110 trang ở full resolution.

Đã đọc `build/validation.json` cuối: 110 trang, 2 458 804 byte, 21 SVG, 13 bookmarks, 108 internal links được phân giải; các danh sách lỗi link/anchor/XML/trang rỗng/ký tự thay thế/vượt biên đều rỗng. Các kiểm tự động do root thực hiện. Đã tự tính lại SHA256 của PDF và 13 nguồn chương: khớp manifest cuối.

**PASS biên tập cuối.** Không còn finding mở về nội dung hoặc bố cục trong phạm vi review này. Lượt sửa CSS cuối không đổi nguồn chương, code hoặc hình; hình height mới đã được root đưa vào manifest trước lượt này. PASS này không thay thế review kỹ thuật xhigh, compile MCU, thử bench dưới tải hoặc nghiệm thu bay.

PDF: `DRONE_BUILD_MANUAL.pdf`  
SHA256: `db5ffa922b6009e8c90affb54055d48bec2a05cc37ddc73f5171fa1e17f78c3d`

Nguồn chương đã đối chiếu SHA256:

| Chương | SHA256 |
|---|---|
| 01 | `d53c0c094b8b3894b5438b659dff23a8dd291e29c541f90b6fbae0841c24c9c6` |
| 02 | `98cd679d3c37b64c29e576647ff17a5de055e448632417e2f3e26031cf5a1269` |
| 03 | `eabdbccf1c9d1c02404bb75550cde510315133da8e8487e14ccebbba443325db` |
| 04 | `fedf2088780eccbdf70ef8450127020aca1277063cf88bbb681bc9ae40891cc3` |
| 05 | `104c63a32cb0aef0e60911ee5f54465012d98c3623f182c806aeb140fde1554b` |
| 06 | `6e7f77c03e4d82acdfbf7fae5ecc6f822cc325d2e9b8ca4d8f9627f2be977419` |
| 07 | `7582a2b554127c9f96fa63aad9b65aa19d8ce00d2dfcf18813d7cef194569ee6` |
| 08 | `8c8048602bb710522193ce88a7fa4714d0798ea96ba4529769a6467f8a33da59` |
| 09 | `279a660fd75506f76b5c98b45685871cf58681c81e51085a62fb2be5abb4763b` |
| 10 | `4efc26815336535e49904e797ce76480a38ff134076806822199a14b24b90cb6` |
| 11 | `2000e7386ae89c7055ebcad588df45b71be6604f3d816ad1a9cfe8d87b772812` |
| 12 | `6cc31861ad7f8e30d660dd5e4304d5b9466637343bb4fd79537bdcbf497fc486` |
| 13 | `bd086214bf7ef61dd7bc99f8d4630dbb6b1acb88d5b2fe461c26d316b27fedb5` |
