# Review yêu cầu và kỹ thuật manual v1.1

Ngày 2026-10-02. Reviewer `/root/review_v11`, model `gpt-6.1-sol`, effort `xhigh`, cấu hình role được root đặt khi tạo agent theo yêu cầu người dùng. Root phải ghi giới hạn tự nhận biết model/effort của phiên điều phối riêng, không suy cấu hình root từ tên vai trò.

**Trạng thái: PASS kỹ thuật và nội dung manual v1.1 trên nguồn frozen ở §6; V11-01–14 đã đóng.** Chỉ ghi file review này. Không sửa chương, DESIGN, firmware hoặc code ví dụ. Thiết kế hệ thống vẫn là DESIGN frozen v1.0; “v1.1” là lần cải thiện sách, chưa phải thay architecture.

## 1. Phạm vi và cách hiểu kết luận

Đã đọc task gốc, PROGRESS, AUDIT, toàn bộ 13 chương, phần hợp đồng DESIGN liên quan, README/config/phiếu đo của examples và các review v1.0. Các kết luận khảo sát cũ đã có evidence source; không khảo sát lại firmware đại trà. Đối chiếu trục, units, mốc CG/sensor/đáy, sample ownership, observer, flow, mixer, AW, mode/fault và phạm vi host tests. Lần này tập trung vào yêu cầu mới: minh họa dễ hiểu, ví dụ chỉnh thực tế, từ nền tảng tới thực hành, giảm lặp mà giữ điều kiện áp dụng.

Các từ “đạt” bên dưới nghĩa là nội dung thiết kế/manual đáp ứng yêu cầu trong phạm vi evidence đã đọc. Chưa compile/nạp firmware mới, đo điện/PWM/plant, tuning hoặc bay. Không chờ những phép đo đó để hoàn tất sách; sách phải chỉ rõ người dùng đo và kiểm chúng thế nào. Những giá trị chưa đo trong sample_config vẫn null/false, `arm_allowed=false`.

## 2. Ma trận yêu cầu → bằng chứng → kết luận đầu vào

| Yêu cầu task / yêu cầu cải thiện | Bằng chứng cụ thể hiện có | Kết luận / việc v1.1 cần đóng |
|---|---|---|
| Khảo sát code, artifact, lịch sử/log và phân biệt chứng cứ/giả thuyết | AUDIT §1–8; working/AUDIT_HARDWARE và AUDIT_CONTROL; source locators A01–A12 | Đạt audit source. Không có raw flight capture/ground truth, không chứng minh các binary đã bay |
| Giữ/sửa/thay có lý do, không quy mọi lỗi về PID | AUDIT §4, §7; ch01 §1.2; ch13 bảng tra lỗi | Đạt; không cần tái khảo sát hoặc thay architecture |
| Thiết kế đủ triển khai, BOM/pin/nguồn thật có điều kiện | DESIGN §2–9; ch04–09; các sơ đồ nguồn/tín hiệu mới | Đạt hợp đồng thiết kế. Firmware production vẫn do người dùng triển khai/bench; không nhận Python là firmware |
| Đúng 13 chương cho người biết lập trình nhưng mới học điều khiển | ch01–13; trực giác, công thức có units, ví dụ số, thực hành có bước và đáp án | Đạt phạm vi; nhiều kiến thức chính đang nhắc lại quá dài giữa các chương |
| Nền vật lý và trục đủ để hiểu lựa chọn | ch02 lực/moment/CG/FLU/R/quán tính/specific force/geometry/tích phân; ch03 feedback/PID/dt/lag/cascade/AW | Đạt kỹ thuật. Nên thêm hình lực khi nghiêng và CG để nhìn trực tiếp quan hệ lực–moment–lệnh |
| Lắp và chọn phần cứng, nguồn, motor/ESC/cánh | ch04–05; chip/board variants, hai bus, UART, PWM, rail/load/ripple/USB, CG | Đạt hướng dẫn có điều kiện. Case phần cứng có dữ liệu trước/sau và quyết định cụ thể sẽ giúp áp dụng hơn |
| Toolchain/module/timing/config/logging | ch06; ch12 §12.4; sample_config; 115200/460800 byte budget | Đạt; ghi trung thực chưa compile board, không ARM từ template |
| Đọc và calibration sensor | ch07; ch11 §11.1 fit S_flow/K_rot; ch05 G3–G5 | Đạt; giữ chipID/readback/time/quality và hai tâm quay khác nhau khi rút gọn |
| Estimator từng bước + ví dụ + code | ch08; AlphaBeta/quaternion/geometry/flow/Odometry trong reference_core; ch10/ch11 triển khai | Đạt math/host scope. Ch10 đang lặp nguyên observer của ch08; có thể dẫn chéo và dành chỗ cho quyết định noise/lag |
| Controller/mixer/AW/mode/fault + chu kỳ đầy đủ | ch09 §9.1–9.7; reference_selfcheck; DESIGN §6–8 | Đạt; không thấy lỗi architecture mới. Giữ final inverse, ownership dt và F08 sau biên tập |
| Giữ cao 80–100 cm, datum, trajectory, plant/preload/fallback | ch10; DESIGN §1/§6/§8 | Đạt. Cần worked case observer + c_hover/k_c + velocity/height tuning, có reference và rollback |
| Giữ ngang, observability/drift/anchor có điều kiện | ch11; DESIGN §1/§4/§5/§6 | Đạt. Cần case brake trước position, log rotation/time/lag và duration budget, không dùng gain để chữa drift |
| Tuning chỉ rõ log → quyết định → thứ tự chỉnh → rollback | ch12 §12.3 bảng quyết định, thí dụ A/B ngắn; phiếu C trống | Đạt mức quy trình; chưa đủ ví dụ xuyên suốt với gain/units/assumptions và các run bác bỏ giả thuyết. Đây là ưu tiên lớn nhất v1.1 |
| Cách chọn tham số từ đo, không bộ gain “bay được” giả định | Phương pháp đo S/K ở ch11, c_hover/k_c ở ch10; gains còn null; ch12 chỉ “tăng P bước nhỏ” | Một phần: calibration/plant cụ thể; phương pháp đo → gain khởi đầu rate/z/XY còn cần diễn giải có điều kiện, delay và envelope |
| Nghiệm thu độc lập, metric và phiếu trống | ch12 §12.5–12.7; measurement_forms; log_analysis guards/RMS/p95/gaps | Đạt; sample metrics là synthetic, metadata không là bằng chứng ground truth |
| Hình nhìn thấy ngay, nguồn editable, caption/units/nguồn rõ | 21 SVG + generators, ảnh repo có nhãn; ch10–13 plots synthetic; PDF/HTML v1.0 | Đạt số loại hình. Hình mới phải minh họa quyết định cụ thể, không tăng hình trang trí; root/editor kiểm render v1.1 |
| Markdown + PDF + quy trình ghép/xuất + visual kiểm | PROGRESS, README, build/validation/completion, review v1.0 | Đạt bản v1.0. v1.1 cần xuất lại/render/check/hashes sau chapter freeze; chưa dùng hash v1.0 để chứng nhận v1.1 |
| Gọn hơn nhưng đủ nền tảng → thực hành | Ch03/09 lặp cascade/AW; ch02/08/10 lặp geometry; ch07/08/11 lặp flow; ch06/12 lặp byte budget và scope | Chưa đạt mục tiêu cải thiện nếu chỉ thêm case. Cắt bản giải thích trùng, giữ một nơi định nghĩa và dẫn chéo; giữ local assumptions ngay bên phép tính |
| Model/effort và vai trò thực đặt, không giả phân công | PROGRESS bảng agent v1.0, yêu cầu task §2; role này do tool root đặt | Root cập nhật bảng v1.1 với cấu hình thực tế và giới hạn root. Reviewer không tự chứng nhận cấu hình công cụ không công bố |

## 3. Findings của đầu vào và lượt review v1.1

| ID | Ưu tiên | Finding / tiêu chí đóng | Trạng thái |
|---|---|---|---|
| V11-01 | Cao – học/tuning | Thêm rate case các run P/D/rollback, có tracking/ringing và noise/terms/final/residual. Gain phần trăm phải có baseline có nghĩa; tăng D phần trăm khi D=0 không tạo D. `sat=0` chỉ là dấu giới hạn lệnh, chưa chứng minh actuator vật lý đủ lực | Đóng; xem §5 |
| V11-02 | Cao – học/tuning | Thêm z case chọn observer bằng cùng raw/reference, đo local thrust slope/c_hover ở cùng voltage, velocity trước height. Gain khởi đầu chỉ dưới model/assumptions công bố, độ trễ/authority/reference uncertainty đã kiểm; không từ một metric suy nghiệm thu | Đóng; xem §5 |
| V11-03 | Cao – học/tuning | Thêm XY case brake `v_sp=0`, position P=0 trước; tách S/K/time/lag khỏi gain; sau đó bật position với p_sp origin cố định. Có mất quality/gap/budget → rollback đúng gate, không “zero p” hay thêm position I | Đóng; xem §5 |
| V11-04 | Trung bình – vận dụng | Thêm case nguồn/CG có phép đo minh họa, trường dữ liệu, giả thuyết, một thay đổi, điều kiện giữ/rollback. Hình lực nghiêng/CG nên nối với moment và headroom | Đóng; xem §5 |
| V11-05 | Trung bình – gọn | Gom run card/điều kiện thử/scope evidence về điểm hướng dẫn chung, thay đoạn trùng bằng dẫn chéo. Không xóa đơn vị, dấu, datum, assumptions hoặc stop thiết yếu của bài riêng | Đóng; xem §5 |
| V11-06 | Nhỏ – F08 wording | Ch11 Thực hành11.1 phần “Mong đợi” nói chung pure rotation không tạo velocity CG, dù các bước đã tách optical-origin và CG. Viết rõ optical origin cố định → sensor≈0 nhưng CG có thể≠0; CG cố định → CG≈0 | Đóng; xem §5 |
| V11-07 | Trung bình – bằng chứng | Case/plot mới phải ghi minh họa/synthetic, generator/data/units/phương pháp metric rõ. Nếu response vẽ theo phương trình giả định thì không gọi là PID/plant simulation; nếu có toy plant, ghi assumptions và scope cụ thể | Đóng; xem §5 |
| V11-08 | Cao – code mới | Workbench XY phải kiểm segment bias stationary theo dung sai gyro/reference đã đo; fit translation và optical-origin rotation không dùng dung sai exactzero ngầm cho dữ liệu thật. Numerical singularity guard khác dung sai calibration vật lý | Đóng; xem §5 |
| V11-09 | Trung bình – plot/code mới | SVG XY phải tách block/segment liên tiếp và gap, không nối hai block cùng tên rời nhau. Toàn trace cần ≥2 timestamp khác nhau trước write; singleton cần hiển thị có nghĩa | Đóng; xem §5 |
| V11-10 | Trung bình – dữ liệu/code mới | CSV duplicate/partial/over-wide/nonfinite/time, output trùng source hoặc CSV/SVG trùng nhau, và các option gây lỗi phải reject trước mọi write; không để một output thành công rồi lỗi nửa lượt | Đóng; xem §5 |
| V11-11 | Trung bình – identification mới | Thrust fit cần mass/pulse/voltage dương, total-four-motor thrust ở gần hover, không extrapolate mg ngoài interval. Nhóm voltage float phải có semantics rõ; grouping không tự chứng minh voltage thật cố định | Đóng; xem §5 |
| V11-12 | Trung bình – khả năng học | Ch07 cũ nói fit accel sáu mặt nhưng chưa chỉ cách tính từng bias/scale. Bổ sung công thức diagonal có units, thứ tự calibration→R_BS, ví dụ số và kiểm tư thế chưa dùng fit | Đóng; xem §5 |
| V11-13 | Trung bình – prose/gates | Rút gọn đã làm một số từ tiếng Anh đổi nghĩa: current điện, level shifting, frame tin, reset MCU, acronym IMU/PWM/ESC và quaternion product. Bài rate không được yêu cầu đã PASS chính G7 mà nó tạo bằng chứng | Đóng; xem §5 |
| V11-14 | Trung bình – phép đo điện | Root phát hiện ch05 gộp scope/logic analyzer cho PWM/ripple. Logic analyzer đo xung số/timing, chưa đo ripple analog; cần tách scope đo rail/ripple/transient và DMM đo điện áp/dòng/điện trở trong rating | Đóng; xem §5 |

Không phát hiện blocker cần đổi trục, datum, observer, mixer, policy AW hoặc FSM trong lượt đọc đầu vào. V11-01–05 là thiếu sót về chất lượng học/vận dụng và yêu cầu cải thiện mới, không đảo verdict kỹ thuật v1.0.

Đối chiếu verdict trước: v1.0 nhìn chung đạt đầu ra và hợp đồng toán, nhưng tiêu chí “pure rotation” ở Mong đợi Thực hành11.1 còn mơ hồ về điểm quay, cần chỉnh; tuning tuy có trình tự nhưng chưa đủ case cụ thể. Lượt v1.1 sửa cả thiếu sót wording F08 và độ cụ thể của bài học, không nhận toàn bộ bản trước là hoàn hảo.

Candidate gain mới chỉ được chấp nhận theo phương pháp có điều kiện: rate model identified `dot(omega)≈k_omega*u_eff` trong miền nhỏ cho `Kp_candidate=1/(k_omega*tau_target)`; `k_omega` [rad/s²/µs], Kp [µs/(rad/s)]. Fixture phải có bậc tự do quay và load/quán tính rõ; slope dùng final effective moment, có time/noise/reference và kiểm damping/lag. Vòng z lý tưởng sau thrust calibration `dot(v)≈az_request` cho `Kvp≈1/tau_v`; height khi inner velocity nhanh/ổn cho `Kpos≈1/tau_h`. Các quan hệ tạo candidate offline dưới đúng model, không là gain an toàn tự động. Nếu model/lag/damping không phù hợp phải identify riêng. Replay delay/filter/PWM/uncertainty và giới hạn, rồi guarded fixture đã validate; chưa cho phép bay. DESIGN guideline bandwidth 3–5 không theorem bảo đảm stability. Gain step từ baseline bench đã pass có ID có thể kiểm `delta_u=delta_Kp*e_rate` [µs] hoặc `delta_a=delta_Kvp*e_v` [m/s²] trên envelope đã đo, cùng final headroom/slew; không lấy phần trăm từ baseline chưa xác định.

## 4. Kiểm chạy và đối chiếu số trong lượt này

Chạy bằng Python với `-B`, không nạp board hoặc tạo flight log. Các selfcheck tạo fixtures synthetic tạm theo tool và tự dọn; không sửa source/config.

| Lệnh | Kết quả | Phạm vi |
|---|---|---|
| `python -B docs/drone_manual/examples/reference_selfcheck.py` | 7 nhóm PASS, gồm 1000 allocations | Algebra/invariants host: SO(3), ARM, observer, geometry, flow, AW và toy modes |
| `python -B -X utf8 docs/drone_manual/examples/log_selfcheck.py` | 10 checks PASS | Synthetic metrics và guard source/units/reference/time/nonfinite/window |
| `python -B -X utf8 docs/drone_manual/examples/13_analysis_selfcheck.py` | PASS | Gaps không nối, metadata/CSV/CLI guards và bảo toàn source CSV |
| Kiểm độc lập CSV `figures/09_rate_traces.csv` bằng Python `-B` | 2.000/2.000 dòng PASS | dt 4 ms, final-command delay 16 ms, plant `dot(omega)=0.3*u_applied−0.5*omega`, P+D/requests/residual và metrics cùng cửa sổ khớp JSON/prose |
| Workbench height/thrust/xy CLI, không xuất file | PASS | Datum/observer, local thrust slope/hover và S/K/held-out đúng số công bố |
| 37 kiểm tra negative/input/plot/prewrite trong bộ nhớ, Python `-B` | 37/37 PASS | Không ghi source/output: CSV/schema/nonfinite/time, dung sai stationary/pivot, singularity/held-out, mass/pulse/thrust, option, source/output collisions, prevalidation và plot block/gap/singleton |
| Kiểm độc lập `examples/tuning_rollback.csv` | PASS | 501 samples/run, A và A_RETURN khớp; B residual/saturation/RMS khớp prose |

Rate case ch09 §9.2.1/generator `figures/09_rate_case.py` đã đọc và đối chiếu snapshot cuối: P/D units đúng, I=0, noise 65/100 Hz ở trace 250 Hz, command bound ±80 µs; code thật chạy toy dynamics, không chỉ vẽ đáp ứng giả định. Rise A/B/C/D lần lượt 68/24/24/68 ms, overshoot 0/16.7827/7.3039/0.7058%; D RMS 0/0/0.31122/1.35841 µs, final ripple RMS 0.31822/0.63212/0.95641/2.05737 µs. Mọi case 0/500 mẫu bị limiter; điều này chỉ là command-limiter evidence. Giá trị thống kê khớp bảng làm tròn. Candidate Kp33.3 dưới model đơn giản được ghi riêng là minh họa, chưa là gain bay. Nội dung rate case đạt kỹ thuật; hash nguồn cuối ở §6. Visual final do root kiểm riêng.

Workbench đã kiểm trên SHA256 `8f267f12a8ba9cdeaa9709238264650613d7106d50f966ffb6ed7b09e9f46156`. Root chạy thêm `tools/check_tuning_workbench.py`: 19 known-answer/negative cases PASS, lưu `build/workbench_selfcheck_v1_1.json`; reviewer đã đọc source phép kiểm này nhưng không nhận là do reviewer tự chạy. Các kiểm independent dùng trục/thrust khác dữ liệu đi kèm để tránh chỉ tự so implementation với chính nó.

Không chạy lại khảo sát firmware hoặc kiểm rộng v1.0 khi source/math liên quan không đổi. Bằng chứng PDF/visual cuối do root/editor ghi riêng; reviewer chưa tự kiểm render PDF v1.1.

## 5. Review cuối v1.1

Đã đọc toàn bộ 13 chương đầu vào và toàn bộ 13 chương đã biên tập, sau đó đối chiếu các sửa cuối theo finding. Đã đọc front matter, appendices, examples README mới, workbench, generator/dữ liệu rate và tuning. Không đổi architecture. Các nội dung sau đã đối chiếu với snapshot freeze:

| Nhóm / finding | Bằng chứng bản mới | Kết luận nội dung đã đọc |
|---|---|---|
| V11-01: rate tuning | Ch09 §9.2.1 và Thực hành9.2, toy plant/trace/metrics/plot | Có đo→candidate có điều kiện, P/D từng lượt, ringing/noise/residual, units, rollback và yêu cầu log đủ nhanh. PASS math/host |
| V11-02: z | Ch10 §10.1–10.4, height/thrust CSV, workbench và hình10 mới | Có geometry trước observer, reference cùng raw, velocity trước height, fit gần hover theo voltage plateau, conditional candidate và AW/transfer/fault. PASS |
| V11-03: XY | Ch11 §11.1–11.5, XY CSV/workbench/hình11 | S/bias/K/lever arm đúng thứ tự; brake v_sp=0/positionP0 trước hold; gain theo đáp ứng/authority có điều kiện; drift/duration/anchor riêng. PASS |
| V11-04: hardware | Ch04 §4.5/Thực hành4.4; hình2.1 lực nghiêng, moment/CG ch02 | Cùng I=20 A minh họa: drop0.40→0.10 V cho R20→5 mΩ, loss8→2 W. Tải thật theo rating, clamp/sensor đo dòng, DMM đo điện áp, stop/rail/nhiệt kiểm lại; giữ PID và không suy thermal PASS. Math/điều kiện PASS |
| V11-05: gọn và thứ tự học | Ch01–03 nền tảng; ch04–07 lắp/driver; ch08–09 implementation; ch10–11 application; ch12 gate/run/acceptance; ch13 phân biệt lỗi | Cascade/AW, geometry, observer, flow, byte budget và gate chi tiết đặt ở điểm định nghĩa; phần ứng dụng dẫn chéo và dành chỗ cho case. Giữ công thức/units/assumptions và stop riêng của bài. PASS nội dung |
| V11-06: F08 | Thực hành7.3, ch08§8.3, ch11§11.1 | Optical origin cố định: sensor≈0 nhưng CG=−ω×r; CG cố định: CG≈0 sau cả hai compensation. Pure rotation không còn bị coi chung là CG=0. PASS |
| V11-07: provenance | Captions5hình mới, docstrings/generator, front_matter và examples README | Rate thật chạy dynamics toy được ghi mô phỏng giả định. Height/XY/rollback là dữ liệu dựng sẵn/phân tích, không gọi là đáp ứng plant do đổi gain; metadata measured không tự chứng thực camera/fixture. PASS |
| V11-08: calibration gates | `tuning_workbench.py` và commands ch12/README | Tolerances gyro/reference bắt buộc do người dùng đo; bias stationary cả gyro/reference; translation guard; rotation đúng optical-origin bằng ref_CG+ω×r. Numerical solver guard không đóng vai dung sai vật lý. PASS 37 checks |
| V11-09: đồ thị theo input | Workbench block_id trước lọc held-out, SVG split block/label/gap, singleton circle | Check→fit→check cùng label ở gap nhỏ không nối; ≥2 distinct timestamps trước SVG. Trace giữ provenance. PASS code/negative checks; visual root kiểm riêng |
| V11-10: dữ liệu/prewrite | Strict rows và output validation trong workbench | Duplicate header/partial/over-wide/empty/nonfinite/mixed metadata/timestamp/option reject; source≠trace≠SVG; dựng SVG trước ghi outputs để lỗi validation không tạo nửa lượt. PASS |
| V11-11: thrust fit | Ch10§10.3/workbench thrust mode/README | Mass nhất quán toàn run, V/c/m dương, T không âm, slope dương, đủ3points/voltage plateau; mg phải nằm trong đo, không extrapolate. Fixed-float grouping được giải thích là plateau đã xác minh upstream. PASS |
| V11-12: sáu mặt | Ch07§7.1/Thực hành7.1 | b=(m_plus+m_minus)/2 [m/s²], s=2g/(m_plus−m_minus), f_corr=s(f_nominal−b), rồi R_BS. m+=10.01/m−=−9.61 cho b0.20/s1.00; diagonal assumption, axes/fixture và held-out rõ. PASS math |
| V11-13: thuật ngữ/prerequisite | Ch01 acronyms, ch03 vocabulary, ch04–05 điện/reset/level shifting, ch08⊗, ch09G0–G6→G7, ch13 frame/current | Các lỗi đổi nghĩa reviewer phát hiện đã sửa. Quaternion có đúng bốn thành phần `(1,0,0,0.002)`; bài rate tạo bằng chứng G7 thay vì prerequisite vòng; số bài ch04/ch09 theo thứ tự. Ch11 phân biệt I vòng vị trí với tích phân vận tốc cho odometry. PASS |
| V11-14: dụng cụ đo | Ch04 DMM/PDB/BEC, ch05 BOM và dụng cụ§5.1 | Scope đo điện áp theo thời gian/ripple, logic analyzer đo xung số/cạnh xung; DMM không được coi đủ kiểm PWM hoặc dip ngắn. Definitions đúng ngữ cảnh, lần DMM đầu ở Thực hành4.1. PASS |

Height: raw-as-bottom offset +0.080 m; geometry correction mean≈0; cùng dataset có RMS omega4=0.013452642503033818 m và omega20=0.0012627225926873304 m. Chọn omega20 chỉ trong dataset minh họa có reference; không suy ưu tiên bandwidth cao cho dữ liệu thật.

Thrust: mass0.6 kg, mg5.886 N. V11.4 cho c_hover1450 µs/k_c20 µs/(m/s²), slope0.030 N/µs; V10.8 cho1462 µs/22.2222 µs/(m/s²), slope0.027 N/µs. XY cho bias(1,−2), S=[[0,1.25],[-1,0]], K=[[0,.5,0],[.4,0,0]], held-out translation/rotation RMS≈1e−17 m/s; static intentionally0.003 m/s còn lại để chỉ drift budget. Tuple trong ch11 dùng dấu chấm cho phần thập phân để tránh mơ hồ.

Rollback: A/A_RETURN RMS0.028256029332034156 m, B0.04944805133105977 m; B91/501 limited samples=0.18163672654690619, residual−18 µs trong đoạn limiter t0..0.9 s (duration quan sát cận dưới0.90 s). Trở lại A khôi phục trace tham chiếu trong dữ liệu dựng sẵn. Đây là bài đọc log và ra quyết định, chưa là kết quả một thay đổi gain đã thực nghiệm.

Scope gain giữ nguyên nguyên tắc ở §3: identified plant/envelope/lag trước, candidate offline/replay rồi validated guarded fixture. Không có gain bay, margin delay “tự an toàn”, optimizer hoặc cấu hình ARM được sinh. `sample_config.json` vẫn giữ null/false ở những phép đo chưa có.

Đã đọc thêm ba dòng RMS/p95/WCET trong appendix: RMS cùng units của e; p95 không thay sai lệch lớn nhất; đỉnh execution time quan sát trong một lượt chưa chứng minh cận WCET. Ch12 dùng sai số bám tham chiếu−setpoint, riêng sai số estimator là estimate−reference, phù hợp schema/metrics đã kiểm.

Nguồn 13 chương giảm từ 279.108 byte UTF-8 trong inventory v1.0 xuống 223.271 byte ở snapshot cuối, giảm 20.01%. Số đơn vị tách bằng khoảng trắng của nguồn cuối là 33.684; đây không phải số từ tiếng Việt chuẩn hoặc số trang PDF. Việc giảm lặp có bằng chứng nội dung ở bảng trên, không chỉ dựa vào kích thước.

**Verdict: PASS kỹ thuật và yêu cầu nội dung manual v1.1 trên các nguồn frozen ở §6.** V11-01–14 đã đóng; không còn finding kỹ thuật/nội dung cần tác giả sửa trong phạm vi review. Sách đủ lộ trình nền tảng→lắp/driver→estimator/control→đo/tuning/rollback→nghiệm thu, có minh họa thực sự nhúng và case tính lại được. Thiết kế vẫn là DESIGN v1.0; không tự thay architecture hoặc cấu hình firmware gốc.

Verdict này chứng nhận tính nhất quán của manual/thiết kế và các phép kiểm host nêu trên. Chưa chứng nhận compile/nạp firmware production, rail/PWM/timing/plant trên airframe hay bay đạt. Root/editor chịu trách nhiệm build/link/font/bố cục/render/PDF cuối và bằng chứng bảo toàn source gốc; reviewer không tự nhận các kiểm bản in đó là việc mình đã thực hiện.

## 6. SHA256 của snapshot đã review

Đường dẫn tương đối từ workspace `D:\drovev3`. SHA256 tính trên bytes thật sau CHAPTERS_FREEZE và các sửa cuối đã được đọc (ch08 tuple, ch04/05 dụng cụ, ch11/12 prose, appendix). 42 files; không hash chính báo cáo này để tránh tự tham chiếu. PDF/build outputs và hình cũ do root/editor xác minh riêng. `02_forces_tilt.svg` được viết trực tiếp: bản SVG là nguồn editable, không gán generator giả; hai generator mới là rate và ba case tuning.

| Đường dẫn tương đối | SHA256 |
|---|---|
| docs/drone_manual/chapters/01_understanding_the_task.md | e2485b253c3b8ad6c70dd3c6dd14ae7b072f461dbc36437df295ccee377c2849 |
| docs/drone_manual/chapters/02_physics_frames_and_motion.md | ea81b4b6450c2999354801c636232236490de161eca7e3600fc93c4486167dd4 |
| docs/drone_manual/chapters/03_feedback_pid_and_limits.md | 3b80409b9647e11ed0771c551a8145f7fe5ffee6a68ec56fcb61e460f6a30cca |
| docs/drone_manual/chapters/04_hardware_and_selection.md | 81094b1a7e345542fbc6f4ed1b797eaaaa654f68abc0a063040f03682de70ab1 |
| docs/drone_manual/chapters/05_assembly_wiring_and_bench_checks.md | 0fa8bbc85dad26a3d3bcf055965aa67b1fa596c4478fc665a5211ee4818866ec |
| docs/drone_manual/chapters/06_cong_cu_firmware.md | 1e8266d1a36335c865abda208f71aa0ae8701b6949c902c4b4406135a43ee808 |
| docs/drone_manual/chapters/07_cam_bien.md | dafeebfebbc06e72739603384684539ca88f722a626dbdb47fc15aa6aade8541 |
| docs/drone_manual/chapters/08_uoc_luong_trang_thai.md | 2171df3bcbf1687473de3394c5c8e74faef4e91902110552928de879682238ff |
| docs/drone_manual/chapters/09_dieu_khien_motor_modes.md | a4cfe15791360e9c3940158a9bb3a61bc33e871650b5a775cc07be53e1de2234 |
| docs/drone_manual/chapters/10_altitude_hold.md | d0e102d6f92c740e0dbcd748b34e78345a4b992653e100c7c8824541f30a7be9 |
| docs/drone_manual/chapters/11_horizontal_hold_and_anchor.md | 70a452c30d1958151eda71eaca0d847eb7000aa886bcc85caf34132febc9684f |
| docs/drone_manual/chapters/12_build_tuning_logging_and_acceptance.md | 9732b67ee242b9f033d80187d7070f6182d0ef2b7cb93ad69032625cf4f85f55 |
| docs/drone_manual/chapters/13_troubleshooting_exercises_and_next_steps.md | 80a78f948350ffe10b7c12049bf462dff19c3b9d2b1e353e3b6dec609ca48868 |
| docs/drone_manual/DESIGN.md | 04802c9eddc367b2775f6b0ad0e041ca15ab1ddae40985f97ff1c94d320e9b4a |
| docs/drone_manual/AUDIT.md | d176c3ae108e3a9eaeb19dc96ea6f161063cf44276504f046699c6e86be83fca |
| docs/drone_manual/front_matter.md | 641f527b1de03aa6aecca22d92dc73f8201bea5e6aff70f0347a35f2a1698e9c |
| docs/drone_manual/appendices.md | 01ccfbf33e7b51b3c7a8c2d4db5a606e2c7b75ebfea212689921a7f966d9f651 |
| docs/drone_manual/examples/13_analysis_selfcheck.py | 668bc58173947fb47bb2d50632c16b7255304d3e096e6e06964af31509165739 |
| docs/drone_manual/examples/illustrative_log.csv | 7e29c029d8d5bde7158066d35385a459aab34255a7e1d0eaae8d445d114aaf93 |
| docs/drone_manual/examples/log_analysis.py | 4ba95f58847e90d1d13d60ff2891d56e8fe67ecd562523a816383af51cad2bfe |
| docs/drone_manual/examples/log_selfcheck.py | 062f3bd24edb5f572ca49440d641a4992dca2f0db95a48ee33c5ef1a9b94d301 |
| docs/drone_manual/examples/measurement_forms.csv | 4fc788a80c95b74c1e484be7a7183af887a979c4390ffd0ba7faf0020f1379cd |
| docs/drone_manual/examples/measurement_forms.md | 220d307e305fa4b1c0717a0e78c170e4c639c36d33ce82d3e2b82e3ead222e1b |
| docs/drone_manual/examples/README.md | 942e3ae232773528adc0606d12ca5706d65728b1261bcfea24560b90da82b028 |
| docs/drone_manual/examples/reference_core.py | cab78ca21968a61a553a4bba5ab91f0399f7c64485d55ab1d1762f4b84cc3856 |
| docs/drone_manual/examples/reference_selfcheck.py | 5c5202fed611896a1c232a339f3fc13ce12c304eff7e4a5bab63978bfce20b20 |
| docs/drone_manual/examples/sample_config.json | 74599d753d2d7f7778124c74fb655e45fc1ee0a12a8b5f284390527e4e6817f9 |
| docs/drone_manual/examples/tuning_height.csv | 66ca584dcbc83a234bba7369cb2b2a93f699837d5847244e5278f7af29ae9dcb |
| docs/drone_manual/examples/tuning_rollback.csv | 7f83fa554b0ac923d96c5de32bd5ed9cc946404321b68961df5a425a46dbb782 |
| docs/drone_manual/examples/tuning_thrust.csv | 93a1e839a9d2a97675063f7a2fe02381c849d29cfabc61ed7b9bce1f51b94de5 |
| docs/drone_manual/examples/tuning_workbench.py | 8f267f12a8ba9cdeaa9709238264650613d7106d50f966ffb6ed7b09e9f46156 |
| docs/drone_manual/examples/tuning_xy.csv | 70dc0561d18ecf6f392f7e38d8cda50e0e2e3bf681db5876de61cd37c0b5ed97 |
| docs/drone_manual/figures/02_forces_tilt.svg | 5f589411f866ea6cd9f9f4713ec4354e2fa970c392e51ffa4ac0c562582242b5 |
| docs/drone_manual/figures/09_rate_tuning.svg | 12f6e7692411b5fb1974490b591010508588bd12c8977c7f549deeff570a5efd |
| docs/drone_manual/figures/10_tuning_height_thrust.svg | 29efc4ed557bc1b88c86a78f85ab1310366ab4bef6513536132028c81047de8b |
| docs/drone_manual/figures/11_tuning_xy.svg | c37d9aabb781a2d25048c881e338494cdf6f0e31ab005e1e31ada63ccbaaee76 |
| docs/drone_manual/figures/12_tuning_rollback.svg | e7bb37df9348fddba1587ddfe47abc4f2cd68bc7b2eee501e9b24aab2ec7967f |
| docs/drone_manual/figures/09_rate_case.py | 6e96b065814eded22ccafc62cdd72f56c5009c52a1c7c1f1f1e25b5faccbb1ca |
| docs/drone_manual/figures/09_rate_traces.csv | d1cb6f27db28877c5012676848f58049cdbf0de1659308ce034d30481c2a1a07 |
| docs/drone_manual/figures/09_rate_metrics.json | 7381ed6c8bbf864daea77edb2bb827cec4dde484e1f52dae6f99e979592c17d6 |
| docs/drone_manual/figures/12_make_tuning_figures.py | 9bcbd1ec0d9c6f661c523d8a1db00dad5e49d96ae6f8f76afa38b0bb34315a09 |
| docs/drone_manual/tools/check_tuning_workbench.py | c4eaa6b17dd1e5a1bd2962bea1b8264d49b19d1e438217b0811effeae417ea70 |
