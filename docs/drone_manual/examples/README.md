# Mã tham chiếu và dữ liệu học tập

Các file trong thư mục này là bài học chạy trên máy tính hoặc cấu hình/biểu mẫu để bạn hoàn thiện khi đo phần cứng. Chúng không giao tiếp với ESC và không thay thế firmware gốc. Mọi dữ liệu sinh để minh họa phải mang nhãn minh họa, tách khỏi log thực.

- `reference_core.py`: các thuật toán SI/hệ trục theo DESIGN; xem docstring từng hàm để biết phạm vi mô hình.
- `reference_selfcheck.py`: kiểm tra các quan hệ dấu, toán và hành vi độc lập được trình bày trong sách.
- `log_analysis.py`: phân tích log theo schema của ví dụ; đọc hướng dẫn bằng `--help`, kiểm tra đơn vị và cửa sổ đánh giá trước khi dùng với log thật.
- `log_selfcheck.py`: kiểm số đo sai số đã biết và các trường hợp dữ liệu sai; tất cả đầu vào kiểm tra là dữ liệu tạo trên máy tính.
- `13_analysis_selfcheck.py`: kiểm thêm khoảng mất bản ghi, dữ liệu CSV không đủ trường và bảo toàn CSV gốc khi xuất báo cáo JSON.
- `sample_config.json`: cấu hình mẫu. Trường cần đo chưa được điền bằng tham số bay giả định.
- `measurement_forms.*`: biểu mẫu trống để ghi nhận dạng phần cứng, phép đo, tuning và nghiệm thu.
- `illustrative_log.csv`: dữ liệu minh họa; không phải chuyến bay đã đo.
- `tuning_workbench.py`: xử lý CSV đã đồng bộ thời gian để kiểm mốc độ cao/observer, fit đường lực đẩy gần hover và hiệu chỉnh flow. Chạy offline bằng Python chuẩn; xuất kết quả, trace CSV và hình SVG từ dữ liệu đầu vào, không tự chọn gain.
- `tuning_height.csv`, `tuning_thrust.csv`, `tuning_xy.csv`: dữ liệu **synthetic** cho các case chương 10–12; có metadata phân biệt với số đo thật.
- `tuning_rollback.csv`: dữ liệu synthetic của case A → B → quay lại A ở chương 12; schema phục vụ hình minh họa, không đưa trực tiếp vào `log_analysis.py`.

Từ thư mục gốc workspace, chạy selfcheck và xem trợ giúp:

```powershell
python -X utf8 docs/drone_manual/examples/reference_selfcheck.py
python -X utf8 docs/drone_manual/examples/log_analysis.py --help
python -X utf8 docs/drone_manual/examples/log_selfcheck.py
python -X utf8 docs/drone_manual/examples/13_analysis_selfcheck.py
python -X utf8 docs/drone_manual/examples/log_analysis.py docs/drone_manual/examples/illustrative_log.csv --start 5 --end 35 --json-out docs/drone_manual/build/illustrative_analysis.json
```

Chương 6–9 giải thích thuật toán; chương 10–13 giải thích tích hợp, phân tích log và các phép thử. Các con số trong selfcheck chỉ nhằm tạo trường hợp kiểm tra có kết quả biết trước. Đổi thuật toán thì sửa DESIGN và chương liên quan, sau đó cập nhật ví dụ cùng phép kiểm có ý nghĩa vật lý.

Cửa sổ 5–35 s trên CSV đi kèm là bài học có chủ ý: có khoảng mất bản ghi, saturation và flow invalid. Kết quả chỉ minh họa cách đọc báo cáo. Khi dùng CSV đo thật đã đồng bộ với camera/thước độc lập, thêm `--require-measured`; cờ này kiểm metadata, còn bạn phải xác minh phép đo, calibration và đồng bộ thời gian. Công cụ không tự cấp kết luận nghiệm thu.

## Chạy các case tuning mới

Các lệnh sau dùng đúng dữ liệu synthetic đi kèm. Tham số observer và dung sai rất nhỏ của fixture lý tưởng chỉ dùng để tái tạo bài học; khi đo thật phải chọn từ nhiễu, độ không chắc chắn của tham chiếu và khoảng lấy mẫu thực tế. Đọc chương 10–12 trước khi lập phép đo.

```powershell
python -X utf8 docs/drone_manual/examples/tuning_workbench.py height docs/drone_manual/examples/tuning_height.csv --omega 20 --gap-max-s 0.05 --trace-out docs/drone_manual/build/height_trace.csv --svg-out docs/drone_manual/build/height_trace.svg
python -X utf8 docs/drone_manual/examples/tuning_workbench.py thrust docs/drone_manual/examples/tuning_thrust.csv
python -X utf8 docs/drone_manual/examples/tuning_workbench.py xy docs/drone_manual/examples/tuning_xy.csv --still-rate-max-rad-s 1e-8 --fixture-speed-tolerance-m-s 1e-6 --plot-gap-max-s 0.05 --trace-out docs/drone_manual/build/xy_trace.csv --svg-out docs/drone_manual/build/xy_trace.svg
python -X utf8 docs/drone_manual/tools/check_tuning_workbench.py
```

Kết quả đối chiếu: case height cho RMS khoảng 0,001263 m với `omega=20`; thrust ở 11,4 V cho `c_hover=1450 µs`, `k_c=20 µs/(m/s²)`, ở 10,8 V cho `1462 µs` và khoảng `22,222 µs/(m/s²)`; XY khôi phục `S=[[0,1.25],[-1,0]]`, `K_rot=[[0,0.5,0],[0.4,0,0]]`, còn đoạn kiểm đứng yên có bias 0,003 m/s. Đây là kết quả tính từ dữ liệu dựng sẵn, không phải mức đạt của drone.

Để dùng CSV đo thật, lấy schema từ docstring/`--help`, điền `dataset_kind=measured`, `run_id`, `config_id` nhất quán và giữ bản CSV gốc. Height cần offset đã quay về W tại timestamp đo; thrust cần lực tổng bốn motor theo N, mass theo kg và từng plateau điện áp đã xác minh; XY cần reference tại CG, gyro đã sửa bias cùng timestamp, các đoạn fit và kiểm độc lập với đúng tâm quay. Không gom các điện áp khác nhau vào một plateau bằng cách làm tròn nhãn. Workbench từ chối dữ liệu sai và đường xuất trùng đầu vào; nó không xác nhận chất lượng phép đo vật lý.

Nguồn tái tạo hình/dữ liệu mới: `figures/09_rate_case.py` và `figures/12_make_tuning_figures.py`. Selfcheck 19 trường hợp của workbench dùng đáp án độc lập và fixture tổng hợp, lưu evidence tại `build/workbench_selfcheck_v1_1.json`.
