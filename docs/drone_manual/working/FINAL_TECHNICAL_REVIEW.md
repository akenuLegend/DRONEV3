# Review kỹ thuật cuối của sách và mã tham chiếu

Ngày: 02-10-2026. Reviewer: agent hiện hữu `audit_control`, cấu hình được root giao `gpt-6.1-sol/xhigh`. Phạm vi chỉ đọc DESIGN/chương/ví dụ; chỉ ghi báo cáo này. Không khảo sát lại firmware, không build/nạp board hoặc chạy phần cứng.

**Kết luận cuối: PASS — review kỹ thuật sách và ví dụ trong phạm vi được giao.** Đã đọc toàn bộ DESIGN frozen v1.0, chương 03/07/08/09/10/11/12/13 và các artifacts log/config/forms; đọc lại các chương sau editorial cùng sửa cuối F08 tại chương07:114–118 và chương12:82. Tất cả F01–F08 đã được xác nhận sửa, không còn blocker về math/sign/unit/timeline/CG/mixer/AW/mode/host scope. Hash cuối ghi ở §4 sau editor xác nhận CHAPTERS_FREEZE. Đây là PASS nội dung kỹ thuật và các phép kiểm host, không phải nghiệm thu firmware, phần cứng hoặc bay.

## 1. Cách kiểm và giới hạn bằng chứng

- Đọc toàn bộ các file trong phạm vi và đối chiếu hợp đồng math/timing/mode với DESIGN. `DESIGN_REVIEW.md` và các audit trước là evidence đã hoàn tất; không dùng claims trong log lịch sử làm bằng chứng airframe đã bay với thiết kế mới.
- Chạy `python -B reference_selfcheck.py`: **7 nhóm PASS**, gồm 1000 allocation cases, SO(3)/specific force/ARM/correction sign, alpha-beta/duplicate/gap/paired streams, CG/bottom, flow compensation, AW đa nhịp, ground health/LAND/KILL/touchdown. Demo `reference_core.py` chạy thành công.
- Kiểm độc lập trên host: **4000 trường hợp PASS** cho projection specific force và thrust từ ma trận quay; giữ priority RP và yaw feasible của allocator trước quantization. Kiểm residual window với dt không đều 3/5/4/6/2 ms và consume/reset một lần; kiểm dấu roll/pitch bằng cross product cánh tay đòn với thrust.
- Sau guard CSV/source path mới, tự chạy `python -B -X utf8 13_analysis_selfcheck.py` và `log_selfcheck.py`: **PASS**, exit0 cả hai. Log selfcheck có10cases; author selfcheck kiểm known metrics/gap không nối/guards/CLI và bảo vệ source CSV. Fixtures nhân tạo tạm được tự xóa; không tạo log bay. Đọc toàn bộ log_analysis sau sửa duplicate/partial rows và `json-out` trùng source; metric math không đổi.
- Đọc addition fit S_flow/K_rot ở chương11:18–37; tự kiểm R_raw/B_ref inverse cho S=[[0,1],[-1,0]] và Δu/Δω cho K_xq=0.5 1/rad: **PASS**. Nhận dạng translation/no-rotation và pure optical-origin rotation, sync/body axes, conditioning/held-out heights và null/verifiedfalse đúng assumptions mô hình.
- Các phép kiểm trên chỉ chứng minh quan hệ toán và invariant của kernel giáo dục. Không chứng minh parser/clock map/reorder, driver/atomic, full FSM, PWM backend, calibrated plant, anchor fusion, latency board, spin-down hoặc kết quả bay. Scope này đã ghi ở `reference_core.py:1–9`, `:228–233`, `:318–322`; chương 08:130 và 09:180.

## 2. Nhóm đã kiểm

| Chủ đề | Kết luận và locator |
|---|---|
| FLU/SO(3), specific force và thrust | Khớp. DESIGN:103–130; chương 07:30–38; 08:7–40; kernel `R_BS`, `qmatrix`, `attitude_step`:15,56–84. Pitch+ mũi xuống cho specific force tĩnh x âm nhưng thrust acceleration forward dương; cross correction khôi phục level. |
| ARM frame và common rates | Khớp. DESIGN:205–209; chương 07:38–40; 08:42–49. `arm_frame`:68–70 là left transform q, có yêu cầu áp cùng transform cho history. Không sửa scalar yaw riêng, không tạo bias khác cho AHRS/rate/flow. |
| Units PID/PI/D và sample ownership | Khớp. Chương 03:33–75; 09:34–54; DESIGN:268–277,304–313. Rate I trực tiếp µs, velocity I m/s²; gain deg→rad đúng chiều. Controller/filter/odometry dùng dt thuộc owner; không catch-up cached samples như phép đo mới. |
| Observer/timeline và thiếu dữ liệu | Khớp. DESIGN:201–234; chương 08:75–108,169–173; `AlphaBeta`:100–134, `paired_frame`:190–192. Alpha/beta phụ thuộc dt sample; duplicate/late không đổi state, gap invalid cần explicit reacquire, prediction read-only/coast. Range/flow có timeline riêng; baro alignment không đẩy t_h khi range primary. Nav watermark không giữ lại IMU. |
| CG, sensor và điểm đáy | Khớp. DESIGN:250–264; chương 08:51–73; `height_geometry`:87–97. Observer z/vz tại CG; bottom position/velocity cộng lever-arm đã quay. Inner nhận vz_CG_sp = vz_bottom_sp − rotational bottom velocity. Con số geometry chỉ minh họa. |
| Flow và XY observability | Khớp. Chương 07:82–118; 08:110–167; `flow_velocity`:137–151, `Odometry`:154–187. Dùng sensor height cùng frame, trừ rotation rồi lever arm, yaw rotation RH. Không deadband/clamp estimate/reset first hold. Gap không tự khôi phục physical origin; local drift hữu hạn, anchored còn điều kiện. |
| Mixer signs và allocation | Khớp. DESIGN:317–343; chương 09:67–107; `mix/inverse/allocate`:217–265. Moment signs từ τx=yF, τy=−xF; CW reaction yaw+ theo quy ước. Priority RP→yaw→collective; final inverse sau round/clamp/slew. Mapping physical và ESC/PWM còn cần đo. |
| Final collective, XY feedback, AW đa nhịp | Khớp. DESIGN:290–313; chương 03:140–161; 09:109–138; `aw_step`:268–278, `ResidualWindow`:281–300. A_eff từ final c_eff; angles accepted; significant PR/collective loss chặn Ki-error XY, back-calculation vẫn tháo I. Feedforward thuộc total request. Residual inner nhân dt_rate, outer consume/reset một lần; error Ki dùng dt_outer. |
| Transfer, health, LAND/KILL/touchdown | Khớp. DESIGN:355–391,448–450; chương 09:143–207; `FlowHealth`:303–313, `TeachingModes`:316–357. Transfer giữ observer; flow health khác eligibility; LAND idempotent; touchdown mỗi motor chỉ giảm; valid KILL bypass queue/slew. Bool Python không được gọi là atomic/board latency proof. |
| Chu kỳ số 9.7 và phạm vi test | Khớp stages/dấu/units. Chương 09:209–224: c1450, r≈−5.094282, p≈−15.285756 cho final1460/1470/1440/1430; inverse c1450/r−5/p−15/y0; rate I≈−0.003321/−0.009943 µs. PWM200 Hz/delay và command proxy khác force được giải thích. |
| Altitude/takeoff/fallback | Math khớp DESIGN. Chương 10:11–22 geometry, :42–57 alpha-beta, :77–87 bottom→CG PI, :99–121 local thrust slope, :123–179 AW/transfer/fallback. Numeric observer z≈1.002013/vz≈0.029056 và k_c=20 µs/(m/s²) đúng. Corrections §3 đã xác nhận; preload explicit :139–146 cho I0.04 m/s² đúng từ final c_eff, giữ observer/caps/health. |
| Local/anchored hold và drift budget | Khớp. Chương11:9–41 flow/lever và cách fit S/K; :58–81 ARM origin/RH yaw/gap invalidation; :83–136 norm caps, angle signs/A_eff/AW; :138–165 duration từ systematic bias và budget còn lại; :167–202 anchor T_WA theo phiên, covariance[m²,m²,rad²], marker→CG, fresh preARM/fixed setpoint và quaternion/history correction. Pose scalar correction chỉ minh họa, không claim production anchored estimator. |
| Tuning và nghiệm thu bằng reference độc lập | Khớp. Chương12:22–152 G0–G12 có input/evidence/stop/rollback; :154–191 tuning inner trước outer, observer/plant trước z/XY; :193–207 sustained byte budget/drop không block control; :209–251 camera geometry/CG/datum/time sync/correlation/uncertainty, retained-sample RMS/p95/gaps và metadata declaration không phải ground-truth proof. Proposed30s không vượt measured local budget, transient/max excursion/fault/timing là tiêu chí riêng; không có flight/build acceptance claim từ host. |
| Troubleshooting và bài tập tổng hợp | Chương13:7–47 phân biệt evidence/current build khỏi giả thuyết; :49–75 final residual/FF và physical headroom; :77–119 lag/bias/scale/sensor health/log gaps; :121–132 đáp án geometry/yaw/trapezoid/bias/AW/age/touchdown/anchor đúng. F06/F07 đã xác nhận :59/:84/:87/:89. Không gán một plot hoặc sourcebug cũ cho nguyên nhân binary hiện tại. |
| Log/config/forms và đồ thị 10–13 | `sample_config.json:4,25–40,42–113` giữ layout proposed, measurement null/false và arm_allowed=false. `log_analysis.py:115–151` tách tracking reference khỏi estimator error, báo retained-sample metrics/gap/uncertainty và synthetic notice; không flight PASS. Tự chạy log minh họa cửa sổ4–34 s đọc1495 records, gap0.14 s, synthetic label/stop notice đúng. Tự kiểm thêm window5–35 khớp ch12:247: height RMS0.0048112398, XY RMS radius0.0581267700,1495 samples,gap0.14s,sat span2.50s,flow invalid0.18s; above-target error=0 khi luôn thấp hơn target. Root và reviewer đều chạy **10** log_selfcheck sau F05 và PASS; reviewer chạy thêm13_analysis_selfcheck sau CSV/source guards. Metadata declaration không là chứng nhận measurement. Các figure10–13 giữ nhãn mô phỏng, không chạy plant airframe; kiểm nhãn/luồng equations, visual/PDF do root phụ trách. |

## 3. Issues đã xử lý

Không còn blocker mở hoặc correction kỹ thuật chưa xác nhận. Chương cuối đã được đọc lại; F08 chỉ làm rõ điểm tham chiếu của phép kiểm quay, không đổi công thức hay code. Nếu math hoặc code đổi sau hash này, cần review phần bị ảnh hưởng và chạy lại check liên quan.

| ID | Mức | Finding / cách sửa cụ thể | Trạng thái |
|---|---|---|---|
| F01 | Minor locator | Chương10:20 từng dẫn công thức beam tổng quát sang chương7, trong khi explicit ở chương08:73/DESIGN§4.3. | **FIXED**, đọc lại ch10:20 đã trỏ đúng chương8§8.2 và DESIGN§4.3. |
| F02 | Hoàn thiện tutorial | Chương10§10.5 trước chỉ nói preload. Cần I_preload=az_previous_eff−K_vp·e_v−az_ff và az_previous_eff từ final c_eff; không reset observer. | **FIXED**, đọc lại ch10:139–146: units/clip/health/caps và ví dụ c_eff1452,c_hover1450,k_c20,ct1,Kvp2,e_v0.03,ff0 cho I0.04 m/s² đúng. |
| F03 | Minor scope wording | Chương11§11.4 từng gọi core host single-rate, trong khi có `ResidualWindow` minh họa tích/consume đa nhịp. | **FIXED**, đọc lại ch11:136 sau addition fit S/K đã dùng kernel host chưa chứng minh scheduler/mode production. Numeric tuples :69/:100/:209 cũng dùng decimal point để không lẫn component separators. |
| F04 | Minor config completeness | `sample_config.json` measurement_required trước có height_position_P_gains_s_inv nhưng chưa có xy_position_P_gains_s_inv dù baseline có vòng position XY. | **FIXED**, đọc lại sample_config:77 đã thêm null XY positionP. Template vẫn không ARM được; không điền gains giả. |
| F05 | Minor test-provenance | `log_selfcheck.py:3–4` từng nói có measured-tag rejection case, nhưng chưa có case trong code. Thêm negative case thật hoặc bỏ claim. | **FIXED**, đọc lại :57–62: toàn fixture được gắn measured nhưng giữ synthetic truth; require-measured exit2 và kiểm đúng reason. Root báo rerun10checks PASS, không tạo measured flight data. |
| F06 | Technical unit correction | Chương13:59 trước ghi legacy rate accumulator deg·s. Rate error[deg/s] tích dt[s] cho accumulator[deg], I contribution=Ki·accumulator[µs]. Evidence đã có AUDIT_CONTROL:77/H:825,827,2667. | **FIXED**, root và reviewer độc lập cùng thấy; đọc lại ch13:59 đã nêu accumulator[deg] và Ki→I[µs] đúng. |
| F07 | Technical sign clarification | Chương13:84 trước e_position_time≈v_true·L chưa định nghĩa dấu L/error. Với L>0 là estimate trễ và e=estimate−reference, signed error≈−vL. | **FIXED**, đọc lại ch13:84/:87/:89 đã dùng abs(e_time)≈abs(v_true)·abs(L), giải thích magnitude và signed estimate−reference cho bias/scale. |
| F08 | Technical reference-point clarification | Chương07:114 và chương12:82 từng yêu cầu corrected/pure-rotation CG velocity gần0 mà chưa phân biệt pivot optical origin với pivot CG. Optical origin cố định có v_sensor≈0 nhưng v_CG=−(omega×r_sensor)_xy có thể khác0; ép cả hai về0 sẽ làm fit K_rot sai. | **FIXED**, đọc lại ch07:114–118 và ch12:82: optical-origin pivot kiểm u_trans/v_sensor≈0 và CG velocity vật lý đúng lever arm; pivot CG kiểm final v_CG≈0 trong measured budget. |

Mọi giá trị chưa đo tiếp tục mang nhãn minh họa/proposed/needs measurement; không có firmware/hardware/flight acceptance. Kiểm host đã chạy trên các hash code dưới đây; sửa cuối chỉ là văn bản chương07/12 nên không cần lặp lại tests code đã PASS. Visual/PDF export do root kiểm riêng.

## 4. Hash cuối đã review

SHA-256 của 19 file trong phạm vi tại verdict ngày02-10-2026, sau F08 và CHAPTERS_FREEZE. DESIGN và reference kernels không đổi trong lần biên tập cuối. Báo cáo này chỉ được ghi sau đối chiếu nội dung cuối và các hash này.

| File tương đối từ docs/drone_manual | SHA-256 |
|---|---|
| DESIGN.md | `04802C9EDDC367B2775F6B0AD0E041CA15AB1DDAE40985F97FF1C94D320E9B4A` |
| chapters/03_feedback_pid_and_limits.md | `EABDBCCF1C9D1C02404BB75550CDE510315133DA8E8487E14CCEBBBA443325DB` |
| chapters/07_cam_bien.md | `7582A2B554127C9F96FA63AAD9B65AA19D8CE00D2DFCF18813D7CEF194569EE6` |
| chapters/08_uoc_luong_trang_thai.md | `8C8048602BB710522193CE88A7FA4714D0798EA96BA4529769A6467F8A33DA59` |
| chapters/09_dieu_khien_motor_modes.md | `279A660FD75506F76B5C98B45685871CF58681C81E51085A62FB2BE5ABB4763B` |
| chapters/10_altitude_hold.md | `4EFC26815336535E49904E797CE76480A38FF134076806822199A14B24B90CB6` |
| chapters/11_horizontal_hold_and_anchor.md | `2000E7386AE89C7055EBCAD588DF45B71BE6604F3D816AD1A9CFE8D87B772812` |
| chapters/12_build_tuning_logging_and_acceptance.md | `6CC31861AD7F8E30D660DD5E4304D5B9466637343BB4FD79537BDCBF497FC486` |
| chapters/13_troubleshooting_exercises_and_next_steps.md | `BD086214BF7EF61DD7BC99F8D4630DBB6B1ACB88D5B2FE461C26D316B27FEDB5` |
| examples/reference_core.py | `CAB78CA21968A61A553A4BBA5AB91F0399F7C64485D55AB1D1762F4B84CC3856` |
| examples/reference_selfcheck.py | `5C5202FED611896A1C232A339F3FC13CE12C304EFF7E4A5BAB63978BFCE20B20` |
| examples/log_analysis.py | `4BA95F58847E90D1D13D60FF2891D56E8FE67ECD562523A816383AF51CAD2BFE` |
| examples/log_selfcheck.py | `062F3BD24EDB5F572CA49440D641A4992DCA2F0DB95A48EE33C5EF1A9B94D301` |
| examples/13_analysis_selfcheck.py | `668BC58173947FB47BB2D50632C16B7255304D3E096E6E06964AF31509165739` |
| examples/sample_config.json | `74599D753D2D7F7778124C74FB655E45FC1EE0A12A8B5F284390527E4E6817F9` |
| examples/measurement_forms.md | `220D307E305FA4B1C0717A0E78C170E4C639C36D33CE82D3E2B82E3EAD222E1B` |
| examples/measurement_forms.csv | `4FC788A80C95B74C1E484BE7A7183AF887A979C4390FFD0BA7FAF0020F1379CD` |
| examples/illustrative_log.csv | `7E29C029D8D5BDE7158066D35385A459AAB34255A7E1D0EAAE8D445D114AAF93` |
| examples/README.md | `A50DEEB17EFC2061DF04D2E4636399AF7172A128266A5D6BE36B4B7DEC10D318` |
