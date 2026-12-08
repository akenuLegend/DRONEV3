# Graph Report - drovev3  (2026-12-06)

## Corpus Check
- 133 files · ~242,375 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 41 file(s) not represented in the graph (top: (none) 4, .drl 4, .brd 3)
- WARNING: 41 of 179 files seen (23%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2191 nodes · 4049 edges · 123 communities (107 shown, 16 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 398 edges (avg confidence: 0.85)
- Token cost: 827,868 input · 0 output

## Graph Freshness
- Built from commit: `3defbacc`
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
- v3/tools/pcbgen.py
- Fritzing wiring nets
- controlTick
- cascaded_compute
- serial_log.py
- Back-calculation anti-windup
- Requirements and technical review manual v1.1
- Vector
- Chapter 3: Feedback, PID and command limits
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
- v4/tools/layout.py
- wifi.ino
- Workbench selfcheck tools
- v3/tools/export.py
- mpuEnableDrdy
- Design cross-review (Survey B)
- control.ino
- Lab RC input
- Manual log selfcheck examples
- Chapter 2: Forces, frames and motion
- runFlightControl
- Lab hardware guide
- PID
- Lab utilities
- 09_rate_case.py
- MavlinkFastTelemetrySlot
- Figure
- beginBmp388
- Kiến trúc flight controller
- requestExternalMode
- estimate.ino
- MTF01P Micolink parser
- v3/tools/layout.py
- Lab tuning guide
- FlowCalAxis
- Tuning Lab independent simulation review
- v4/tools/pcbgen.py
- drc
- STAB attitude and rate cascade
- MTF range and flow acceptance
- controlTick
- 03 Firmware and first flight
- Chapter 11: Horizontal hold and drift limits
- PARAMETERS.md
- 3. Những lần sau: nạp drone qua WiFi
- log.ino
- v2/tools/pcbgen.py
- Mạch drone ESP32-S3 v4: 1 lớp, 80 x 80 mm
- Micolink parser states
- Chapter 5: Assembly, wiring and bench checks
- Lab reinforcement learning
- Mạch carrier 1 lớp cho drone ESP32-S3
- v4/tools/export.py
- Board
- pathlib
- Chapter 6: Tools, firmware and timing
- Mạch drone ESP32-S3 v3: 2 lớp, 80 x 80 mm
- mavlink.ino
- Gerber
- v2/tools/export.py
- CommandCode
- v2/tools/layout.py
- Manual Python requirements
- d_pt_seg
- Chapter 11: Horizontal hold and drift limits
- Manual front matter
- ControlPacket
- altitudeHoverFeedForward
- Lịch sử bay thử, lỗi và các lần sửa
- sys
- loop_watchdog.ino
- Pad
- 10_13_make_figures.py
- updateAutoFlightControl
- updatePositionControlSplit
- MavlinkFlightModeInfo
- RxMessage
- motors.ino
- render
- Hole
- render_toner
- Board
- PerformanceStage
- drc
- Gerber
- Gerber
- Pad
- _chamfer_pts
- gerbers
- GyroCalibrationState
- rect_gap
- Hole
- translate
- Wire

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
- `MPU6050 on I2C-0 GPIO32/33 at 0x68` --semantically_similar_to--> `MPU9250 IMU module over I2C`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/guide/03-hardware.en.md
- `ESC PWM 200 Hz 16-bit, 1000-2000 us, hover 1200 us` --semantically_similar_to--> `Brushed motor LEDC PWM 10 kHz 10-bit, 10% armed idle`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/reference/firmware.md
- `Non-blocking Micolink frame parser` --semantically_similar_to--> `TF-0850 19-byte packet gating and bounded flow velocity correction`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/reference/firmware.md
- `ESP32 strapping and restricted GPIOs` --semantically_similar_to--> `VBAT_SW 100k/100k divider to GPIO1/A0`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/guide/03-hardware.en.md
- `MicoAir MTF01P optical-flow/range sensor on UART1 GPIO19/23` --semantically_similar_to--> `CORVON TF-0850 optical-flow/ToF module (UART)`  [INFERRED] [semantically similar]
  main/PIN_MAPPING.md → firmware_lab/docs/guide/03-hardware.en.md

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

## Communities (123 total, 16 thin omitted)

### Community 0 - "drone_espnow_final.ino"
Cohesion: 0.06
Nodes (75): countdown(), loop(), oledHeader(), oledMotorRun(), setup(), showCountdown(), showStatus(), writeAll() (+67 more)

### Community 1 - "Telemetry packet v5 fields"
Cohesion: 0.02
Nodes (82): TelemPacket, accW, altitudeCorrectionUs, altitudeGapMaxUs, altitudeIntegralUs, altitudeM, altitudeSetpointM, altitudeSource (+74 more)

### Community 2 - "Altitude estimator internals"
Cohesion: 0.02
Nodes (99): AltitudeEstimator, baroAligned, baroCount, baroEma, baroHistory, baroNext, baroOffset, baroTime (+91 more)

### Community 3 - "reference_core.py"
Cohesion: 0.07
Nodes (36): Host reference code run (7 PASS groups), Quaternion complementary filter AHRS, allocate(), AlphaBeta, angles_to_accel(), arm_frame(), attitude_step(), aw_step() (+28 more)

### Community 4 - "sender_1m.ino"
Cohesion: 0.16
Nodes (15): crc16Ccitt(), emitSessionLine(), loop(), modeName(), onDataSent(), phaseName(), printHelp(), printStatus() (+7 more)

### Community 5 - "Unified design v1.0"
Cohesion: 0.10
Nodes (36): A08 flow lacks gyro rotation compensation, XY acceleration to attitude setpoint, Proposed acceptance targets (RMS/p95, independent reference), Allocation policy (roll/pitch then yaw then collective), Alpha-beta z/vz observer (range primary), Author handoff after freeze, Battery voltage divider on GPIO34 ADC1, BMP3xx auxiliary barometer fallback (+28 more)

### Community 6 - "Odometry, ESC driver, ESP-NOW tasks"
Cohesion: 0.04
Nodes (50): , CMD_ARM, CMD_DISARM, CMD_HEARTBEAT, CMD_KILL, CMD_LAND, CMD_OLED_LIVE, CMD_OTA (+42 more)

### Community 7 - "Manual reviews and releases"
Cohesion: 0.10
Nodes (28): Actual agent model/effort table, Checkpoint: drone design and manual, Drone Tuning Lab educational simulator, Manual release 1.0 (110-page PDF, archived), Manual release 1.1 (94-page PDF), sample_config.json (41 null, arm_allowed=false), Private Sites hosting not published, Vietnamese editorial and print review (v1.0) (+20 more)

### Community 8 - "Tuning Lab JS checks"
Cohesion: 0.07
Nodes (20): artifacts, assert, browser, fs, lab, path, {spawn}, assert (+12 more)

### Community 9 - "Vector"
Cohesion: 0.13
Nodes (5): Quaternion, w, x, y, z

### Community 10 - "Drone audit: evidence and diagnosis"
Cohesion: 0.07
Nodes (44): A02 XY origin reset at calibration, liftoff and first hold, A03 gyro bias split between AHRS and rate loop, A06 height datum relative to groundRangeM, A07 flow scale uses filtered range and drain-time age, A09 yaw transform sign mismatch (conditional on mounting), A10 repeated fusion correction on the same measurement, A11 calibration validity without stillness/variance gates, A12 dt clamp, polling without DRDY, insufficient log rates (+36 more)

### Community 11 - "v3/tools/pcbgen.py"
Cohesion: 0.05
Nodes (30): angle_check(), Board, capsule_geom(), _ccw(), _chamfer_pts(), chamfer_tracks(), end_r(), copper_items() (+22 more)

### Community 12 - "Fritzing wiring nets"
Cohesion: 0.21
Nodes (25): Suspect Fritzing power net (Mini360 IN+/IN-), Signal pin map (ESC 26/13/14/27, MPU 32/33, AUX 21/22, MTF 19/23), Mini-360 power net artifact errors, Pin/source truth matrix, Sensor identity not settled (BMP390, MTF-01 V1.1), Unverified BOM (ESC, Mini-360, battery, motor, frame), Adafruit BMP388 #3966 part, AUX I2C net D21 SDA / D22 SCL (OLED+BMP) (+17 more)

### Community 13 - "controlTick"
Cohesion: 0.17
Nodes (18): accumAdd(), accumMean(), accumReset(), calibrateImu(), calSampleBatch(), controlWdtBegin(), escInitTimer(), espnowInit() (+10 more)

### Community 14 - "cascaded_compute"
Cohesion: 0.20
Nodes (16): beginTouchdownDetection(), cascaded_compute(), cascaded_init(), cascaded_reset(), CascadedAxis, LowPassFilter, lpf_init(), lpf_preset() (+8 more)

### Community 15 - "serial_log.py"
Cohesion: 0.22
Nodes (5): Logger, main(), open_port(), reader(), stamp()

### Community 16 - "Back-calculation anti-windup"
Cohesion: 0.21
Nodes (14): CG, torque and mixer signs from geometry, Back-calculation anti-windup, Power system measured under load, Motor map M1 FL CW GPIO26, M2 FR CCW GPIO13, M3 BR CW GPIO14, M4 BL CCW GPIO27, Collective and XY acceleration feedback proxy (az_fb, A_eff), Inverse of final motor output for anti-windup, FLU X mixer and inverse from geometry, Multi-rate residual accumulation (250 Hz into 50 Hz) (+6 more)

### Community 17 - "Requirements and technical review manual v1.1"
Cohesion: 0.10
Nodes (25): Appendices: glossary, sources, maintenance, Evidence source map to original firmware, Glossary of control and estimation terms, Drone manual outputs and rebuild README, build_book.py manual build pipeline, Manual version 1.1 (13 chapters, 54 exercises, 94-page PDF), Connector voltage-drop case (20 A, 20 to 5 mOhm), Manual v1.1 editorial report (+17 more)

### Community 18 - "Vector"
Cohesion: 0.16
Nodes (4): Vector, x, y, z

### Community 19 - "Chapter 3: Feedback, PID and command limits"
Cohesion: 0.36
Nodes (9): Chapter 3: Feedback, PID and command limits, Cascade control structure, Derivative on measurement, Negative feedback error e = x_sp - x, PT1/EMA low-pass filter alpha = 1 - exp(-dt/tau), Rate PID storing I as command contribution [µs], Total tilt cap (5 degrees proposed), Velocity PI loop with I in m/s² (+1 more)

### Community 20 - "parameters.ino"
Cohesion: 0.13
Nodes (19): doCommand(), getGyroCalibrationStateName(), printGyroCalibrationStatus(), printIMUInfo(), sendPendingMavlinkParameter(), findParameterIndex(), getParameter(), getParameterName() (+11 more)

### Community 21 - "Tuning workbench Python"
Cohesion: 0.14
Nodes (15): cross(), linear_fit(), main(), matrix_fit(), mv(), rms(), rows(), save_svg() (+7 more)

### Community 22 - "Lab IMU driver and calibration"
Cohesion: 0.28
Nodes (14): acquireIMUSample(), calibrateAccel(), calibrateGyroOnce(), calibrationStdDev(), collectAccelCalibrationPose(), configureIMU(), printIMUCalibration(), readIMU() (+6 more)

### Community 23 - "Tuning Lab model and A/B workflow"
Cohesion: 0.19
Nodes (14): Config validator blocks ARM on missing measurements, One change with rollback (A → B → A_RETURN), Form C: parameter change and rollback, sample_config.json template, Tuning Lab model contract and scope (simulation v1.1), Mapping of 41 measurement_required template fields, Simulation KPI metrics and windows, Simulation plant: linear thrust around hover with first-order motor lag (+6 more)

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
Cohesion: 0.21
Nodes (10): Chapter 9: Attitude control, motor allocation and modes, Angle P loop near level, Atomic KILL latch bypassing the normal queue, Mode state machine BOOT/DISARMED → PREARM → ARMED_IDLE → TAKEOFF → ALT_HOLD/LOCAL_HOLD → LAND → TOUCHDOWN, FAULT_LATCH, Rate P/D tuning case A-D, Integrator preload on mode transition, Gate sequence G0-G12 from bench to repeated acceptance, Layered troubleshooting chain raw → calibrated → estimate → request → final → reference (+2 more)

### Community 28 - "Pin mapping and sensors"
Cohesion: 0.13
Nodes (17): VBAT_SW 100k/100k divider to GPIO1/A0, CORVON TF-0850 optical-flow/ToF module (UART), Automatic optical-flow ground bias from 30 stationary samples, Brushed motor LEDC PWM 10 kHz 10-bit, 10% armed idle, TF-0850 19-byte packet gating and bounded flow velocity correction, esc.txt numeric list 4, 2, 1, 3, Unlabelled ordering 4-2-1-3, BMP388 barometer on I2C-1 GPIO21/22 (0x76/0x77) (+9 more)

### Community 29 - "Lab firmware reference"
Cohesion: 0.10
Nodes (27): Loop-rate diagnosis with time and perf, Low-battery LED warning on GPIO21 (3.10 V / 3.20 V hysteresis), TF-0850 blind zone below 20 mm, Offboard 0.50 s watchdog captures current position, MAVLink Arduino 2.0.25, Altitude and automatic takeoff parameter defaults, Attitude estimator from accelerometer and gyro (no magnetometer), Automatic takeoff and landing with touchdown detection (+19 more)

### Community 30 - "loop"
Cohesion: 0.16
Nodes (18): estimateHeight(), loop(), motorsActive(), syncParameters(), beginPerformanceCycle(), computeLoopRate(), controlLoopEvery(), endPerformanceCycle() (+10 more)

### Community 31 - "Lab safety and failsafe"
Cohesion: 0.26
Nodes (18): autoFailsafe(), descend(), failsafe(), forceDisarm(), mavlinkLinkHealthy(), mavlinkManualControlHealthy(), mavlinkManualHandoverAllowed(), offboardFailsafe() (+10 more)

### Community 32 - "Manual hardware selection"
Cohesion: 0.18
Nodes (15): Chapter 4: Hardware understanding and selection, BMP3xx barometer (BMP388 0x50 / BMP390 0x60), Bosch BMP388 / BMP390 datasheets, ESC x4 driven by 200 Hz PWM at 3V3 logic, ESP32 classic DevKit, ESP-NOW sender for command and heartbeat, I2C pull-up parallel resistance, Mechanical layout: IMU near CG, MTF facing floor, BMP shielded (+7 more)

### Community 33 - "Book build tool"
Cohesion: 0.17
Nodes (15): chapter_files(), check_links(), find_browser(), inspect_pdf(), main(), make_html(), make_markdown(), normalize_links() (+7 more)

### Community 34 - "Bảng tham số, cấu hình `0xA41F1202`"
Cohesion: 0.08
Nodes (25): ARM và an toàn, Bù ga theo góc nghiêng, Bù quay cho optical flow, Bù trôi yaw, Bù trọng tâm và trim, Bảng tham số, cấu hình `0xA41F1208`, Bộ lọc, Chân ESC (X-frame) (+17 more)

### Community 35 - "drone_alt_hold_1m README"
Cohesion: 0.16
Nodes (18): Calibration origin and multi-height normalization, Configuration signature 0xA41F1101, Control data flow from MTF01P and BMP388 to the ESCs, drone_alt_hold_1m README, Encrypted ESP-NOW 12-byte control packet, Main failsafe paths table, Optical flow axis mapping (FLOW_SWAP_XY, FLOW_X_SIGN, FLOW_Y_SIGN), Hardware and pin mapping (+10 more)

### Community 36 - "Takeoff/landing phase control"
Cohesion: 0.22
Nodes (14): altitudeThrottle(), beginLandingMotorRamp(), captureLandingRampStart(), landingModeActive(), landingNearGround(), moveToward(), setTransitionPhase(), startLanding() (+6 more)

### Community 37 - "Nạp firmware, nạp qua WiFi (OTA) và ghi log"
Cohesion: 0.15
Nodes (12): 1. Chuẩn bị, 2.1. Nạp sender, 2.2. Nạp drone, 2.3. Tìm cổng COM, 2. Lần đầu: nạp qua cáp USB, 4. Khi nào vẫn phải dùng cáp USB, 5.1. Chạy script, 5.2. Gõ lệnh (+4 more)

### Community 38 - "v4/tools/layout.py"
Cohesion: 0.21
Nodes (9): bottom_parts(), build(), _rect(), route(), silkscreen(), _smd2(), top_parts(), YM() (+1 more)

### Community 39 - "wifi.ino"
Cohesion: 0.06
Nodes (35): cameraIndexHandler(), cameraStreamHandler(), cameraUnavailable(), claimCameraStream(), releaseCameraStream(), setupCamera(), setupCameraStream(), startCameraHttpServer() (+27 more)

### Community 40 - "Workbench selfcheck tools"
Cohesion: 0.16
Nodes (4): close(), main(), run(), write()

### Community 41 - "v3/tools/export.py"
Cohesion: 0.15
Nodes (16): _designrules_xml(), eagle_brd(), eagle_sch(), _f(), gerbers(), _is_smd(), _layers_xml(), netlist_csv() (+8 more)

### Community 42 - "mpuEnableDrdy"
Cohesion: 0.67
Nodes (4): mpuEnableDrdy(), mpuInit(), mpuRead(), mpuWrite()

### Community 43 - "Design cross-review (Survey B)"
Cohesion: 0.13
Nodes (20): A01 false flow-loss abort before liftoff, A04 mixer collective sacrifice without residual, A05 touchdown keeps attitude/mixer authority, ANCHORED_HOLD extension, Failsafe event table, Health versus eligibility separation, KILL atomic latched emergency path, Mode state machine BOOT to TOUCHDOWN (+12 more)

### Community 44 - "control.ino"
Cohesion: 0.06
Nodes (26): ActuatorOwner, ACTUATOR_AUTONOMOUS, ACTUATOR_FAILSAFE, ACTUATOR_NONE, ACTUATOR_OFFBOARD_ATTITUDE, ACTUATOR_OFFBOARD_LOCAL, ACTUATOR_PILOT, AutoFlightPhase (+18 more)

### Community 45 - "Lab RC input"
Cohesion: 0.18
Nodes (17): handleInput(), pause(), print(), mavlinkPrint(), calibrateRC(), calibrateRCChannel(), normalizeRC(), printRCCalibration() (+9 more)

### Community 46 - "Manual log selfcheck examples"
Cohesion: 0.13
Nodes (13): rejected(), write(), analyze(), finite(), load_csv(), longest_flag_span(), main(), metrics() (+5 more)

### Community 47 - "Chapter 2: Forces, frames and motion"
Cohesion: 0.12
Nodes (21): Chapter 2: Forces, frames and motion, FLU right-handed body frame at CG, Range, h_sensor, z_CG and h_bottom datums, IMU mounting matrix R_BS, Lever arm velocity omega × r, Rotation matrix R_WB = Rz(psi)·Ry(theta)·Rx(phi), Accelerometer specific force, Trapezoidal odometry integration on fresh samples (+13 more)

### Community 48 - "runFlightControl"
Cohesion: 0.18
Nodes (14): angleBoost(), applyHorizontalSetpoint(), cgCompensationScale(), cgPitchCompensation(), cgRollCompensation(), motor_mix(), motorMixGroundLimited(), motorMixTakeoffTransfer() (+6 more)

### Community 49 - "Lab hardware guide"
Cohesion: 0.16
Nodes (15): 5 V / 1 A boost module, 02 Start building (hardware guide), IMU 3V3/5V0 supply solder jumper, 8520 brushed motor with 60 mm propeller, Motor numbering M0 rear-left, M1 rear-right, M2 front-right, M3 front-left, MPU9250 IMU module over I2C, Power-source jumper cap (USB or battery), Per-aircraft shopping list (+7 more)

### Community 50 - "PID"
Cohesion: 0.12
Nodes (11): PID, d, derivative, dtMax, i, integral, lpf, p (+3 more)

### Community 51 - "Lab utilities"
Cohesion: 0.13
Nodes (7): Delay, delay, start, Rate, last, rate, splitString()

### Community 52 - "09_rate_case.py"
Cohesion: 0.29
Nodes (4): metrics(), rms(), simulate(), svg()

### Community 53 - "MavlinkFastTelemetrySlot"
Cohesion: 0.12
Nodes (16): MavlinkFastTelemetrySlot, MAV_FAST_ACTUATORS, MAV_FAST_ATTITUDE, MAV_FAST_DISTANCE, MAV_FAST_IMU, MAV_FAST_LOCAL_POSITION, MAV_FAST_RC, MAV_FAST_SLOT_COUNT (+8 more)

### Community 55 - "beginBmp388"
Cohesion: 0.29
Nodes (7): beginBmp388(), Bmp3Calib, bmp3Compensate(), bmp3ParseCalib(), bmpReadRegs(), bmpReadSample(), bmpWriteReg()

### Community 56 - "Kiến trúc flight controller"
Cohesion: 0.08
Nodes (26): 10. Failsafe, 11. Telemetry và log, 1. Luồng dữ liệu tổng quát, 2. Thực thi, core và chia sẻ dữ liệu, 3. Ước lượng tư thế, 4. Điều khiển tư thế, 5. Mixer và ESC, 6. Ước lượng độ cao (+18 more)

### Community 57 - "requestExternalMode"
Cohesion: 0.31
Nodes (13): requestExternalMode(), activateStagedOffboardControl(), applyStagedOffboardSetpoint(), clearOffboardLocalControl(), clearOffboardSetpointStaging(), offboardLocalSensorsReady(), offboardSetpointPending(), offboardSetpointStreamReady() (+5 more)

### Community 58 - "estimate.ino"
Cohesion: 0.26
Nodes (7): applyAcc(), applyGyro(), estimate(), estimateHorizontalVelocity(), median3(), worldVelocityEstimate(), operator *()

### Community 59 - "MTF01P Micolink parser"
Cohesion: 0.15
Nodes (13): MtfParser, badCrc, good, haveSensorTime, index, lastByteUs, lastSensorMs, length (+5 more)

### Community 60 - "v3/tools/layout.py"
Cohesion: 0.21
Nodes (9): bottom_parts(), build(), _rect(), route(), silkscreen(), _smd2(), top_parts(), YM() (+1 more)

### Community 61 - "Lab tuning guide"
Cohesion: 0.17
Nodes (14): Battery-voltage scale calibration (PWR_VOLT_SCALE), AI-assisted log analysis and tuning, Altitude parameters ALT_P/I/D, ALT_HOVER, ALT_VEL_MAX, simulation/course/analyze_log.py, Android control-stream link loss, Attitude PID parameters CTL_R/P_P and RATE_P/I/D, Battery discharge and bounded thrust feed-forward, 04 Flight tuning (+6 more)

### Community 62 - "FlowCalAxis"
Cohesion: 0.20
Nodes (7): FlowCalAxis, n, sx, sxx, sxy, sy, syy

### Community 63 - "Tuning Lab independent simulation review"
Cohesion: 0.18
Nodes (13): PWM 200 Hz 16-bit output and stop, ESC LEDC 200 Hz output and cali 50 Hz autosweep, Tuning Lab independent simulation review, R02 bottom velocity slew kept separately, R03 frequency-aware PWM quantization tolerance, R08 pulse at stop gives zero thrust, Meaningful regression checks to retain, Tuning Lab v1.1 model and teaching review (+5 more)

### Community 64 - "v4/tools/pcbgen.py"
Cohesion: 0.19
Nodes (6): _ccw(), d_seg_seg(), item_dist(), rect_gap(), spacing_check(), Via

### Community 65 - "drc"
Cohesion: 0.21
Nodes (9): capsule_geom(), copper_items(), drc(), find(), union(), Item, make_pour(), min_clearances() (+1 more)

### Community 66 - "STAB attitude and rate cascade"
Cohesion: 0.47
Nodes (4): STAB attitude and rate cascade, controlAttitude(), controlRates(), controlTorque()

### Community 67 - "MTF range and flow acceptance"
Cohesion: 0.25
Nodes (3): MtfRangeFrame, readLe16s(), readLe32()

### Community 68 - "controlTick"
Cohesion: 0.15
Nodes (23): accelWeight(), airborne(), altitudeRead(), AltitudeSnapshot, armConditionsMet(), checkAttitudeError(), controlTick(), disarmNow() (+15 more)

### Community 69 - "03 Firmware and first flight"
Cohesion: 0.14
Nodes (18): Six-face accelerometer calibration (ca), Android first flight with position-hold takeoff, 03 Firmware and first flight, Router STA mode with 8 s AP fallback, SBUS three-position switch STAB/ALT_HOLD/POS_HOLD, SBUS arm, assisted takeoff, landing and emergency-stop stick gestures, Sensor check commands sys/imu/flow/pw, Espressif web flasher (full.bin at 0x0) (+10 more)

### Community 70 - "Chapter 11: Horizontal hold and drift limits"
Cohesion: 0.12
Nodes (23): Chapter 7: Sensors, units and reliability, Baro offset alignment to range z_CG, Barometric relative height h = -(R·T/g)·ln(P/P0), MPU6050 scale (65.5 LSB/dps, 8192 LSB/g) and six-face calibration, MicoAir Micolink decoder documentation, Micolink 0x51 frame parser (27-byte frame, sum8), Range and flow quality gates, Chapter 11: Horizontal hold and drift limits (+15 more)

### Community 71 - "PARAMETERS.md"
Cohesion: 0.33
Nodes (4): Bắt đầu từ đâu, DRONEV3, Lưu ý, Thư mục

### Community 72 - "3. Những lần sau: nạp drone qua WiFi"
Cohesion: 0.40
Nodes (5): 3.1. Điều kiện, 3.2. Các bước, 3.3. Lần đầu nạp OTA trên Windows: tường lửa, 3.4. Nạp OTA không cần Arduino IDE, 3. Những lần sau: nạp drone qua WiFi

### Community 74 - "log.ino"
Cohesion: 0.16
Nodes (15): copyLogDataBytes(), logData(), logDataSizeBytes(), LogEntry, name, value, prepareLogData(), printLogData() (+7 more)

### Community 75 - "v2/tools/pcbgen.py"
Cohesion: 0.20
Nodes (5): _ccw(), net_color(), render(), segs_intersect(), width_check()

### Community 76 - "Mạch drone ESP32-S3 v4: 1 lớp, 80 x 80 mm"
Cohesion: 0.18
Nodes (11): Chân đổi so với v3, Chưa kiểm chứng, Kiểm tra trước khi cấp nguồn, Kích thước, lỗ vít và hướng drone, Làm mạch bằng ủi mực, Module hạ áp MP1584EN, Mạch drone ESP32-S3 v4: 1 lớp, 80 x 80 mm, OLED cắm xoay 180 độ (+3 more)

### Community 77 - "Micolink parser states"
Cohesion: 0.22
Nodes (9): State, CHECKSUM, DEV, HEAD, LEN, MSG, PAYLOAD, SEQ (+1 more)

### Community 78 - "Chapter 5: Assembly, wiring and bench checks"
Cohesion: 0.22
Nodes (11): Chapter 5: Assembly, wiring and bench checks, Battery voltage divider on GPIO34 ADC1, BOM identification table, Conditional power diagram VBAT → PDB/ESC, buck/BEC 5 V, 3V3 regulator, LEDC duty formula duty = round(pulse·2^bits·freq/1e6), Chapter 12: Build, log reading and acceptance, Tuning workbench CSV kinds: height, thrust, xy, Measurement and acceptance forms (+3 more)

### Community 79 - "Lab reinforcement learning"
Cohesion: 0.33
Nodes (8): 06 Reinforcement learning, Randomized thrust gain, mass, inertia, voltage and response time, Geometric PD base controller, simulation/course/hover_lab.py CPU PPO exercise, Isaac Sim native_isaac.py demonstration, PPO residual policy (35-dim observation, +/-4 m/s2 output), Steps toward a real-aircraft policy, URDF/USD rigid-body model with four rotor joints

### Community 80 - "Mạch carrier 1 lớp cho drone ESP32-S3"
Cohesion: 0.14
Nodes (14): Bảng rào (header), Chưa kiểm chứng, Kiểm tra trước khi cấp nguồn, Lưu ý cơ khí, Lắp ráp, Mạch carrier 1 lớp cho drone ESP32-S3, Mở trong Altium Designer 21, Rào cái của ESP32-S3 được cắt thành đoạn (+6 more)

### Community 82 - "v4/tools/export.py"
Cohesion: 0.17
Nodes (14): _designrules_xml(), eagle_brd(), eagle_sch(), _f(), gerbers(), _is_smd(), _layers_xml(), _packages_xml() (+6 more)

### Community 84 - "pathlib"
Cohesion: 0.12
Nodes (4): box(), text(), find(), union()

### Community 85 - "Chapter 6: Tools, firmware and timing"
Cohesion: 0.21
Nodes (12): t_sample / t_receive / t_publish and sample age, Chapter 6: Tools, firmware and timing, Reproducible Arduino CLI toolchain, Consistent state snapshot (mutex / double buffer / sequence check), Firmware module data contracts, UART log byte budget (115200 → 11.52 kB/s), Proposed loop rate schedule (IMU 1 kHz, rate 250 Hz, outer 50 Hz), Navigation reorder queue with 10 ms watermark (+4 more)

### Community 89 - "Mạch drone ESP32-S3 v3: 2 lớp, 80 x 80 mm"
Cohesion: 0.11
Nodes (15): Bảng đấu nối, Bố cục và hướng drone, Chưa kiểm chứng, Kiểm tra trước khi cấp nguồn, Kích thước và lỗ vít, Lắp ráp, Lớp đồng, Mạch drone ESP32-S3 v3: 2 lớp, 80 x 80 mm (+7 more)

### Community 90 - "mavlink.ino"
Cohesion: 0.19
Nodes (23): claimMavlinkOffboardControl(), copyMavlinkParameterId(), handleMavlink(), mavlinkAccelMg(), mavlinkBaseMode(), mavlinkStandardModeFor(), mavlinkTargetsThisAutopilot(), processMavlink() (+15 more)

### Community 93 - "v2/tools/export.py"
Cohesion: 0.32
Nodes (10): _designrules_xml(), eagle_brd(), eagle_sch(), _f(), _is_smd(), _layers_xml(), _packages_xml(), _pin_name() (+2 more)

### Community 94 - "CommandCode"
Cohesion: 0.20
Nodes (10): CommandCode, CMD_ARM, CMD_DISARM, CMD_HEARTBEAT, CMD_KILL, CMD_LAND, CMD_OLED_LIVE, CMD_OTA (+2 more)

### Community 95 - "v2/tools/layout.py"
Cohesion: 0.25
Nodes (4): build(), route(), silkscreen(), XI()

### Community 96 - "Manual Python requirements"
Cohesion: 0.50
Nodes (4): Manual tooling Python requirements, Markdown 3.11, Pillow 12.3.0, PyMuPDF 1.28.2

### Community 97 - "d_pt_seg"
Cohesion: 0.31
Nodes (7): angle_check(), _chamfer_pts(), chamfer_tracks(), end_r(), d_pt_seg(), _node_points(), _turn_deg()

### Community 98 - "Chapter 11: Horizontal hold and drift limits"
Cohesion: 0.29
Nodes (9): Chapter 1: Understanding the task, Bottom clearance setpoint range 0.80-1.00 m (0.90 m integration), Observability of absolute position and yaw, Attitude hold vs altitude hold vs position hold, Position drift from velocity bias e_p ≈ b_v·t, Drift bound diagnostic sigma_p² and B_p, Local hold duration from drift budget, Acceptance criteria: height RMS ≤0.05 m, p95 ≤0.10 m; XY radius RMS ≤0.10 m, p95 ≤0.20 m (+1 more)

### Community 100 - "ControlPacket"
Cohesion: 0.22
Nodes (9): ControlPacket, command, crc, hoverUs, magic, reserved, sequence, targetCm (+1 more)

### Community 101 - "altitudeHoverFeedForward"
Cohesion: 0.33
Nodes (8): altitudeHoverFeedForward(), altitudeHoverFeedForwardTarget(), altitudeVoltageCompensationEnabled(), getHoldAltitude(), updateAltitudeHoldControl(), updateAltitudeHoverFeedForward(), autoAltitudeActive(), autoLandingFlareCutActive()

### Community 102 - "Lịch sử bay thử, lỗi và các lần sửa"
Cohesion: 0.33
Nodes (5): 1. Năm lần bay thử, 2. Danh sách vấn đề F-01 đến F-12, 3. Kết quả audit A01 đến A12, 4. Nhật ký cấu hình, Lịch sử bay thử, lỗi và các lần sửa

### Community 103 - "sys"
Cohesion: 0.15
Nodes (4): netlist_csv(), main(), netlist_csv(), main()

### Community 104 - "loop_watchdog.ino"
Cohesion: 0.22
Nodes (4): armControlLoopWatchdog(), completeControlLoopWatchdog(), disarmControlLoopWatchdog(), setupControlLoopWatchdog()

### Community 106 - "10_13_make_figures.py"
Cohesion: 0.43
Nodes (4): box(), label(), plot(), save()

### Community 107 - "updateAutoFlightControl"
Cohesion: 0.20
Nodes (19): Flight-controller architecture: estimate, target, motors, beginAutomaticLanding(), beginAutomaticTakeoff(), cancelAutomaticFlight(), completeAutomaticLanding(), handOverAssistedTakeoff(), startAutomaticLanding(), startAutomaticTakeoff() (+11 more)

### Community 108 - "updatePositionControlSplit"
Cohesion: 0.57
Nodes (6): pilotControlFresh(), clearHorizontalHoldState(), limitHorizontalSpeedCommand(), resetHorizontalHoldTracking(), updateBoundedPositionFallback(), updatePositionControlSplit()

### Community 109 - "MavlinkFlightModeInfo"
Cohesion: 0.40
Nodes (5): MavlinkFlightModeInfo, customMode, name, properties, standardMode

### Community 110 - "RxMessage"
Cohesion: 0.67
Nodes (3): RxMessage, data, len

### Community 111 - "motors.ino"
Cohesion: 0.48
Nodes (6): getDutyCycle(), motorPwmHealthy(), sendMotors(), setupMotors(), stopMotors(), testMotor()

### Community 112 - "render"
Cohesion: 0.40
Nodes (3): net_color(), _poly_patches(), render()

### Community 116 - "PerformanceStage"
Cohesion: 0.22
Nodes (9): PerformanceStage, PERF_CLI, PERF_CONTROL, PERF_ESTIMATE, PERF_HOUSEKEEPING, PERF_IMU, PERF_INPUTS, PERF_MAVLINK (+1 more)

### Community 117 - "drc"
Cohesion: 0.27
Nodes (8): angle_check(), copper_items(), d_pt_seg(), d_seg_seg(), drc(), dist(), find(), union()

### Community 121 - "Pad"
Cohesion: 0.25
Nodes (3): header(), Pad, Part

### Community 123 - "_chamfer_pts"
Cohesion: 0.33
Nodes (3): _chamfer_pts(), chamfer_tracks(), _turn_deg()

### Community 126 - "GyroCalibrationState"
Cohesion: 0.50
Nodes (4): GyroCalibrationState, GYRO_CAL_COLLECTING, GYRO_CAL_COMPLETE, GYRO_CAL_WAITING

## Ambiguous Edges - Review These
- `Unlabelled ordering 4-2-1-3` → `ESC motor pins M1 FL GPIO26, M2 FR GPIO13, M3 BR GPIO14, M4 BL GPIO27`  [AMBIGUOUS]
  main/esc.txt · relation: conceptually_related_to

## Knowledge Gaps
- **415 isolated node(s):** `FS_DISARMED`, `FS_ARMED_IDLE`, `FS_TAKEOFF`, `FS_ALT_HOLD`, `FS_LANDING` (+410 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 788 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `` connect `Odometry, ESC driver, ESP-NOW tasks` to `drone_espnow_final.ino`, `Altitude estimator internals`, `MTF range and flow acceptance`, `controlTick`, `Takeoff/landing phase control`, `sender_1m.ino`, `wifi.ino`, `loop_watchdog.ino`, `MTF01P Micolink parser`, `mpuEnableDrdy`, `controlTick`, `cascaded_compute`, `Manual log selfcheck examples`, `runFlightControl`, `Requirements and technical review manual v1.1`, `beginBmp388`, `Kiến trúc flight controller`, `Chapter 6: Tools, firmware and timing`?**
  _High betweenness centrality (0.348) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `TelemPacket` (e.g. with `11. Telemetry và log` and `4. Khi nào vẫn phải dùng cáp USB`) actually correct?**
  _`TelemPacket` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `FS_DISARMED`, `FS_ARMED_IDLE`, `FS_TAKEOFF` to the rest of the system?**
  _415 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `drone_espnow_final.ino` be split into smaller, more focused modules?**
  _Cohesion score 0.05671466353217749 - nodes in this community are weakly interconnected._
- **Why does `Unified design v1.0 (frozen)` connect `Unified design v1.0` to `Manual hardware selection`, `Chapter 11: Horizontal hold and drift limits`, `Chapter 11: Horizontal hold and drift limits`, `Manual reviews and releases`, `Drone audit: evidence and diagnosis`, `Design cross-review (Survey B)`, `Fritzing wiring nets`, `Chapter 5: Assembly, wiring and bench checks`, `Chapter 2: Forces, frames and motion`, `Requirements and technical review manual v1.1`, `Chapter 3: Feedback, PID and command limits`, `Tuning Lab independent simulation review`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Should `Telemetry packet v5 fields` be split into smaller, more focused modules?**
  _Cohesion score 0.024390243902439025 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Unlabelled ordering 4-2-1-3` and `ESC motor pins M1 FL GPIO26, M2 FR GPIO13, M3 BR GPIO14, M4 BL GPIO27`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._