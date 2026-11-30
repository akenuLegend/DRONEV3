# Sổ tay drone

## Bản hiện hành: `drone-alt-hold-manual.html`

Từ ngày 30-11-2026, bản nên đọc là [drone-alt-hold-manual.html](drone-alt-hold-manual.html).
Đó là một file HTML duy nhất, không cần thư mục `figures/`, mở trực tiếp bằng trình duyệt.
Nội dung khớp firmware `drone_alt_hold_1m` cấu hình `0xA41F1206`: mục tiêu 1,00 m,
phân bổ core và task, tần số, chuỗi lọc, ước lượng, các vòng điều khiển, failsafe,
quy trình thử, bảng so với ArduPilot, Betaflight, PX4 và việc nên làm tiếp.
Nguồn chuẩn của mọi con số vẫn là `drone_alt_hold_1m/docs/PARAMETERS.md`.

Sách 1.1 bên dưới được viết cho một thế hệ firmware trước (mục tiêu 80 đến 100 cm,
tên file và cấu hình cũ). Phần lý thuyết của nó vẫn dùng được, còn mọi chi tiết về
code thì theo bản HTML gọn và tài liệu trong `drone_alt_hold_1m/docs/`.

## Sách 1.1 (bản cũ)

Hoàn tất bản sách **1.1 ngày 02-10-2026: 13 chương, 23 hình nhúng, 54 bài thực hành và PDF 94 trang**. Giảm 16 trang so với bản 1.0, giữ cỡ chữ nội dung 10,5 pt. Thiết kế tiếp tục dùng DESIGN v1.0; review kỹ thuật `gpt-6.1-sol/xhigh` và biên tập `gpt-6.1-sol/high` đều PASS.

Bản này thêm hình lực khi nghiêng, case chỉnh P/D, sửa nguồn, hiệu chuẩn sáu mặt, sửa mốc cao độ, đo lực đẩy theo điện áp pin, hiệu chỉnh flow và thử A → B → quay lại A. Các case có dữ liệu minh họa, cách đo thật, nơi sửa cấu hình, điều kiện giữ/hoàn tác và cách kiểm lại. Nội dung lặp được rút gọn; thân 13 chương giảm 17,84% số đơn vị tách theo khoảng trắng, không coi đó là số từ tiếng Việt chuẩn.

- `DRONE_BUILD_MANUAL.pdf`: bản đọc/in hoàn chỉnh.
- `DRONE_BUILD_MANUAL.html`: bản đọc trong trình duyệt, tài nguyên hình nằm ở `figures/`.
- `DRONE_BUILD_MANUAL.md`: nguồn sách ghép từ `front_matter.md`, 13 file trong `chapters/` và `appendices.md` nếu có.
- `AUDIT.md`, `DESIGN.md`: bằng chứng và nguồn kỹ thuật thống nhất.
- `PROGRESS.md`: checkpoint, cấu hình model/effort và việc còn lại.
- `examples/`: mã học tập chạy độc lập; không thay thế firmware gốc.
- `figures/`: hình và nguồn có thể sửa.
- `build/validation.json`, `build/rendered/`: kết quả kiểm tra và render PDF.
- [REVIEW_V1_1.md](working/REVIEW_V1_1.md): ma trận đáp ứng task, 14 finding đã đóng và 42 hash nguồn đã review kỹ thuật.
- [EDITORIAL_V1_1.md](working/EDITORIAL_V1_1.md), [TECHNICAL_REVIEW_ROOT.md](working/TECHNICAL_REVIEW_ROOT.md): biên tập/bản in và kiểm tra độc lập của root.
- `working/DESIGN_REVIEW.md`: review thiết kế frozen; các báo cáo FINAL_TECHNICAL_REVIEW/EDITORIAL_REVIEW cũ thuộc bản 1.0.
- `build/final_example_checks.json`, `build/source_integrity.json`: evidence chạy ví dụ và bảo toàn 27 file gốc.
- `build/completion.json`: trạng thái hoàn tất và đối chiếu hash bản xuất với hai báo cáo review cuối.
- `build/workbench_selfcheck_v1_1.json`, `build/tuning_cli_checks_v1_1.json`: 19 kiểm tra độc lập của công cụ mới và kết quả chạy ba lệnh mẫu.
- `releases/manual_v1_0.zip`: bản 1.0 gồm PDF và nguồn được giữ để đối chiếu.

Trong `figures/` có 26 SVG nguồn; 23 hình được nhúng vào sách. Ba đồ thị cũ `10_lag_response.svg`, `11_bias_drift.svg`, `12_step_decisions.svg` được giữ làm tài liệu, đã được thay bằng các case mới trong sách. Hình lực là SVG viết trực tiếp; đồ thị rate và ba hình tuning có generator/dữ liệu đi kèm.

Mã tham chiếu và công cụ chạy trên máy tính đã được kiểm. Firmware mới chưa được compile/nạp lên board hay nghiệm thu bay trong task viết sách; thông số phần cứng, calibration và tuning thực tế cần được đo theo sách. Cấu hình mẫu tiếp tục giữ các mục chưa đo là `null`, cờ xác minh `false` và `arm_allowed=false`.

### Dựng lại sách 1.1

Từ workspace `D:/drovev3`, dùng Python 3 và Chrome hoặc Edge:

```powershell
python -m pip install --target .manual_tooling -r docs/drone_manual/tools/requirements.txt
python -X utf8 docs/drone_manual/tools/build_book.py --pdf --check --render
```

Các thư viện được cài tại `.manual_tooling/` để không thay môi trường Python toàn máy. Nếu Chrome/Edge nằm ở vị trí khác, đặt biến `MANUAL_BROWSER` tới executable. Khi chỉ cần Markdown và HTML, bỏ `--pdf --check --render`. Công cụ dùng nội dung và hình local; không nạp firmware, không cần CDN để hiển thị công thức.

Ở môi trường Windows bị giới hạn quyền khởi tạo subprocess của Chromium, thêm `--browser-no-sandbox` khi in **HTML local do quy trình này tạo**. Không cần tùy chọn đó trên máy bình thường. PDF trong task được in theo cách này vì sandbox con của Chrome không khởi động được trong host hiện tại.

Sau khi sửa chương, dựng lại sách; đọc `build/validation.json`, xem các contact sheet và trang render ở `build/rendered/`. Kiểm tra ví dụ theo README riêng trong `examples/`.

PDF chứa hình, liên kết mục lục, bookmark từng chương và số trang; có thể gửi riêng file PDF. Để gửi bản HTML, giữ thư mục `figures/` đi cùng. Các liên kết tới source/audit trong HTML cần giữ cấu trúc workspace nếu muốn mở lại bằng chứng gốc.
