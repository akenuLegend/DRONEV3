# Graph Report - drovev3  (2026-11-30)

## Corpus Check
- 122 files · ~216,575 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 4, .PcbDoc 2, .PrjPcb 2)

## Summary
- 1927 nodes · 3634 edges · 101 communities (94 shown, 7 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 405 edges (avg confidence: 0.85)
- Token cost: 827,868 input · 0 output

## Graph Freshness
- Built from commit: `3b04ca61`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- drone_espnow_final.ino
- Telemetry packet v5 fields
- Altitude estimator internals
- reference_core.py
- sender_1m.ino
- Unified design v1.0
- Odometry, ESC driver, ESP-NOW tasks
- Manual reviews and releases
- Tuning Lab JS checks
- Vector
- Drone audit: evidence and diagnosis
- Chapter 7: Sensors, units and reliability
- Fritzing wiring nets
- controlTick
- cascaded_compute
- serial_log.py
- Chapter 9: Attitude control, motor allocation and modes
- Requirements and technical review manual v1.1
- control.ino
- wifi.ino
- parameters.ino
- Tuning workbench Python
- Lab IMU driver and calibration
- Tuning Lab model and A/B workflow
- Repeatable verification and flight-tuning test plan
- Lab TF-0850 flow driver
- Third-party notices
- Chapter 6: Tools, firmware and timing
- Pin mapping and sensors
- Lab firmware reference
- loop
- Lab safety and failsafe
- Manual hardware selection
- Book build tool
- Bảng tham số, cấu hình `0xA41F1202`
- drone_alt_hold_1m README
- Takeoff/landing phase control
- Nạp firmware, nạp qua WiFi (OTA) và ghi log
- updateAutoFlightControl
- 03 Firmware and first flight
- Workbench selfcheck tools
- cli.ino
- setup
- Design cross-review (Survey B)
- PID
- Lab RC input
- Manual log selfcheck examples
- Chapter 2: Forces, frames and motion
- runFlightControl
- Lab hardware guide
- cali.ino
- Lab utilities
- 09_rate_case.py
- MavlinkFastTelemetrySlot
- control
- beginBmp388
- Kiến trúc flight controller
- requestExternalMode
- Figure
- MTF01P Micolink parser
- Connection loss and fault protection timings
- Lab tuning guide
- FlowCalAxis
- Tuning Lab independent simulation review
- MavlinkSlowTelemetrySlot
- 6. Ước lượng độ cao
- layout.py
- MTF range and flow acceptance
- controlTick
- 03 Firmware and first flight
- Chapter 11: Horizontal hold and drift limits
- PARAMETERS.md
- 3. Những lần sau: nạp drone qua WiFi
- setup
- log.ino
- pcbgen.py
- AutoFlightPhase
- Micolink parser states
- Mode state machine BOOT/DISARMED → PREARM → ARMED_IDLE → TAKEOFF → ALT_HOLD/LOCAL_HOLD → LAND → TOUCHDOWN, FAULT_LATCH
- Lab reinforcement learning
- ActuatorOwner
- motors.ino
- GyroCalibrationState
- pathlib
- gerbers
- Chapter 12: Build, log reading and acceptance
- LowPassFilter
- extract_fritzing_nets.py
- Mạch carrier 1 lớp cho drone ESP32
- mavlink.ino
- telemPublish
- .poll
- export.py
- Wire
- Board
- Manual Python requirements
- Manual front matter
- Lịch sử bay thử, lỗi và các lần sửa
- make_all.py
- updatePositionControlSplit

## God Nodes (most connected - your core abstractions)
1. `` - 174 edges
2. `AltitudeEstimator` - 119 edges
3. `TelemPacket` - 84 edges
4. `Unified design v1.0 (frozen)` - 57 edges
5. `Firmware reference` - 35 edges
6. `handleMavlink()` - 34 edges
7. `Drone audit: evidence and diagnosis` - 33 edges
8. `Vector` - 31 edges
9. `doCommand()` - 31 edges
10. `Quaternion` - 26 edges

## Surprising Connections (you probably didn't know these)
- `MicoAir MTF01P optical-flow/range sensor on UART1 GPIO19/23` --semantically_similar_to--> `CORVON TF-0850 optical-flow/ToF module (UART)`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/guide/03-hardware.en.md
- `Non-blocking Micolink frame parser` --semantically_similar_to--> `TF-0850 19-byte packet gating and bounded flow velocity correction`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/reference/firmware.md
- `MPU6050 on I2C-0 GPIO32/33 at 0x68` --semantically_similar_to--> `MPU9250 IMU module over I2C`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/guide/03-hardware.en.md
- `ESP32 strapping and restricted GPIOs` --semantically_similar_to--> `VBAT_SW 100k/100k divider to GPIO1/A0`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/guide/03-hardware.en.md
- `ESC PWM 200 Hz 16-bit, 1000-2000 us, hover 1200 us` --semantically_similar_to--> `Brushed motor LEDC PWM 10 kHz 10-bit, 10% armed idle`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/reference/firmware.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Altitude hold loop: datum, observer, cascade, thrust feedforward, anti-windup** — docs_drone_manual_chapters_02_physics_frames_and_motion_height_datums, docs_drone_manual_chapters_08_uoc_luong_trang_thai_alpha_beta_height_observer, docs_drone_manual_chapters_10_altitude_hold_height_cascade, docs_drone_manual_chapters_10_altitude_hold_thrust_feedforward, docs_drone_manual_chapters_10_altitude_hold_vertical_anti_windup, docs_drone_manual_chapters_09_dieu_khien_motor_modes_final_output_inverse [EXTRACTED 1.00]
- **Position-to-motor control cascade** — docs_drone_manual_design_cg_body_origin_cascade, docs_drone_manual_design_velocity_pi_anti_windup, docs_drone_manual_design_accel_to_attitude, docs_drone_manual_design_rate_pid, docs_drone_manual_design_collective_hover_model, docs_drone_manual_design_flu_mixer_matrix, docs_drone_manual_design_allocation_policy, docs_drone_manual_design_pwm_200hz_output [EXTRACTED 1.00]
- **Sensor-to-estimator pipeline** — docs_drone_manual_design_sample_contract, docs_drone_manual_design_micolink_parser, docs_drone_manual_design_range_height_geometry, docs_drone_manual_design_flow_rotation_lever_arm, docs_drone_manual_design_bmp_aux_fallback, docs_drone_manual_design_alpha_beta_observer, docs_drone_manual_design_xy_odometry, docs_drone_manual_design_common_corrected_gyro, docs_drone_manual_design_quaternion_complementary_filter [EXTRACTED 1.00]
- **Firmware safety layer: pre-arm gate, failsafe timers, loop watchdog and tip-over guard** — firmware_lab_docs_reference_firmware_pre_arm_checks, firmware_lab_docs_reference_firmware_failsafe_timing, firmware_lab_docs_reference_firmware_loop_watchdog, firmware_lab_docs_reference_firmware_tip_over_guard, firmware_lab_docs_reference_source_build_link_loss_descent [EXTRACTED 1.00]
- **ESP32 signal wiring in Fritzing artifact** — docs_drone_manual_working_hardware_sources_fritzing_nets_esp32_devkit_30pin, docs_drone_manual_working_hardware_sources_fritzing_nets_mpu6050_gy521, docs_drone_manual_working_hardware_sources_fritzing_nets_oled_128x64_i2c, docs_drone_manual_working_hardware_sources_fritzing_nets_adafruit_bmp388_3966, docs_drone_manual_working_hardware_sources_fritzing_nets_mtf01_module, docs_drone_manual_working_hardware_sources_fritzing_nets_littlebee_20a_esc, docs_drone_manual_working_hardware_sources_fritzing_nets_neo6m_gps [EXTRACTED 1.00]
- **Local horizontal hold pipeline from flow to tilt** — docs_drone_manual_chapters_11_horizontal_hold_and_anchor_s_flow_k_rot_calibration, docs_drone_manual_chapters_08_uoc_luong_trang_thai_flow_velocity_pipeline, docs_drone_manual_chapters_08_uoc_luong_trang_thai_odometry_origin_at_arm, docs_drone_manual_chapters_11_horizontal_hold_and_anchor_xy_cascade, docs_drone_manual_chapters_09_dieu_khien_motor_modes_acceleration_to_tilt, docs_drone_manual_chapters_11_horizontal_hold_and_anchor_local_hold [EXTRACTED 1.00]
- **Residual RL stack: geometric PD, PPO residual, randomized model** — firmware_lab_docs_guide_07_rl_en_geometric_pd, firmware_lab_docs_guide_07_rl_en_ppo_policy, firmware_lab_docs_guide_07_rl_en_domain_randomization, firmware_lab_docs_guide_07_rl_en_hover_thrust_estimate [EXTRACTED 1.00]
- **Mode and safety invariants** — docs_drone_manual_chapters_09_dieu_khien_motor_modes_mode_state_machine, docs_drone_manual_chapters_09_dieu_khien_motor_modes_health_vs_eligibility, docs_drone_manual_chapters_09_dieu_khien_motor_modes_idempotent_land, docs_drone_manual_chapters_09_dieu_khien_motor_modes_touchdown_latch, docs_drone_manual_chapters_09_dieu_khien_motor_modes_atomic_kill_latch, docs_drone_manual_chapters_09_dieu_khien_motor_modes_failsafe_policy_table [EXTRACTED 1.00]
- **Staged hardware validation pipeline A to I** — drone_alt_hold_1m_docs_test_plan_stage_a, drone_alt_hold_1m_docs_test_plan_stage_b, drone_alt_hold_1m_docs_test_plan_stage_c, drone_alt_hold_1m_docs_test_plan_stage_d, drone_alt_hold_1m_docs_test_plan_stage_e, drone_alt_hold_1m_docs_test_plan_stage_f, drone_alt_hold_1m_docs_test_plan_stage_g, drone_alt_hold_1m_docs_test_plan_stage_h, drone_alt_hold_1m_docs_test_plan_stage_i [EXTRACTED 1.00]
- **ToF altitude hold pipeline: gated range, hover feed-forward with voltage compensation, PID and landing** — firmware_lab_docs_reference_firmware_tf0850_estimation, firmware_lab_docs_reference_firmware_voltage_compensation, firmware_lab_docs_reference_firmware_altitude_params, firmware_lab_docs_reference_source_build_alt_hold_mode, firmware_lab_docs_reference_firmware_auto_takeoff_landing [INFERRED 0.85]

## Communities (101 total, 7 thin omitted)

### Community 0 - "drone_espnow_final.ino"
Cohesion: 0.07
Nodes (67): accelWeight(), accumAdd(), accumMean(), accumReset(), armConditionsMet(), calibrateImu(), cascaded_compute(), cascaded_freeze_i() (+59 more)

### Community 1 - "Telemetry packet v5 fields"
Cohesion: 0.02
Nodes (82): TelemPacket, accW, altitudeCorrectionUs, altitudeGapMaxUs, altitudeIntegralUs, altitudeM, altitudeSetpointM, altitudeSource (+74 more)

### Community 2 - "Altitude estimator internals"
Cohesion: 0.02
Nodes (99): AltitudeEstimator, baroAligned, baroCount, baroEma, baroHistory, baroNext, baroOffset, baroTime (+91 more)

### Community 3 - "reference_core.py"
Cohesion: 0.07
Nodes (41): Host reference code run (7 PASS groups), Chapter 8: State estimation from fresh samples, Alpha-beta height observer at CG, Quaternion complementary filter AHRS, allocate(), AlphaBeta, angles_to_accel(), arm_frame() (+33 more)

### Community 4 - "sender_1m.ino"
Cohesion: 0.06
Nodes (37): CommandCode, CMD_ARM, CMD_DISARM, CMD_HEARTBEAT, CMD_KILL, CMD_LAND, CMD_OLED_LIVE, CMD_OTA (+29 more)

### Community 5 - "Unified design v1.0"
Cohesion: 0.10
Nodes (36): A08 flow lacks gyro rotation compensation, XY acceleration to attitude setpoint, Proposed acceptance targets (RMS/p95, independent reference), Allocation policy (roll/pitch then yaw then collective), Alpha-beta z/vz observer (range primary), Author handoff after freeze, Battery voltage divider on GPIO34 ADC1, BMP3xx auxiliary barometer fallback (+28 more)

### Community 6 - "Odometry, ESC driver, ESP-NOW tasks"
Cohesion: 0.05
Nodes (47): , CMD_ARM, CMD_DISARM, CMD_HEARTBEAT, CMD_KILL, CMD_LAND, CMD_OLED_LIVE, CMD_OTA (+39 more)

### Community 7 - "Manual reviews and releases"
Cohesion: 0.10
Nodes (28): Actual agent model/effort table, Checkpoint: drone design and manual, Drone Tuning Lab educational simulator, Manual release 1.0 (110-page PDF, archived), Manual release 1.1 (94-page PDF), sample_config.json (41 null, arm_allowed=false), Private Sites hosting not published, Vietnamese editorial and print review (v1.0) (+20 more)

### Community 8 - "Tuning Lab JS checks"
Cohesion: 0.07
Nodes (20): artifacts, assert, browser, fs, lab, path, {spawn}, assert (+12 more)

### Community 9 - "Vector"
Cohesion: 0.07
Nodes (12): applyAcc(), applyGyro(), estimate(), Quaternion, w, x, y, z (+4 more)

### Community 10 - "Drone audit: evidence and diagnosis"
Cohesion: 0.07
Nodes (44): A02 XY origin reset at calibration, liftoff and first hold, A03 gyro bias split between AHRS and rate loop, A06 height datum relative to groundRangeM, A07 flow scale uses filtered range and drain-time age, A09 yaw transform sign mismatch (conditional on mounting), A10 repeated fusion correction on the same measurement, A11 calibration validity without stillness/variance gates, A12 dt clamp, polling without DRDY, insufficient log rates (+36 more)

### Community 11 - "Chapter 7: Sensors, units and reliability"
Cohesion: 0.33
Nodes (7): Chapter 7: Sensors, units and reliability, Baro offset alignment to range z_CG, Barometric relative height h = -(R·T/g)·ln(P/P0), MPU6050 scale (65.5 LSB/dps, 8192 LSB/g) and six-face calibration, MicoAir Micolink decoder documentation, Micolink 0x51 frame parser (27-byte frame, sum8), Range and flow quality gates

### Community 12 - "Fritzing wiring nets"
Cohesion: 0.21
Nodes (25): Suspect Fritzing power net (Mini360 IN+/IN-), Signal pin map (ESC 26/13/14/27, MPU 32/33, AUX 21/22, MTF 19/23), Mini-360 power net artifact errors, Pin/source truth matrix, Sensor identity not settled (BMP390, MTF-01 V1.1), Unverified BOM (ESC, Mini-360, battery, motor, frame), Adafruit BMP388 #3966 part, AUX I2C net D21 SDA / D22 SCL (OLED+BMP) (+17 more)

### Community 13 - "controlTick"
Cohesion: 0.18
Nodes (18): accelWeight(), accumAdd(), accumMean(), accumReset(), calibrateImu(), calSampleBatch(), checkAttitudeError(), estimateAttitude() (+10 more)

### Community 14 - "cascaded_compute"
Cohesion: 0.27
Nodes (11): cascaded_compute(), cascaded_reset(), CascadedAxis, LowPassFilter, lpf_preset(), lpf_reset(), lpf_update(), pid_compute() (+3 more)

### Community 15 - "serial_log.py"
Cohesion: 0.22
Nodes (5): Logger, main(), open_port(), reader(), stamp()

### Community 16 - "Chapter 9: Attitude control, motor allocation and modes"
Cohesion: 0.16
Nodes (24): CG, torque and mixer signs from geometry, Chapter 3: Feedback, PID and command limits, Back-calculation anti-windup, Cascade control structure, Derivative on measurement, Negative feedback error e = x_sp - x, PT1/EMA low-pass filter alpha = 1 - exp(-dt/tau), Rate PID storing I as command contribution [µs] (+16 more)

### Community 17 - "Requirements and technical review manual v1.1"
Cohesion: 0.10
Nodes (25): Appendices: glossary, sources, maintenance, Evidence source map to original firmware, Glossary of control and estimation terms, Drone manual outputs and rebuild README, build_book.py manual build pipeline, Manual version 1.1 (13 chapters, 54 exercises, 94-page PDF), Connector voltage-drop case (20 A, 20 to 5 mOhm), Manual v1.1 editorial report (+17 more)

### Community 18 - "control.ino"
Cohesion: 0.13
Nodes (14): AutoFlightSource, AUTO_SOURCE_FAILSAFE, AUTO_SOURCE_MAVLINK, AUTO_SOURCE_NONE, AUTO_SOURCE_PILOT, getAutoFlightPhaseValue(), OffboardSetpointKind, OFFBOARD_SETPOINT_ATTITUDE (+6 more)

### Community 19 - "wifi.ino"
Cohesion: 0.07
Nodes (27): cameraIndexHandler(), cameraStreamHandler(), cameraUnavailable(), claimCameraStream(), releaseCameraStream(), setupCameraStream(), startCameraHttpServer(), hexDigit() (+19 more)

### Community 20 - "parameters.ino"
Cohesion: 0.22
Nodes (12): sendPendingMavlinkParameter(), findParameterIndex(), getParameter(), getParameterName(), Parameter, cache, integer, name (+4 more)

### Community 21 - "Tuning workbench Python"
Cohesion: 0.17
Nodes (14): linear_fit(), main(), matrix_fit(), mv(), rms(), rows(), save_svg(), solve() (+6 more)

### Community 22 - "Lab IMU driver and calibration"
Cohesion: 0.19
Nodes (20): doCommand(), acquireIMUSample(), calibrateAccel(), calibrateGyroOnce(), calibrationStdDev(), collectAccelCalibrationPose(), configureIMU(), getGyroCalibrationStateName() (+12 more)

### Community 23 - "Tuning Lab model and A/B workflow"
Cohesion: 0.19
Nodes (14): Config validator blocks ARM on missing measurements, Proposed loop rate schedule (IMU 1 kHz, rate 250 Hz, outer 50 Hz), sample_config.json template, Tuning Lab model contract and scope (simulation v1.1), Mapping of 41 measurement_required template fields, Simulation KPI metrics and windows, Simulation plant: linear thrust around hover with first-order motor lag, Simulation schedule: physics 1 ms, rate 4 ms, outer 20 ms, baro 40 ms (+6 more)

### Community 24 - "Repeatable verification and flight-tuning test plan"
Cohesion: 0.23
Nodes (14): Abort, rollback and retest procedure, Completion evidence matrix, Repeatable verification and flight-tuning test plan, Run identity and required record, Roles, test environment and safety prerequisites, Stage A static, model, schema and build gate, Stage B props-off startup, command and sensor bench, Stage C props-off fault injection and communications (+6 more)

### Community 25 - "Lab TF-0850 flow driver"
Cohesion: 0.12
Nodes (17): checkOpticalFlowHealth(), OpticalFlowRawData, dataValid, flowX, flowY, integrationTime, moduleVersion, packetSequence (+9 more)

### Community 26 - "Third-party notices"
Cohesion: 0.09
Nodes (21): SBUS, Android and ROS 2 control options, 01 Project overview, Open32Drone micro quadrotor, Open32Drone system overview, Documentation and updates (English index), Changelog, Contributing, Pull request and issue guidelines (+13 more)

### Community 27 - "Chapter 6: Tools, firmware and timing"
Cohesion: 0.23
Nodes (10): t_sample / t_receive / t_publish and sample age, Chapter 6: Tools, firmware and timing, Reproducible Arduino CLI toolchain, Consistent state snapshot (mutex / double buffer / sequence check), Firmware module data contracts, Navigation reorder queue with 10 ms watermark, SampleHeader, ImuSample, RangeFlowSample, StateSnapshot, MotorResult, Separate t_h, t_xy and t_imu timelines (+2 more)

### Community 28 - "Pin mapping and sensors"
Cohesion: 0.14
Nodes (15): VBAT_SW 100k/100k divider to GPIO1/A0, Altitude and automatic takeoff parameter defaults, Brushed motor LEDC PWM 10 kHz 10-bit, 10% armed idle, esc.txt numeric list 4, 2, 1, 3, Unlabelled ordering 4-2-1-3, BMP388 barometer on I2C-1 GPIO21/22 (0x76/0x77), cali.ino escPin1..4 order 13, 26, 27, 14 differs from flight firmware, ESP32 Pin Mapping - Drone Flight Controller v1.4 (+7 more)

### Community 29 - "Lab firmware reference"
Cohesion: 0.13
Nodes (21): Loop-rate diagnosis with time and perf, Low-battery LED warning on GPIO21 (3.10 V / 3.20 V hysteresis), Flix flight-control core (Oleg Kalachev), MAVLink Arduino 2.0.25, Attitude estimator from accelerometer and gyro (no magnetometer), Boot sequence with cold-boot gyro calibration, Firmware reference, Automatic optical-flow ground bias from 30 stationary samples (+13 more)

### Community 30 - "loop"
Cohesion: 0.09
Nodes (28): estimateHeight(), loop(), PerformanceStage, PERF_CLI, PERF_CONTROL, PERF_ESTIMATE, PERF_HOUSEKEEPING, PERF_IMU (+20 more)

### Community 31 - "Lab safety and failsafe"
Cohesion: 0.30
Nodes (17): sendMavlinkStatusTextf(), autoFailsafe(), descend(), failsafe(), forceDisarm(), mavlinkLinkHealthy(), mavlinkManualControlHealthy(), offboardFailsafe() (+9 more)

### Community 32 - "Manual hardware selection"
Cohesion: 0.18
Nodes (15): Chapter 4: Hardware understanding and selection, BMP3xx barometer (BMP388 0x50 / BMP390 0x60), Bosch BMP388 / BMP390 datasheets, ESC x4 driven by 200 Hz PWM at 3V3 logic, ESP32 classic DevKit, ESP-NOW sender for command and heartbeat, I2C pull-up parallel resistance, Mechanical layout: IMU near CG, MTF facing floor, BMP shielded (+7 more)

### Community 33 - "Book build tool"
Cohesion: 0.17
Nodes (15): chapter_files(), check_links(), find_browser(), inspect_pdf(), main(), make_html(), make_markdown(), normalize_links() (+7 more)

### Community 34 - "Bảng tham số, cấu hình `0xA41F1202`"
Cohesion: 0.08
Nodes (25): ARM và an toàn, Bù ga theo góc nghiêng, Bù quay cho optical flow, Bù trôi yaw, Bù trọng tâm và trim, Bảng tham số, cấu hình `0xA41F1207`, Bộ lọc, Chân ESC (X-frame) (+17 more)

### Community 35 - "drone_alt_hold_1m README"
Cohesion: 0.16
Nodes (18): Calibration origin and multi-height normalization, Configuration signature 0xA41F1101, Control data flow from MTF01P and BMP388 to the ESCs, drone_alt_hold_1m README, Encrypted ESP-NOW 12-byte control packet, Main failsafe paths table, Optical flow axis mapping (FLOW_SWAP_XY, FLOW_X_SIGN, FLOW_Y_SIGN), Hardware and pin mapping (+10 more)

### Community 36 - "Takeoff/landing phase control"
Cohesion: 0.23
Nodes (15): altitudeThrottle(), beginLandingMotorRamp(), beginTouchdownDetection(), captureLandingRampStart(), landingModeActive(), landingNearGround(), resetHorizontalController(), resetHorizontalReference() (+7 more)

### Community 37 - "Nạp firmware, nạp qua WiFi (OTA) và ghi log"
Cohesion: 0.15
Nodes (12): 1. Chuẩn bị, 2.1. Nạp sender, 2.2. Nạp drone, 2.3. Tìm cổng COM, 2. Lần đầu: nạp qua cáp USB, 4. Khi nào vẫn phải dùng cáp USB, 5.1. Chạy script, 5.2. Gõ lệnh (+4 more)

### Community 38 - "updateAutoFlightControl"
Cohesion: 0.31
Nodes (12): beginAutomaticLanding(), cancelAutomaticFlight(), completeAutomaticLanding(), handOverAssistedTakeoff(), startAutomaticLanding(), startAutomaticTakeoff(), startPilotAssistedTakeoff(), startPilotAutomaticLanding() (+4 more)

### Community 39 - "03 Firmware and first flight"
Cohesion: 0.31
Nodes (9): Router STA mode with 8 s AP fallback, Body-frame step to absolute odometry target, 05 ROS 2 control, flight_test program with feedback-checked arrival, Keyboard control node, MAVROS over MAVLink UDP 14550, open32drone_driver ROS 2 package, Open32Drone ROS topics (state, odom, range, cmd_vel, goal_pose) (+1 more)

### Community 40 - "Workbench selfcheck tools"
Cohesion: 0.12
Nodes (5): main(), close(), main(), run(), write()

### Community 41 - "cli.ino"
Cohesion: 0.40
Nodes (4): handleInput(), pause(), print(), mavlinkPrint()

### Community 42 - "setup"
Cohesion: 0.17
Nodes (16): 11. Telemetry và log, 2. Thực thi, core và chia sẻ dữ liệu, cascaded_init(), controlWdtBegin(), escInitTimer(), espnowInit(), imuDrdyBegin(), lpf_init() (+8 more)

### Community 43 - "Design cross-review (Survey B)"
Cohesion: 0.13
Nodes (20): A01 false flow-loss abort before liftoff, A04 mixer collective sacrifice without residual, A05 touchdown keeps attitude/mixer authority, ANCHORED_HOLD extension, Failsafe event table, Health versus eligibility separation, KILL atomic latched emergency path, Mode state machine BOOT to TOUCHDOWN (+12 more)

### Community 44 - "PID"
Cohesion: 0.12
Nodes (11): PID, d, derivative, dtMax, i, integral, lpf, p (+3 more)

### Community 45 - "Lab RC input"
Cohesion: 0.28
Nodes (13): calibrateRC(), calibrateRCChannel(), normalizeRC(), printRCCalibration(), rcControlsNeutralForIntent(), rcEmergencyDisarmRequested(), rcGroundReleaseAllowed(), readRC() (+5 more)

### Community 46 - "Manual log selfcheck examples"
Cohesion: 0.15
Nodes (12): rejected(), write(), analyze(), finite(), load_csv(), longest_flag_span(), main(), metrics() (+4 more)

### Community 47 - "Chapter 2: Forces, frames and motion"
Cohesion: 0.15
Nodes (15): Chapter 2: Forces, frames and motion, FLU right-handed body frame at CG, Range, h_sensor, z_CG and h_bottom datums, IMU mounting matrix R_BS, Lever arm velocity omega × r, Rotation matrix R_WB = Rz(psi)·Ry(theta)·Rx(phi), Accelerometer specific force, Trapezoidal odometry integration on fresh samples (+7 more)

### Community 48 - "runFlightControl"
Cohesion: 0.15
Nodes (16): 4. Điều khiển tư thế, angleBoost(), applyHorizontalSetpoint(), cgCompensationScale(), cgPitchCompensation(), cgRollCompensation(), motor_mix(), motorMixGroundLimited() (+8 more)

### Community 49 - "Lab hardware guide"
Cohesion: 0.18
Nodes (14): 5 V / 1 A boost module, 02 Start building (hardware guide), IMU 3V3/5V0 supply solder jumper, 8520 brushed motor with 60 mm propeller, MPU9250 IMU module over I2C, Power-source jumper cap (USB or battery), Per-aircraft shopping list, Reference takeoff mass 81 g with 18350 battery (+6 more)

### Community 50 - "cali.ino"
Cohesion: 0.27
Nodes (8): countdown(), loop(), oledHeader(), oledMotorRun(), setup(), showCountdown(), showStatus(), writeAll()

### Community 51 - "Lab utilities"
Cohesion: 0.13
Nodes (7): Delay, delay, start, Rate, last, rate, splitString()

### Community 52 - "09_rate_case.py"
Cohesion: 0.29
Nodes (4): metrics(), rms(), simulate(), svg()

### Community 53 - "MavlinkFastTelemetrySlot"
Cohesion: 0.25
Nodes (8): MavlinkFastTelemetrySlot, MAV_FAST_ACTUATORS, MAV_FAST_ATTITUDE, MAV_FAST_DISTANCE, MAV_FAST_IMU, MAV_FAST_LOCAL_POSITION, MAV_FAST_RC, MAV_FAST_SLOT_COUNT

### Community 54 - "control"
Cohesion: 0.14
Nodes (18): Battery voltage hover-thrust compensation factor, ALT_HOLD vertical control with hover feed-forward and tilt compensation, STAB attitude and rate cascade, altitudeHoverFeedForward(), altitudeHoverFeedForwardTarget(), altitudeVoltageCompensationEnabled(), getHoldAltitude(), updateAltitudeHoldControl() (+10 more)

### Community 55 - "beginBmp388"
Cohesion: 0.29
Nodes (7): beginBmp388(), Bmp3Calib, bmp3Compensate(), bmp3ParseCalib(), bmpReadRegs(), bmpReadSample(), bmpWriteReg()

### Community 56 - "Kiến trúc flight controller"
Cohesion: 0.14
Nodes (14): 10. Failsafe, 1. Luồng dữ liệu tổng quát, 3. Ước lượng tư thế, 5. Mixer và ESC, 7. Điều khiển độ cao, 8. Optical flow và giữ vị trí, 9. State machine, ARM (+6 more)

### Community 57 - "requestExternalMode"
Cohesion: 0.30
Nodes (14): beginAutomaticTakeoff(), requestExternalMode(), activateStagedOffboardControl(), applyStagedOffboardSetpoint(), clearOffboardLocalControl(), clearOffboardSetpointStaging(), offboardLocalSensorsReady(), offboardSetpointPending() (+6 more)

### Community 59 - "MTF01P Micolink parser"
Cohesion: 0.15
Nodes (13): MtfParser, badCrc, good, haveSensorTime, index, lastByteUs, lastSensorMs, length (+5 more)

### Community 60 - "Connection loss and fault protection timings"
Cohesion: 0.33
Nodes (6): TF-0850 blind zone below 20 mm, Offboard 0.50 s watchdog captures current position, Automatic takeoff and landing with touchdown detection, Connection loss and fault protection timings, Tip-over guard: tilt over 70 deg for 250 ms disarms, Link-loss descent: range-controlled or timed thrust reduction

### Community 61 - "Lab tuning guide"
Cohesion: 0.21
Nodes (12): AI-assisted log analysis and tuning, Altitude parameters ALT_P/I/D, ALT_HOVER, ALT_VEL_MAX, simulation/course/analyze_log.py, Android control-stream link loss, Attitude PID parameters CTL_R/P_P and RATE_P/I/D, 04 Flight tuning, 25 Hz RAM ring-buffer flight log (log dump), OTA acceptance conditions and rollback (+4 more)

### Community 62 - "FlowCalAxis"
Cohesion: 0.20
Nodes (7): FlowCalAxis, n, sx, sxx, sxy, sy, syy

### Community 63 - "Tuning Lab independent simulation review"
Cohesion: 0.18
Nodes (13): PWM 200 Hz 16-bit output and stop, ESC LEDC 200 Hz output and cali 50 Hz autosweep, Tuning Lab independent simulation review, R02 bottom velocity slew kept separately, R03 frequency-aware PWM quantization tolerance, R08 pulse at stop gives zero thrust, Meaningful regression checks to retain, Tuning Lab v1.1 model and teaching review (+5 more)

### Community 64 - "MavlinkSlowTelemetrySlot"
Cohesion: 0.25
Nodes (8): MavlinkSlowTelemetrySlot, MAV_SLOW_AVAILABLE_MODES, MAV_SLOW_BATTERY, MAV_SLOW_CURRENT_MODE, MAV_SLOW_EXTENDED_STATE, MAV_SLOW_HEARTBEAT, MAV_SLOW_SLOT_COUNT, MAV_SLOW_SYSTEM_STATUS

### Community 65 - "6. Ước lượng độ cao"
Cohesion: 0.40
Nodes (5): 6. Ước lượng độ cao, BMP388, Calibration độ cao, Hợp nhất, MTF01P range

### Community 66 - "layout.py"
Cohesion: 0.13
Nodes (9): build(), route(), silkscreen(), XI(), header(), Hole, Pad, Part (+1 more)

### Community 67 - "MTF range and flow acceptance"
Cohesion: 0.25
Nodes (3): MtfRangeFrame, readLe16s(), readLe32()

### Community 68 - "controlTick"
Cohesion: 0.18
Nodes (19): airborne(), altitudeRead(), AltitudeSnapshot, armConditionsMet(), controlTick(), disarmNow(), escWriteAll(), handlePendingCommand() (+11 more)

### Community 69 - "03 Firmware and first flight"
Cohesion: 0.15
Nodes (13): Motor numbering M0 rear-left, M1 rear-right, M2 front-right, M3 front-left, Six-face accelerometer calibration (ca), Android first flight with position-hold takeoff, Battery-voltage scale calibration (PWR_VOLT_SCALE), 03 Firmware and first flight, Motor test commands mrl/mrr/mfr/mfl, SBUS three-position switch STAB/ALT_HOLD/POS_HOLD, SBUS arm, assisted takeoff, landing and emergency-stop stick gestures (+5 more)

### Community 70 - "Chapter 11: Horizontal hold and drift limits"
Cohesion: 0.12
Nodes (23): Chapter 1: Understanding the task, Bottom clearance setpoint range 0.80-1.00 m (0.90 m integration), Observability of absolute position and yaw, Attitude hold vs altitude hold vs position hold, Position drift from velocity bias e_p ≈ b_v·t, Drift bound diagnostic sigma_p² and B_p, Odometry origin captured once at ARM, Chapter 11: Horizontal hold and drift limits (+15 more)

### Community 71 - "PARAMETERS.md"
Cohesion: 0.33
Nodes (4): Bắt đầu từ đâu, DRONEV3, Lưu ý, Thư mục

### Community 72 - "3. Những lần sau: nạp drone qua WiFi"
Cohesion: 0.40
Nodes (5): 3.1. Điều kiện, 3.2. Các bước, 3.3. Lần đầu nạp OTA trên Windows: tường lửa, 3.4. Nạp OTA không cần Arduino IDE, 3. Những lần sau: nạp drone qua WiFi

### Community 73 - "setup"
Cohesion: 0.17
Nodes (14): setupCamera(), setup(), lowVoltageWarningActive(), setLED(), setupLED(), updateLED(), setupControlLoopWatchdog(), setupOtaBootValidation() (+6 more)

### Community 74 - "log.ino"
Cohesion: 0.22
Nodes (10): copyLogDataBytes(), logData(), logDataSizeBytes(), LogEntry, name, value, prepareLogData(), printLogData() (+2 more)

### Community 75 - "pcbgen.py"
Cohesion: 0.15
Nodes (13): Sinh lại file, _ccw(), _chamfer_pts(), chamfer_tracks(), copper_items(), d_pt_seg(), d_seg_seg(), drc() (+5 more)

### Community 76 - "AutoFlightPhase"
Cohesion: 0.40
Nodes (5): AutoFlightPhase, AUTO_FLIGHT_IDLE, AUTO_LAND_DESCEND, AUTO_LAND_FLARE, AUTO_TAKEOFF

### Community 77 - "Micolink parser states"
Cohesion: 0.22
Nodes (9): State, CHECKSUM, DEV, HEAD, LEN, MSG, PAYLOAD, SEQ (+1 more)

### Community 78 - "Mode state machine BOOT/DISARMED → PREARM → ARMED_IDLE → TAKEOFF → ALT_HOLD/LOCAL_HOLD → LAND → TOUCHDOWN, FAULT_LATCH"
Cohesion: 0.24
Nodes (8): Range primary, baro fallback with frozen offset, Failsafe policy and initial thresholds, Mode state machine BOOT/DISARMED → PREARM → ARMED_IDLE → TAKEOFF → ALT_HOLD/LOCAL_HOLD → LAND → TOUCHDOWN, FAULT_LATCH, Height source fault behaviours, Integrator preload on mode transition, Gate sequence G0-G12 from bench to repeated acceptance, Layered troubleshooting chain raw → calibrated → estimate → request → final → reference, SIM_* teaching modes (LOCAL_HOLD, LAND, TOUCHDOWN, FAULT_LATCH)

### Community 79 - "Lab reinforcement learning"
Cohesion: 0.33
Nodes (8): 06 Reinforcement learning, Randomized thrust gain, mass, inertia, voltage and response time, Geometric PD base controller, simulation/course/hover_lab.py CPU PPO exercise, Isaac Sim native_isaac.py demonstration, PPO residual policy (35-dim observation, +/-4 m/s2 output), Steps toward a real-aircraft policy, URDF/USD rigid-body model with four rotor joints

### Community 80 - "ActuatorOwner"
Cohesion: 0.29
Nodes (7): ActuatorOwner, ACTUATOR_AUTONOMOUS, ACTUATOR_FAILSAFE, ACTUATOR_NONE, ACTUATOR_OFFBOARD_ATTITUDE, ACTUATOR_OFFBOARD_LOCAL, ACTUATOR_PILOT

### Community 81 - "motors.ino"
Cohesion: 0.17
Nodes (9): armControlLoopWatchdog(), completeControlLoopWatchdog(), disarmControlLoopWatchdog(), getDutyCycle(), motorPwmHealthy(), sendMotors(), setupMotors(), stopMotors() (+1 more)

### Community 83 - "GyroCalibrationState"
Cohesion: 0.50
Nodes (4): GyroCalibrationState, GYRO_CAL_COLLECTING, GYRO_CAL_COMPLETE, GYRO_CAL_WAITING

### Community 84 - "pathlib"
Cohesion: 0.15
Nodes (6): box(), text(), box(), label(), plot(), save()

### Community 85 - "gerbers"
Cohesion: 0.24
Nodes (4): _g(), Gerber, gerbers(), _text_polys()

### Community 86 - "Chapter 12: Build, log reading and acceptance"
Cohesion: 0.13
Nodes (18): Power system measured under load, Chapter 5: Assembly, wiring and bench checks, Battery voltage divider on GPIO34 ADC1, BOM identification table, Conditional power diagram VBAT → PDB/ESC, buck/BEC 5 V, 3V3 regulator, LEDC duty formula duty = round(pulse·2^bits·freq/1e6), UART log byte budget (115200 → 11.52 kB/s), Thrust stand fit for c_hover and k_c (gate G7) (+10 more)

### Community 87 - "LowPassFilter"
Cohesion: 0.29
Nodes (4): LowPassFilter, alpha, initialized, output

### Community 89 - "Mạch carrier 1 lớp cho drone ESP32"
Cohesion: 0.15
Nodes (13): Bảng rào (header), Chưa kiểm chứng, Kiểm tra trước khi cấp nguồn, Lưu ý cơ khí, Lắp ráp, Mạch carrier 1 lớp cho drone ESP32-S3, Mở trong Altium Designer 21, Rào cái của ESP32-S3 được cắt thành đoạn (+5 more)

### Community 90 - "mavlink.ino"
Cohesion: 0.12
Nodes (30): claimMavlinkOffboardControl(), copyMavlinkParameterId(), handleMavlink(), mavlinkAccelMg(), mavlinkBaseMode(), MavlinkFlightModeInfo, customMode, name (+22 more)

### Community 91 - "telemPublish"
Cohesion: 0.67
Nodes (3): telemPublish(), telemSat16(), Telemetry version 5 packet (248 bytes)

### Community 93 - "export.py"
Cohesion: 0.26
Nodes (11): _designrules_xml(), eagle_brd(), eagle_sch(), _f(), _is_smd(), _layers_xml(), netlist_csv(), _packages_xml() (+3 more)

### Community 96 - "Manual Python requirements"
Cohesion: 0.50
Nodes (4): Manual tooling Python requirements, Markdown 3.11, Pillow 12.3.0, PyMuPDF 1.28.2

### Community 102 - "Lịch sử bay thử, lỗi và các lần sửa"
Cohesion: 0.33
Nodes (5): 1. Năm lần bay thử, 2. Danh sách vấn đề F-01 đến F-12, 3. Kết quả audit A01 đến A12, 4. Nhật ký cấu hình, Lịch sử bay thử, lỗi và các lần sửa

### Community 103 - "make_all.py"
Cohesion: 0.17
Nodes (7): main(), angle_check(), net_color(), rect_gap(), render(), spacing_check(), width_check()

### Community 108 - "updatePositionControlSplit"
Cohesion: 0.57
Nodes (6): pilotControlFresh(), clearHorizontalHoldState(), limitHorizontalSpeedCommand(), resetHorizontalHoldTracking(), updateBoundedPositionFallback(), updatePositionControlSplit()

## Ambiguous Edges - Review These
- `Unlabelled ordering 4-2-1-3` → `ESC motor pins M1 FL GPIO26, M2 FR GPIO13, M3 BR GPIO14, M4 BL GPIO27`  [AMBIGUOUS]
  main/esc.txt · relation: conceptually_related_to

## Knowledge Gaps
- **415 isolated node(s):** `delay`, `rate`, `accW`, `altitudeCorrectionUs`, `altitudeGapMaxUs` (+410 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 672 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `` connect `Odometry, ESC driver, ESP-NOW tasks` to `drone_espnow_final.ino`, `Altitude estimator internals`, `sender_1m.ino`, `controlTick`, `cascaded_compute`, `Requirements and technical review manual v1.1`, `wifi.ino`, `Chapter 6: Tools, firmware and timing`, `Takeoff/landing phase control`, `setup`, `Manual log selfcheck examples`, `runFlightControl`, `cali.ino`, `beginBmp388`, `MTF01P Micolink parser`, `MTF range and flow acceptance`, `controlTick`, `motors.ino`, `telemPublish`, `.poll`?**
  _High betweenness centrality (0.320) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `TelemPacket` (e.g. with `11. Telemetry và log` and `4. Khi nào vẫn phải dùng cáp USB`) actually correct?**
  _`TelemPacket` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `delay`, `rate`, `accW` to the rest of the system?**
  _415 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `drone_espnow_final.ino` be split into smaller, more focused modules?**
  _Cohesion score 0.06997929606625258 - nodes in this community are weakly interconnected._
- **Why does `Unified design v1.0 (frozen)` connect `Unified design v1.0` to `Manual hardware selection`, `Chapter 11: Horizontal hold and drift limits`, `Manual reviews and releases`, `Drone audit: evidence and diagnosis`, `Design cross-review (Survey B)`, `Fritzing wiring nets`, `Chapter 2: Forces, frames and motion`, `Chapter 9: Attitude control, motor allocation and modes`, `Requirements and technical review manual v1.1`, `Chapter 12: Build, log reading and acceptance`, `Tuning Lab independent simulation review`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Should `Telemetry packet v5 fields` be split into smaller, more focused modules?**
  _Cohesion score 0.024390243902439025 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Unlabelled ordering 4-2-1-3` and `ESC motor pins M1 FL GPIO26, M2 FR GPIO13, M3 BR GPIO14, M4 BL GPIO27`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._