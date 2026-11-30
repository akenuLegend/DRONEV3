# Bàn giao thực hành v1.1 — chapters 10–12

Tác giả: practical_v11, gpt-6.1-sol/high. Frozen DESIGN 1.0 giữ nguyên; không sửa firmware, reference_core, log_analysis, sample_config hoặc generator gốc 10_13_make_figures.py. Reviewer review_v11 đã chấp thuận derivation candidate symbolic Kvp≈1/tau_v, Kpos≈1/tau_h với model ideal, measured delay/response, replay uncertainty và fixture guards; không thêm absolute hardware gains/margin ổn định tự động.

## Nội dung

- 10: case geometry offset/observer replay, symbolic initial candidate velocity/height P, case thrust-stand tổng bốn motor ở voltage plateau, AW/modes/source-fault đối chiếu.
- 11: case translation scale/S_flow, hai pivot rotation/K_rot/lever arm; brake trước position, case bias/duration và anchor extension có điều kiện. F08 được sửa rõ sensor≈0/CG=−ω×r khi pivot optical origin, CG≈0 khi pivot CG.
- 12: G0–G12 thành bảng lộ trình link tới bài đầy đủ, một vòng A→B→A_RETURN có số tái tính, workbench chạy CSV đo/plot SVG, logging/reference và repeated acceptance.

Tổng 10–12 trước 10319 từ whitespace; source freeze 6473 từ (10:2008; 11:2012; 12:2453), giảm 3846 từ/37,3%. Rate P/D thuộc chapter09 của author_foundations; chapter12 dẫn về09, không duplicate case.

## Files và hình

Nguồn chương: chapters/10_altitude_hold.md, 11_horizontal_hold_and_anchor.md, 12_build_tuning_logging_and_acceptance.md.

Helper mới: examples/tuning_workbench.py, stdlib; input CSV đã decode/sync, ba kind height/thrust/xy; không decoder, gain selector hoặc flight PASS. Height dùng reference_core.AlphaBeta; thrust fit steady total N tại fixed V; XY fit S/K và held-out, fixture tolerances bắt buộc CLI do user đo. Trace CSV bảo toàn provenance, SVG split block/gap/singleton; no overwrite input, input/trace/SVG paths khác nhau; strict CSV guards.

Generator mới: figures/12_make_tuning_figures.py; tái tạo 3 editable SVG + examples/tuning_height.csv, tuning_thrust.csv, tuning_xy.csv, tuning_rollback.csv. Mọi dữ liệu synthetic; rollback là schema bài học rút gọn và không tương thích trực tiếp log_analysis.

Hình chèn thực sự: 10_tuning_height_thrust.svg (4 panels), 10_height_loop.svg (giữ), 11_tuning_xy.svg (4 panels), 11_xy_pipeline.svg (giữ), 12_tuning_rollback.svg (3 panels). Cũ 10_lag_response.svg, 11_bias_drift.svg, 12_step_decisions.svg không còn được chèn; giữ nguyên source/artifact. 13_windup.svg và chapter13 do nhóm foundations sở hữu.

Các plots có clipPath theo panel, ticks pulse integer/readable; root cần render lại 3 SVG mới sau source freeze. Tool actual SVG/CSV thử đã ghi build/tuning_height_plot.svg, tuning_height_trace.csv, tuning_xy_plot.svg, tuning_xy_trace.csv.

## Mapping số mục cho editor

| v1.0 | v1.1 |
|---|---|
| 10.1 geometry +10.2 observer | 10.1 case geometry/observer |
| 10.3 velocity/height | 10.2 cascade/candidate/G8 |
| 10.4 plant | 10.3 thrust-stand |
| 10.5 preload/AW/modes +10.6 source faults | 10.4 AW/transfer/sources |
| 10.7 tự kiểm | 10.5 tự kiểm |
| 11.1 calibration | 11.1 case S/K/two pivots |
| 11.2 frame/origin | 11.2 frame/origin |
| 11.3 brake +11.4 AW | 11.3 brake/AW |
| 11.5 drift | 11.4 drift case |
| 11.6 anchor | 11.5 anchor |
| 11.7 tự kiểm | 11.6 tự kiểm |
| 12.2 detailed gates | 12.1 roadmap |
| 12.3 tuning | 12.2 rollback case (rate details now09) |
| 12.4 logger +12.5 reference | 12.4 logger/reference |
| 12.6 metric tool | 12.5 metric/acceptance; new workbench at12.3 |
| 12.7 tự kiểm | 12.6 tự kiểm |

Các chapter links không fragment để build_book map tới title đang có. Root/editor cần quét prose § references/appendix locators, nhất là plant10.4→10.3 và preload10.5→10.4. Tác giả đã rg group0*/13* chưa tìm locators thật (chỉ numbers trùng).

## Kiểm đã chạy

- Generator chạy PASS; 3SVG/4CSV tái tạo bằng math/dataset, không simulation plant/gain.
- height CLI (omega20,gap0.02) → RMS0.00126272259268733m, raw offset0.080m, corrected mean≈0. omega4→RMS0.0134526425030338m.
- thrust CLI → fixed11.4V: hover1450us/kc20; fixed10.8V:hover1462us/kc22.2222. Interval hover nằm trong dữ liệu; tổng lực mg=5.886N với mass0.6kg/g9.81.
- xy CLI explicit synthetic tolerances1e−8rad/s/1e−6m/s → S[[0,1.25],[-1,0]], K[[0,0.5,0],[0.4,0,0]], held-out translation/rotation RMS≈numerical0, held-out static0.003m/s.
- height và XY actual-input SVG/trace CLI chạy PASS; XML/render cuối do root kiểm.
- rollback dataset501samples/run: A/A_RETURN RMS0.0282560293m, B0.0494480513m; B saturation91/501=0.1816367265, duration cận dưới0.90s.

Reviewer review_v11 đã đọc architecture/units/candidate-gain scope và xác nhận math/RMS/rollback khớp prose. 37 negative/input/plot/prewrite checks PASS gồm stationary gates/tolerances, CSV lỗi, singular fit, hover extrapolation, singleton SVG, output collisions/prevalidation và block check→fit→check cùng tên với gap ngắn. Tác giả thêm independent checks các published numeric results, physical negative-force/gap rejection, disjoint-block/singleton SVG và XML PASS. py_compile PASS. Generator đã chạy lại sau fix title/clip/ticks/block provenance.

Source freeze 10–12/helper/generator/datasets gửi root; root build/link/PDF/render là checks chốt toàn sách, chưa claim firmware build/flight. Không thay đổi kiến trúc DESIGN1.0.
