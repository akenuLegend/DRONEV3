# Hợp đồng mô hình và phạm vi — simulation v1.1

Nguồn: DESIGN 1.0 §3–9; `examples/reference_core.py`; chương 2, 7–12 của manual 1.1. Không đổi hợp đồng gốc. Mọi giá trị trong `parameters.js` là **synthetic / uncalibrated**, được chọn riêng để tạo một model có thể thí nghiệm, không phải cấu hình bay. UI thể hiện trạng thái **thật của model** và ước lượng riêng, không tuyên bố tái tạo drone thật khi chưa có dữ liệu identify/calibrate.

## Trục, datum, units

- B FLU tại CG: +x trước, +y trái, +z lên; roll phải xuống, pitch mũi xuống, yaw CCW nhìn từ trên.
- W cố định theo heading tại ARM giả định; origin=(0,0) capture một lần, không reset tại hold/recovery.
- q_WB scalar-first, R_WB=Rz(ψ) Ry(θ) Rx(φ). Plant dùng quaternion kinematics/body angular velocity; angle-P dùng approximation gần level như DESIGN.
- SI m/s/rad nội bộ. UI degrees đổi sang rad tại controller boundary. PWM µs là command proxy, không torque N·m.
- Ground clearance h_ground=0.025 m giả định; bottom datum r_bottom=(0,0,bottomZ) m. Sensor lever=(sensorX,sensorY,sensorZ) từ CG, optical origin nằm trên bottom. Các lever này được coi là đồng bộ với cùng datum CG; cgX/cgY chỉ đổi CG so với tâm motor.

## Plant và lịch

Physics/IMU 1 ms; rate/output/fast trace 4 ms; outer PI/state trace 20 ms; baro 40 ms. Range/flow cadence chọn 20–100 Hz, queue có t_sample/t_receive và latency không đổi mỗi lượt. PWM50–400Hz độc lập; output latch rồi command-delay rồi motor-force lag. Clock là clock mô phỏng, không chứng minh deadline/WCET MCU. Seed mặc định20261003 cố định giúp comparison; noise có Gaussian deterministic stream.

Plant khởi tạo q=identity, p_W=(0,0), h_bottom=heightSp, ω=0, lực ban đầu mỗi motor0.68g/4. Đây là startup hover giả định sau liftoff, không mô phỏng contact→ARM→takeoff. Thay mass thay true hover vì thrust curve vẫn neo tại reference mass0.68kg. Mỗi motor có tọa độ (±arm/√2−cgX, ±arm/√2−cgY,0).

```text
c_true_ref(V) = plantHover + voltageSlope*(11.6 - V)
F_i_target = max(0, 0.68*g/4 + thrustSlope/4*(pulse_applied_i - c_true_ref))
F_i_target = 0 khi pulse_applied_i <= stop=1000 us
F_i_next = F_i + (1-exp(-dt/motorTau))*(F_i_target-F_i)
accel_W = R_WB*[0,0,sum(F_i)/mass] - [0,0,g] - linearDrag*v_W + wind_accel
tau_x = sum(y_i*F_i); tau_y = -sum(x_i*F_i)
tau_z = yawArm*(F1-F2+F3-F4)
omega_dot = J^-1*(tau - omega cross (J*omega)) - angularDrag*omega
```

Force model tuyến tính quanh hover là giả định, không fidelity motor/cánh thật. Ngay KILL, final/applied command về STOP, queue cũ bị xóa; target force=0 nhưng lực còn lại giảm theo motorTau. Đây là coast bậc nhất giả định, chưa identify thời gian quay trớn thật. Gió là gia tốc m/s² theo bước; impulse là moment N·m roll/pitch/yaw theo kịch bản trong0.2s. Voltage là plateau scalar, không mô phỏng chemistry, discharge, sag, current hoặc thermal. Contact sàn clamp bottom≥h_ground, v=0; không mô phỏng va đập, nảy hoặc phá hủy.

## Sensor và estimator

Specific force IMU = R^T*(a_world+[0,0,g]) + bias/noise; corrected gyro=ω_true+residual_bias+noise. Proper axis map/calibration được giả định hoàn tất; UI chỉnh residual sau calibration. Cùng gyro đi vào AHRS/PID/flow. AHRS quaternion complementary đúng kernel DESIGN; w_acc giảm tuyến tính theo |norm(f)−g|; gate norm không chứng minh không maneuver; gravity không sửa yaw bias. Khi norm(f)<1e-9, simulator chỉ propagate gyro, tránh normalize vector0 trong rơi tự do; không thay kernel frozen hoặc reference_core.py.

Raw range=(z_CG_true+(R_true*r_sensor)_z)/ct_true + slant_bias+noise. Tại delivery dùng q/gyro estimate history đã capture đúng t_sample. Geometry z_meas=range*ct_est−(R_est*r_sensor_est)_z; h_bottom=z_CG+(R*r_bottom)_z. `geometryBias` chỉ đổi r_sensor_z_est, plant giữ geometry thật.

Alpha-beta observer lưu z_CG/vz_CG, λ=exp(−ω_z*sample_dt), α=1−λ², β=(1−λ)². Gate age/range/tilt/innovation; duplicate/late không update; gap invalid không tự reacquire. Predict chỉ trong coast budget. Baro synthetic h_CG+0.08+drift*t+noise, startup offset−0.08 là prealigned giả định; confidence cần10 samples alignment khi range ổn định. Range mất: freeze offset, LAND tạm, alpha-beta fallback độc lập trên baro mới với ω=min(5,observerOmega) 1/s, gap0.2s; không correction đồng thời hai nguồn correlated, không scale flow bằng baro. Không triển khai full recover/blend sau range gap.

Raw flow được tạo từ true body velocity tại sensor, height sensor cùng frame và true rotation coupling, rồi inverse signed map. True synthetic S=[[0,1.1],[-0.9,0]], K=[[0,0.42,0],[0.38,0,0]]. Đây là giả định riêng, không fill calibration thật. Estimator chạy đúng pipeline:

```text
u=S_est*(raw-residual_bias_est)*0.01
v_sensor_B_xy=h_sensor_sample*(u-K_est*omega_est_sample)
v_CG_B_xy=v_sensor_B_xy-(omega_est_sample cross r_sensor_est)_xy
v_filtered_B=LPF_sample_dt(v_CG_B_xy)
v_W_xy=Rz(yaw_est_sample)*v_filtered_B
p_next=p+0.5*(v_prev+v_new)*sample_dt
```

Residual raw bias UI được cộng vào sensor data; est bias correction baseline0. Không hard deadband/cached integration. Range/flow cùng timestamp nhưng observer/odom có clocks riêng. Flow status xấu chặn XY eligibility ngay delivery; flow loss timer là elapsed độc lập. Gap lớn giữ p diagnostic và invalid origin đến hết lượt; fresh frames không sửa displacement mất. B_p+=flowBiasBound*dt chỉ là diagnostic systematic bound, không covariance tối ưu hoặc bias correction. Radius budget dùng estimate, không geofence độc lập. Anchor chưa triển khai.

## Controllers và final feedback

Position P (I_position=0) → velocity cap/slew → velocity PI → acceleration norm/asymmetric cap/slew → acceleration→angles → total thrust cone cap/slew → angle P/body-rate cap/slew → rate PID. Height error dùng bottom, vz_CG_sp=vz_bottom_sp−(R*(ω×r_bottom))_z; previous bottom velocity target được giữ riêng. D trên corrected measurement với LPF actual4ms, trims/CG moment FF=0.

Collective đúng local mapping `c_req=c_hover_est(V)+k_c_est*((g+az_accepted)/ct_est−g)`. Allocator RP priority→yaw feasible interval→collective feasible interval→round/clamp/slew→16-bit duty quantization giữ bounds→inverse final. PWM cadence/delay là applied output riêng; AW dựa final command, không force đo. Quantization authority tolerance=.5+.5*(1e6/(65536*pwmHz))+epsilon µs; không gán saturation chỉ vì quantization.

Rate I update sau final mỗi4ms với residual effective−total request. Outer I theo acceleration, Σ(a_feedback−a_raw_held)*dt_rate rồi consume/reset một lần mỗi20ms; authority-loss interval chặn Ki error nhưng vẫn back-calculate. XY feedback từ accepted angles và A_eff=g+az_feedback sau final collective, xoay về W. Proxy này không là acceleration thật. Sau KILL/TOUCHDOWN controller inactive, azFeedback=null; đồ thị không nối đoạn ngoài model hover. Moment/collective µs vẫn log inverse final thật của command.

## Teaching modes, metrics, outputs

Tên mode đều SIM_*: LOCAL_HOLD, LAND, TOUCHDOWN, FAULT_LATCH. LAND idempotent, target ramp từ state estimate một lần; touchdown contact theo plant latches, PID/mixer tắt, final motor mỗi tick chỉ giảm về1000. IMU fatal/KILL bypass slew và latch stop. Flow/range/radio faults và local bias/radius budgets chỉ minh họa policy; chưa là FSM DESIGN production có parser/session/atomic queue, confirmations, ground/transfer hoặc blind descent envelope.

Metrics toàn lượt trong JSON vẫn dùng [2,T]s, trace50Hz, gồm cả faults/descent khi nằm trong window: height error=true_bottom−target; XY radius=norm(true_p−p_sp); estimator error=estimate−true. Allocation fraction dùng tick controller250Hz đang active, flag nếu residual vượt quantization tolerance; không phải ESC saturation/headroom đã đo. p95 dùng chỉ số floor((n−1)*.95); metadata ghi window/sample count.

KPI hiển thị trên trang v1.1 dùng cửa sổ bài thử: bắt đầu tại faultAt (hoặc0 khi hover), kết thúc min(T,start+span). Đồ thị thêm0.5s trước tác động; checkbox có thể mở toàn lượt mà không đổi cửa sổ KPI đã ghi. A/B dùng chung clock/seed, cùng thang trục, thời lượng reference chạy theo B. Mỗi đổi tham số tính lại một lượt có cấu hình cố định; replay không là chỉnh gain giữa chuyến bay.

- Rate: peak absolute angle từ state50Hz; RMS true rate−rate_sp từ trace250Hz; thời gian vào vùng góc±0.25° và giữ đến hết cửa sổ ít nhất0.5s. Không kết luận settle nếu bất kỳ mẫu trong cửa sổ rời LOCAL_HOLD/inactive. Đây là chỉ số đáp ứng học tập, không chứng nhận ổn định tổng quát.
- Step: rise10–90% từ truth trước bước tới target mới, sai số lấy mẫu20ms; overshoot đúng dấu bước. Cần có thay đổi target thực >1mm, hướng target phù hợp và luôn LOCAL_HOLD. Nếu clamp làm bước0, chưa đạt90%, hoặc rời HOLD thì hiển thị “—”, không tự ghi0s.
- XY: peak khoảng cách truth tới điểm giữ, RMS estimate−truth, tilt lớn nhất. LAND/fault không gán màu tốt/xấu tự động.
- Limited fraction trong cửa sổ chỉ chia cho tick controller active; không có tick thì null.
- Δ là B−A, không khẳng định gain lớn hơn tốt hơn. Thay stimulus (gió, step, thời điểm...) được cảnh báo là đổi điều kiện thử. “Tới khác biệt lớn nhất” tìm max absolute delta của tín hiệu đang chọn; ban đầu A=B thì chọn peak đáp ứng để tránh màn hình đứng ở t=0.

Không có FFT hoặc WCET. Bốn góc nhìn front/side/top/perspective giữ dấu FLU; hình front/side căn CG và giữ góc1:1, không phóng đại. Sơ đồ top có thước mét, marker heading là ký hiệu; không là kích thước airframe. A màu xám nét đứt, B xanh, estimate riêng.

CSV xuất schema riêng `drone_tuning_sim_v1`, synthetic, SI column suffixes; state50Hz hoặc motor/rate250Hz. Không giả mã log flight v1 hoặc external independent reference của log_analysis. JSON export có simulator_version1.1, reference A, bài thử và cửa sổ KPI; không firmware schema, always arm_allowed=false/hardware_id=null/calibration_id=null/verified=false. Actual config snapshot chỉ đọc; không có state/config import hoặc hardware write.

## Mapping 41 mục measurement_required của template thật

| Mục template | Thể hiện trong Lab / giới hạn |
|---|---|
| exact_board_and_sensor_models | Contract-only; không giả danh model board/chip thật |
| battery_chemistry_cell_Vfull | Contract-only; V plateau synthetic không chọn chemistry/cell |
| rails_and_usb_backfeed | Contract-only, không model điện/USB |
| mass_kg | Plant mass tunable, giả định |
| motor_xy_B_m | X-frame/arm/CG tunable; không arbitrary geometry allocator mới |
| r_sensor_B_m | sensorX/Y/Z true, geometryBias estimated |
| r_bottom_B_m | bottomZ true/estimate, x/y=0 trong model |
| h_bottom_ground_m | Giả định cố định0.025m, không kết quả đo |
| R_BS | Proper rotation hoàn tất giả định; estimator input đã ở B |
| gyro_bias_S_rad_s | Residual body gyroBiasX/Y/Z; không fixture raw-S calibration |
| accel_bias_scale_S | Residual body accelBiasX/Y/noise; không six-face solver/scale tensor |
| flow_bias_raw | flowBiasX/Y residual trong raw sensor, estimated bias baseline0 |
| S_flow | 4 entries estimate tunable; true map riêng cố định |
| K_rot | 6 entries estimate tunable; true matrix riêng cố định |
| latency_clock_map_and_uncertainty | Latency constant/sample clock exact synthetic; không unwrap/drift clock map production |
| flow_tau_s | flowTau sample LPF tunable |
| flow_bias_bound_m_s | flowBiasBound diagnostic, không correction |
| gyro_yaw_bias_bound_rad_s | Gyro residual yaw có mô phỏng drift, chưa uncertainty yaw budget riêng |
| integration_gap_max_s | gapMax sample-clock observer/odom |
| observer_omega_z_s_inv | observerOmega primary; fallback bandwidth bound ghi trên |
| range_noise_innovation_and_tilt_gates | Noise/bias/min/max/tilt/innovation synthetic; status toggle faults |
| baro_offset_confidence_and_fallback | Aligned startup + confidence/offset freeze/fallback teaching |
| esc_PWM_frequency_Hz | pwmHz cadence synthetic, không ESC compatibility |
| esc_stop_minrun_max_us | STOP fixed1000, pwmMin/Max tunable airborne |
| c_hover_vs_voltage_us | Controller/plant reference hover, slopeV riêng |
| k_c_us_per_m_s2 | kcEst controller; physical thrustSlope/mass riêng |
| thrust_current_thermal_headroom | Force/bounds model; current/thermal/headroom thật contract-only |
| battery_divider_ADC_calibration | Contract-only; không giả ADC/DMM |
| battery_land_voltage_policy | Contract-only; không default chemistry threshold |
| rate_PID_gains_and_I_limits_SI | 3-axis Kp/Ki/Kd + rateImax |
| angle_P_gains_s_inv | 3-axis angle P |
| z_velocity_PI_gains_SI | zKp/zKi, acceleration I contribution |
| xy_velocity_PI_gains_SI | xyKp/xyKi chung hai axes |
| height_position_P_gains_s_inv | zPos, Ipos=0 |
| xy_position_P_gains_s_inv | xyPos, Ipos=0 |
| anti_windup_gains_s_inv | awRate/awVelocity + final feedback/residual ownership |
| trajectory_speed_acceleration_slew_limits | V caps, accel caps, jerk, cone/rate/PWM slew |
| sample_age_deadline_and_loss_gates | Sample age/coast/flowLoss; deadline/WCET không model |
| blind_descent_envelope_and_timeout | Chưa hỗ trợ; height mất/baro confidence bad → teaching stop |
| loaded_WCET_and_logging_transport | Contract-only; browser runtime không MCU WCET/serial bandwidth |
| local_duration_radius_and_uncertainty_budget | Duration/radius/systematic flow-bias budget; chưa yaw covariance full |

Các known pins/protocol và 10 actual arming flags hiện nguyên snapshot. Anchor extension giữ enabled=false và measurements null/verified=false; không quảng cáo local odometry thành absolute hold. Muốn dự báo airframe cụ thể cần measurement-backed model/version mới, calibration/driver/fault validations và review riêng; không thay frozen DESIGN để hợp thức hóa bộ số synthetic.
