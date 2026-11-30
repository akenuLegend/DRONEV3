# Checkpoint — thiết kế drone và manual

Ngày cập nhật: **2026-10-03 (Asia/Saigon)**. Yêu cầu gốc: [DRONE_REBUILD_MULTI_AGENT_TASK.md](../../DRONE_REBUILD_MULTI_AGENT_TASK.md), toàn bộ prompt mục 6 và yêu cầu tiếp theo về review/cải thiện sách. Trạng thái: **HOÀN TẤT BẢN SÁCH 1.1; HOÀN TẤT WEB TUNING LOCAL v1.0**. Bản 1.0 được lưu tại `releases/manual_v1_0.zip`.

## Task mới 2026-10-03 — Drone Tuning Lab

Yêu cầu mới: một trang web tuning mô phỏng từ sách/code đã hoàn tất, thấy trạng thái hệ thống khi đổi tham số. Đã làm riêng tại [tuning_lab/](tuning_lab/README.md), mở [dist/index.html](tuning_lab/dist/index.html) trực tiếp bằng trình duyệt, không cần cài dependency/Internet/server. Không làm lại manual hoặc triển khai firmware.

**Local v1.0 hoàn tất:** 116 controls trong 9 nhóm, 10 kịch bản; scene phối cảnh dựa rigid-body6DOF/quaternion, trace ground-truth model vs estimate, PID cascade rate/angle/z/XY, geometry tại sample time, range alpha-beta/baro fallback, optical-flow compensation/odometry, final PWM/inverse/residual/AW đa rate. Có replay timeline, A/B cùng seed/kịch bản/thời lượng, rollback A và export JSON/CSV synthetic. [MODEL.md](tuning_lab/MODEL.md) map đủ 41 mục measurement_required thành hỗ trợ giả định hoặc contract-only; không claim đã mô phỏng phần cứng/firmware production đầy đủ.

Model uncalibrated/educational, hover-initialized sau liftoff giả định, teaching LAND/KILL/contact; contact dùng ground truth plant. Không boot/ARM/takeoff transfer/parser/realtime MCU/anchor replay/điện/thermal/nghiệm thu thật. True state trong UI là **thật của plant giả định**, không telemetry hoặc dự báo airframe đã identify. Mặc định được chọn riêng cho simulator, không là gain bay. Actual template snapshot equal `examples/sample_config.json`; 41 null, flagsfalse, arm_allowedfalse giữ nguyên. Không có hardware link.

| Vai trò task mới | Cấu hình thực tế | Phạm vi |
|---|---|---|
| root | API không xác nhận model/effort thực tế | UI/simulator, docs/checks/QA/integrity/checkpoint và Sites owner |
| /root/sim_design_review | **gpt-6.1-sol / xhigh**, được đặt trực tiếp khi spawn | Review hợp đồng trước viết, review code/runtime độc lập; chỉ ghi [TUNING_LAB_REVIEW.md](working/TUNING_LAB_REVIEW.md) |

Không dùng sub-agent viết/biên tập. Reviewer chốt **PASS cho phạm vi educational**; R01–R08 resolved. Root sửa flow bad eligibility ngay receipt, bottom velocity slew riêng, frequency-aware quantization tolerance, final inverse sau duty quantization, baro fallback observer mới, scene đúng geometry/CG và az proxy null/inactive ngoài airborne hover model.

Kiểm cuối root: **970 parity fixtures** độc lập từ `reference_core.py`, **36 behavior checks PASS** (10scenarios, deterministic seed, unique/gap, final inverse/residual, touchdown monotonic, KILL bypass/latch, bias/coupling/provenance); `tuning_lab/artifacts/checks.json`. Browser Chrome local headless **10 checks PASS**, input/recompute/A/B/dialog/exportJSON-CSV/mobile390/effective720viewport/console; không runtime exception/horizontal overflow; `artifacts/browser_qa.json`, desktop/mobile screenshots đã xem. Native WebMCP context chưa có tại host; test registry schema/execute/readback PASS, không nhận là native integration verification. Không có user-facing preview tool nên không mở browser preview thay thế.

Integrity hash-only PASS: **27/27 nguồn gốc**, **42/42 nguồn manual đã review**, PDF1.1 SHA256 `7468c4164288f68cd0fe2718c0d9e6e7a731def2ce8a0c298e4ac29c7b372108` nguyên; `artifacts/preservation.json`. Không rebuild hoặc chạy lại task sách đã xong. Không compile/nạp firmware/bay.

**Hosting chưa xuất bản.** Đã đăng ký Sites private `appgprj_6ac08445f56c8191957044646834ea4a`, manifest tại `tuning_lab/.openai/hosting.json`; expected origin `https://drone-tuning-lab.silly-stoat-5245.chatgpt.site` chỉ là địa chỉ dự kiến, chưa có deployment thành công. Git mới chỉ trong `tuning_lab/.git`, không tạo/sửa repo firmware gốc. Lệnh Sites source workflow bị **auto-review từ chối** vì user mới yêu cầu thiết kế trang, chưa authorize upload source ra Sites/destination; không push/package/deploy hoặc workaround. Đã hỏi người dùng cho phép publishprivate source/tài nguyên tuning_lab gồm snapshot config, hoặc giữ local. Sau khi được phép rõ, lấy credential mới cho cùng project_id (credential ban đầu expired), chạy workflow tại tuning_lab, publish private và poll status thành công rồi cập nhật checkpoint URL/commit/deployment. Nếu user chọn local, task không còn việc thiết kế/kiểm tra chờ; chỉ đóng trạng thái hosting.

## Kết quả hiện tại — bản sách 1.1

Đã rà toàn bộ mức đáp ứng task, biên tập tiếng Việt, thêm minh họa và ví dụ tuning/chỉnh phần cứng, rút phần lặp và hoàn tất lại bản xuất. DESIGN frozen v1.0 giữ nguyên; đây là phiên bản sách mới, không đổi kiến trúc hoặc firmware gốc.

| Agent mới | Cấu hình thực tế | Phạm vi ghi |
|---|---|---|
| /root/review_v11 | gpt-6.1-sol / xhigh | working/REVIEW_V1_1.md; đọc toàn task/sách, ma trận đáp ứng, review kỹ thuật bản mới |
| /root/edit_foundations_v11 | gpt-6.1-sol / high | Viết/biên tập chapters01–09,13; figures01–09; đọc biên tập cuối cả 13 chương sau bàn giao; working/EDITORIAL_V1_1.md |
| /root/practical_v11 | gpt-6.1-sol / high | chapters10–12, helper/CSV/hình tuning; sửa câu Việt rồi bàn giao editor đọc toàn sách; working/PRACTICAL_V1_1.md |
| root | Model/effort không có API xác nhận | Điều phối, front matter/appendices/README, build, checks/render và checkpoint |

**Bản xuất cuối: 94 trang thay vì 110**, giữ font nội dung 10,5 pt; đủ 13 chương, 23 hình nhúng và 54 bài thực hành đánh số, kèm tự kiểm/đáp án và phiếu đo trống. Thân 13 chương giảm 40.999 → 33.684 đơn vị tách bằng khoảng trắng (17,84%); không gọi đây là số từ tiếng Việt chuẩn. Bản 10–12 cuối là 9.085 đơn vị, không dùng số 6.473/37,3% của bản nén trung gian.

Review xác nhận bản trước nhìn chung đủ đầu ra, nhưng tuning chưa đủ case cụ thể và bài quay chương 11 còn mơ hồ về tâm quay. Đã sửa cùng các lỗi thuật ngữ/ký hiệu phát hiện khi rút gọn. [REVIEW_V1_1.md](working/REVIEW_V1_1.md) có ma trận yêu cầu, **14 finding đã đóng**, verdict kỹ thuật **PASS** và **42 hash nguồn**. [EDITORIAL_V1_1.md](working/EDITORIAL_V1_1.md) **PASS** cho bản in 94 trang; root kiểm độc lập tại [TECHNICAL_REVIEW_ROOT.md](working/TECHNICAL_REVIEW_ROOT.md).

Đã bổ sung 5 hình: lực nghiêng, đáp ứng rate P/D, height/thrust, XY và rollback; giữ 26 SVG nguồn trong thư mục, 3 đồ thị cũ không còn nhúng. Case mới gồm sửa connector theo sụt áp/nhiệt, tính hiệu chuẩn sáu mặt, geometry/observer, c_hover/k_c theo voltage, fit S/K đúng tâm quay, hãm vận tốc trước position, drift budget và A → B → A_RETURN. Công cụ `tuning_workbench.py` và 4 CSV có nguồn/nhãn synthetic rõ; không tự sinh gain bay hoặc nghiệm thu phần cứng.

Kiểm thực tế: reviewer chạy lại reference 7 nhóm, log 10 checks, analysis selfcheck; kiểm độc lập 2.000 mẫu rate và 37 trường hợp workbench, đều PASS. Root có thêm **19 known-answer/negative checks PASS**, chạy đúng 3 lệnh height/thrust/XY trong README và xem đồ thị từ CSV. Không thay code sau các kiểm đó. **27/27 file gốc không đổi**; DESIGN và 9 file code/config/form/log gốc của sách khớp archive 1.0.

PDF cuối **2.275.309 byte**, 13 bookmark, 36 liên kết nội bộ có đích; render **94/94 trang**. Không lỗi file-link/anchor/XML/trang rỗng/ký tự thay thế/chữ vượt trang. Root và editor xem toàn bộ 6 contact sheets và các trang kỹ thuật/biểu mẫu ở kích thước lớn. Root sửa spacing mục lục để bỏ trang gần rỗng và giữ tên `height/thrust` liền dòng trong bảng schema, không giảm font nội dung.

PDF SHA-256: `7468c4164288f68cd0fe2718c0d9e6e7a731def2ce8a0c298e4ac29c7b372108`. Bản `DRONE_BUILD_MANUAL.md/.html/.pdf`, `build/validation.json` và `build/completion.json` hiện thuộc **1.1**. Hoàn tất đối chiếu hash review/nguồn/bản xuất; xem completion để truy evidence.

**Không còn phần viết, review hay xuất sách đang chờ.** Chưa compile/nạp firmware mới, đo PWM/nguồn/timing/lực thật hoặc bay. Người dùng triển khai và đo theo sách; sample_config giữ các mục chưa đo `null`, cờ `false`, `arm_allowed=false`. Đây là phạm vi thực hành sau sách, không phải điểm chờ của nhiệm vụ manual.

## Mốc lịch sử — kết quả bản 1.0

Các số liệu bên dưới là lịch sử 1.0; bản xuất/manifest thời điểm ấy nằm trong ZIP 65 file. Các đường dẫn làm việc hiện đã được cập nhật sang 1.1 như phần đầu checkpoint.

- Pha A: khảo sát độc lập phần cứng/cảm biến và điều khiển; tổng hợp bằng chứng trong [AUDIT.md](AUDIT.md). Những thông số phần cứng chưa có bằng chứng được giữ là cần xác minh.
- Pha B: [DESIGN.md](DESIGN.md) frozen **v1.0**. Review chéo Extra High **PASS**, R01–R07 đóng; xem [DESIGN_REVIEW.md](working/DESIGN_REVIEW.md).
- Pha C: đủ **13 chương**, **21 SVG**, nguồn hình có thể sửa, **60 bài thực hành đánh số**, ví dụ số/code cùng câu tự kiểm và đáp án. Mỗi nhóm chương đã được bàn giao ownership trước biên tập.
- Pha D: review kỹ thuật `gpt-6.1-sol/xhigh` **PASS**, F01–F08 đóng và hash 19 file xác nhận; biên tập `gpt-6.1-sol/high` **PASS**, hash PDF/13 chương khớp manifest. Xem [FINAL_TECHNICAL_REVIEW.md](working/FINAL_TECHNICAL_REVIEW.md) và [EDITORIAL_REVIEW.md](working/EDITORIAL_REVIEW.md).
- Đã có PDF 110 trang, HTML, Markdown ghép và quy trình dựng lại; toàn bộ bản 1.0 nằm trong [archive](releases/manual_v1_0.zip).
- Không còn chương, hình, code ví dụ, review hoặc bản xuất đang chờ. Tuning/đo/bay do người dùng thực hiện theo sách; không phải công việc còn thiếu của nhiệm vụ viết manual.

## Agent và cấu hình thực tế

Các cấu hình sub-agent dưới đây được đặt trực tiếp khi tạo agent, không chỉ ghi tên vai trò trong prompt.

| Vai trò | Agent | Model | Effort | Đầu ra phụ trách |
|---|---|---|---|---|
| Điều phối, kiểm tra, ghép/xuất sách | root | Phiên hiện tại; API không công bố model thực tế | API không công bố effort thực tế | PROGRESS, build tools, front matter/appendices, kiểm chạy và bản xuất |
| Chủ trì kỹ thuật | /root/technical_lead | gpt-6.1-sol | xhigh | AUDIT.md, DESIGN.md |
| Khảo sát phần cứng/cảm biến | /root/audit_hardware | gpt-6.1-sol | xhigh | working/AUDIT_HARDWARE.md |
| Khảo sát điều khiển và review thiết kế | /root/audit_control | gpt-6.1-sol | xhigh | working/AUDIT_CONTROL.md, DESIGN_REVIEW.md |
| Viết chương01–05 | /root/author_foundations | gpt-6.1-sol | high | chapters/01..05, figures/01..05 |
| Viết chương06–09 và host kernels | /root/author_systems | gpt-6.1-sol | high | chapters/06..09, figures/06..09, reference_core/selfcheck |
| Viết chương10–13 | /root/author_foundations, tái dùng | gpt-6.1-sol | high | chapters/10..13, figures/10..13, log/config/forms |
| Biên tập toàn 13 chương và kiểm PDF | /root/author_systems, tái dùng sau bàn giao | gpt-6.1-sol | high | chapters sau bàn giao, EDITORIAL_REVIEW.md |
| Review kỹ thuật sách cuối | /root/audit_control, tái dùng | gpt-6.1-sol | xhigh | FINAL_TECHNICAL_REVIEW.md |

Đã dùng hai tác giả High rồi tái dùng cho nhóm10–13, không tuyên bố có tác giả thứ ba. Việc tạo tác giả thứ ba và khởi động lại technical_lead từng bị `agent thread limit reached`; tái dùng audit_control hiện hữu để review cuối đã thành công. Có gián đoạn usage limit; tiếp tục bằng các agent hiện hữu, giữ đúng model/effort. Các giới hạn tạm thời đã được vượt qua để hoàn thành review thực tế; không còn bàn giao review bị treo. Root không tự nhận model/effort mà công cụ không xác nhận.

## Đầu ra và quyền ghi đã chốt

- `chapters/`: 13 file nguồn, đã CHAPTERS_FREEZE sau F08.
- `figures/`: 21 SVG và 3 generator. Ảnh phần cứng từ repo có nhãn nhận dạng/giới hạn; đồ thị nhân tạo có nhãn minh họa. Root chỉnh riêng khoảng trống hộp height cuối và nguồn generator sau tác giả bàn giao, không đổi phương trình.
- `examples/`: kernel Python giáo dục, các selfcheck, log_analysis, CSV synthetic, config không ARM được, phiếu đo Markdown/CSV trống và README lệnh chạy.
- `tools/`: build_book, render_figures, verify_sources và requirements pinned.
- `build/`: hashes/evidence chạy host, validation, completion.json, ảnh render 110 trang/contact sheets.
- `working/`: hai audit độc lập, review thiết kế, review kỹ thuật cuối, biên tập và kiểm tra của root.
- Firmware và tài liệu gốc trong `main/`, `drone_alt_hold_1m/` cùng file task được bảo toàn. `.manual_tooling/` là dependency/cache xuất sách cục bộ; không sửa môi trường Arduino ngoài workspace.

## Kiểm tra thực tế đã hoàn tất

| Kiểm tra | Kết quả | Evidence |
|---|---|---|
| Reference kernels/demo trên host | 7 nhóm PASS, gồm 1000 allocation cases; demo chạy được | build/reference_checks.json; build/root_checks_2026_10_02.json |
| Log CLI sau guard CSV/source preservation cuối | 10 negative/metric checks PASS; author analysis selfcheck PASS; sample CLI PASS | build/final_example_checks.json; build/illustrative_analysis.json |
| Review toán độc lập xhigh | 4000 projection/priority cases và residual dt không đều PASS; fit S/K đúng | working/FINAL_TECHNICAL_REVIEW.md |
| Bảo toàn nguồn | 27/27 file gốc không đổi SHA-256 | build/source_manifest.json; build/source_integrity.json |
| Cấu hình/phiếu đo | 41 mục cần đo null, verified=false, arm_allowed=false; ô kết quả còn trống | examples/sample_config.json; measurement_forms.md/.csv |
| Ghép/links/hình | Đủ 13 chương/21 SVG; 0 local-link/anchor/XML errors | build/validation.json |
| PDF | 110 trang, 2.458.804 byte, 13 bookmark, 108 internal links có đích; không empty/replacement/outside-page errors | build/validation.json |
| Render/visual | Render 110/110; root và editor xem 7 contact sheets; đọc full-size các trang kỹ thuật/biểu mẫu; header PASS/FAIL cuối đã sửa | build/rendered/; working/EDITORIAL_REVIEW.md; TECHNICAL_REVIEW_ROOT.md |

Lượt chạy log cuối dùng dữ liệu **synthetic**, không phải log bay: window5–35s,1495samples, heightRMS≈0,004811m, XYradiusRMS≈0,058127m, gap lớn nhất0,14s. Các số này chỉ minh họa cách đọc công cụ; không được dùng để nghiệm thu drone.

PDF cuối SHA-256: `DB5FFA922B6009E8C90AFFB54055D48BEC2A05CC37DDC73F5171FA1E17F78C3D`. Hash của 13 chương, DESIGN, examples, hình và các bản xuất nằm trong `build/validation.json`; reviewer giữ hash đúng phạm vi riêng. Đã đối chiếu lại 19 hash kỹ thuật, 13 hash chương biên tập, PDF và toàn bộ source/artifact manifest: khớp; lưu tại `build/completion.json`.

## Môi trường và giới hạn bằng chứng

Không có AGENTS.md trong workspace; AGENTS.md toàn cục đã đọc và trống. Không có git repo để commit. Python3.14.3, Markdown3.11, PyMuPDF1.28.2, Pillow12.3.0; Chrome/SegoeUI xuất PDF tiếng Việt. Thư viện nằm trong `.manual_tooling/`; dùng `--browser-no-sandbox` cho HTML local tự tạo vì host này hạn chế sandbox con Chromium. Các phiên bản được lưu tại `build/python_environment.json`.

Chưa compile/nạp firmware mới hoặc nghiệm thu board/bench/flight. Arduino CLI có sẵn nhưng đọc core packages bị hạn chế bởi sandbox/symlink; nhiệm vụ đã được kiểm bằng ví dụ host. Code giáo dục chưa triển khai parser/clock map/reorder, backend PWM, full FSM/atomic, calibrated plant hoặc anchored estimator production. Thiết kế và sách mô tả cách người dùng triển khai/kiểm các phần đó.

Cell/chemistry pin, motor/KV/cánh/ESC, khối lượng/CG, rail/breakout, latency/noise, S_flow/K_rot, pulse/hover/thrust slope và gains chưa đo vẫn là cần xác minh hoặc phương án có điều kiện. 80–100cm là vùng setpoint mong muốn, không tự coi là dung sai. Tiêu chí nghiệm thu đề xuất và quy trìnhG0–G12 nằm ở chương12.

## Khi tiếp tục hoặc sửa sách

Nhiệm vụ hiện đã hoàn tất; không cần khảo sát lại. Đọc README để dựng lại sau khi sửa nguồn. Nếu đổi math/code/hardware contract, cập nhật DESIGN/version, chương/hình ảnh hưởng, review kỹ thuật đúng phạm vi và chạy lại checks liên quan; sau đó export/render và cập nhật hashes/checkpoint. Các chỉnh bố cục đơn thuần cần xem lại những trang ảnh hưởng.
