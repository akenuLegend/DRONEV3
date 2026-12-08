# Bảng tham số, cấu hình `0xA41F1220`

File này do `tools/gen_params.py` sinh từ phần cấu hình của
`drone_alt_hold_1m.ino`. Không sửa bằng tay. Sau khi đổi hằng số trong code,
chạy lại `python tools/gen_params.py` và đổi `FLIGHT_CONFIG_SIGNATURE`.

Đơn vị suy ra từ hậu tố tên (`_US` là micro giây PWM, `_MPS` là m/s, `_S` là
giây). Cột ghi chú chép nguyên comment trong code. Ý nghĩa và cách các tham số
phối hợp nằm trong [ARCHITECTURE.md](ARCHITECTURE.md).

## Tính năng

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ENABLE_OLED` | `1` |  | SSD1306 128x64 dung chung bus AUX voi BMP388 |

## Chân ESC (X-frame)

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ESC_PIN_M1` | `11` |  |  |
| `ESC_PIN_M2` | `13` |  |  |
| `ESC_PIN_M3` | `14` |  |  |
| `ESC_PIN_M4` | `12` |  |  |
| `ESC_CH_M1` | `0` |  |  |
| `ESC_CH_M2` | `1` |  |  |
| `ESC_CH_M3` | `2` |  |  |
| `ESC_CH_M4` | `3` |  |  |
| `ESC_PWM_HZ` | `200` | Hz |  |
| `ESC_PWM_BITS` | `14` |  |  |
| `ESC_MIN_US` | `1000` | us |  |
| `ESC_MAX_US` | `2000` | us |  |

## I2C

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `MPU_SDA` | `40` |  |  |
| `MPU_SCL` | `41` |  |  |
| `MPU_FREQ` | `400000` |  |  |
| `MPU_ADDR` | `0x68` |  |  |
| `IMU_DRDY_ENABLE` | `1` |  |  |
| `MPU_INT_PIN` | `39` |  |  |
| `IMU_DRDY_TIMEOUT_MS` | `3` | ms |  |

## Cảm biến độ cao, UART và task

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `AUX_SDA` | `2` |  |  |
| `AUX_SCL` | `1` |  |  |
| `AUX_FREQ` | `400000` |  |  |
| `MTF_RX_PIN` | `21` |  | ESP32 nhan, noi chan TX cua MTF01P |
| `MTF_TX_PIN` | `47` |  | ESP32 phat, noi chan RX cua MTF01P |
| `MTF_BAUD` | `115200` |  |  |
| `MTF_RX_BUFFER` | `1024` |  |  |
| `BMP_POLL_MS` | `10` | ms |  |
| `ALT_TASK_CORE` | `0` |  |  |
| `ALT_TASK_PRIO` | `2` |  |  |
| `ALT_TASK_STACK` | `6144` |  |  |
| `AUX_MUTEX_WAIT_MS` | `2` | ms |  |
| `OLED_SDA` | `AUX_SDA` |  |  |
| `OLED_SCL` | `AUX_SCL` |  |  |
| `OLED_ADDR` | `0x3C` |  |  |
| `OLED_ROTATION` | `2` |  | 2 = 180 do, cho mach v4; 0 cho mach v2/v3 |
| `OLED_TASK_CORE` | `0` |  |  |
| `OLED_TASK_STACK` | `4096` |  |  |
| `OLED_TASK_PRIO` | `1` |  |  |
| `OLED_MS` | `250` | ms |  |
| `SERIAL_TX_BUFFER` | `2048` |  |  |

## ESP-NOW

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `WIFI_CHANNEL` | `1` |  |  |
| `ONLY_FROM_PEER` | `1` |  |  |
| `ESPNOW_TASK_PRIO` | `(configMAX_PRIORITIES - 1)` |  |  |
| `ESPNOW_TASK_CORE` | `0` |  |  |
| `ESPNOW_TASK_STACK` | `3072` |  |  |
| `ESPNOW_QUEUE_LEN` | `4` |  |  |
| `ESPNOW_MSG_MAX` | `24` |  |  |
| `LINK_TIMEOUT_MS` | `3000` | ms |  |

## OTA, nạp firmware qua WiFi

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `OTA_WINDOW_MS` | `300000` | ms | khong nap trong 5 phut thi khoi dong lai |
| `OTA_TASK_CORE` | `0` |  |  |
| `OTA_TASK_PRIO` | `1` |  |  |
| `OTA_TASK_STACK` | `6144` |  |  |
| `DRONE_FIXED_MAC` | `1` |  |  |

## Telemetry về sender

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `TELEM_ENABLE` | `1` |  |  |
| `TELEM_HZ` | `10` | Hz |  |
| `TELEM_TASK_PRIO` | `1` |  |  |
| `TELEM_TASK_CORE` | `0` |  |  |
| `TELEM_TASK_STACK` | `3072` |  |  |
| `TELEM_MAGIC` | `0xD1` |  |  |
| `TELEM_VER` | `7` |  |  |
| `TELEM_SERIAL` | `0` |  |  |
| `FLIGHT_CONFIG_SIGNATURE` | `0xA41F1220` |  |  |

## Nhịp vòng lặp

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `CONTROL_HZ` | `250` | Hz |  |
| `IMU_OVERSAMPLE` | `4` |  |  |
| `SAMPLE_HZ` | `CONTROL_HZ * IMU_OVERSAMPLE` | Hz |  |
| `SAMPLE_US` | `1000000 / SAMPLE_HZ` | us |  |
| `SERIAL_US` | `100000` | us |  |
| `TELEM_US` | `1000000 / TELEM_HZ` | us |  |

## Ga và hover

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `IDLE_THROTTLE` | `1000` |  |  |
| `HOVER_DEFAULT` | `1495` |  |  |
| `MOTOR_MIN_US` | `1050` | us |  |
| `HOVER_MIN_ALLOWED` | `1050` |  |  |
| `HOVER_MAX_ALLOWED` | `1750` |  |  |
| `THROTTLE_BAND_PCT` | `0.25` | tỉ lệ 0..1 |  |
| `THROTTLE_BAND_MIN` | `60` |  |  |
| `THROTTLE_BAND_MAX` | `350` |  |  |
| `HOVER_SLEW_US_PER_S` | `100` | us/s |  |

## ARM và an toàn

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ARM_MAX_ANGLE` | `25` |  |  |
| `ARM_MAX_RATE` | `15` |  |  |
| `ARM_CONFIRM_S` | `2` | s |  |
| `SPOOL_UP_S` | `0.4` | s |  |
| `TRIP_RAMP_S` | `1.5` | s |  |
| `LEVEL_OFFSET_MAX` | `10` |  |  |
| `SENSOR_FAIL_LIMIT` | `(int)(SAMPLE_HZ / 20)` |  |  |
| `CONTROL_WDT_TIMEOUT_MS` | `100` | ms |  |

## Cất cánh, giữ độ cao, hạ cánh

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `MTF_SENSOR_TO_DRONE_BOTTOM_M` | `0.12` | m |  |
| `ALT_TARGET_M` | `0.5` | m |  |
| `ALT_SETPOINT_SLEW_MPS` | `0.15` | m/s |  |
| `TAKEOFF_GROUND_TRANSITION_US` | `1380` | us |  |
| `TAKEOFF_SPOOL_RAMP_US_PER_S` | `200` | us/s |  |
| `TAKEOFF_RAMP_US_PER_S` | `50` | us/s |  |
| `TAKEOFF_LIFTOFF_M` | `0.06` | m |  |
| `TAKEOFF_LIFTOFF_VZ_MPS` | `0.1` | m/s |  |
| `TAKEOFF_LIFTOFF_CONFIRM_S` | `0.15` | s |  |
| `TAKEOFF_CLEARANCE_ARM_M` | `0.25` | m |  |
| `TAKEOFF_FALL_ALT_M` | `0.12` | m |  |
| `TAKEOFF_FALL_VZ_MPS` | `-0.08` | m/s |  |
| `TAKEOFF_FALL_CONFIRM_S` | `0.2` | s |  |
| `TAKEOFF_SUPPORT_ALT_M` | `0.3` | m |  |
| `TAKEOFF_SUPPORT_TIME_S` | `1.5` | s |  |
| `TAKEOFF_SUPPORT_MARGIN_US` | `5` | us |  |
| `TAKEOFF_BREAKAWAY_US` | `30` | us |  |
| `TAKEOFF_RAMP_HOLD_VZ_MPS` | `0.15` | m/s |  |
| `TAKEOFF_GROUND_MAX_TILT_DEG` | `8` | deg |  |
| `TAKEOFF_GROUND_ABORT_ANGLE_DEG` | `12` | deg |  |
| `TAKEOFF_GROUND_ABORT_RATE_DPS` | `45` | deg/s |  |
| `TAKEOFF_GROUND_ABORT_CONFIRM_S` | `0.1` | s |  |
| `TAKEOFF_LEVEL_SLEW_DEG_PER_S` | `3` | deg/s |  |
| `TAKEOFF_GROUND_MOTOR_DELTA_US` | `50` | us |  |
| `TAKEOFF_GROUND_YAW_MAX_US` | `40` | us |  |
| `TAKEOFF_ATTITUDE_TRANSFER_S` | `0.3` | s |  |
| `ALT_LAND_SLEW_MPS` | `0.08` | m/s |  |
| `ALT_LAND_NEAR_SLEW_MPS` | `0.04` | m/s |  |
| `ALT_LAND_NEAR_MAX_DOWN_MPS` | `0.06` | m/s |  |
| `LAND_NEAR_GROUND_M` | `0.4` | m |  |
| `ALT_THROTTLE_UP_US_PER_S` | `600` | us/s | 350 -> 600 (0xA41F1212) |
| `ALT_THROTTLE_DOWN_US_PER_S` | `600` | us/s |  |
| `LAND_THROTTLE_UP_US_PER_S` | `250` | us/s |  |
| `LAND_FALL_ARREST_UP_US_PER_S` | `250` | us/s |  |
| `LAND_FALL_ARREST_VZ_MPS` | `-0.18` | m/s |  |
| `LAND_FALL_ARREST_MIN_ALT_M` | `0.05` | m |  |
| `LAND_THROTTLE_DOWN_US_PER_S` | `250` | us/s |  |
| `LAND_NEAR_THROTTLE_DOWN_US_PER_S` | `180` | us/s |  |
| `LAND_THROTTLE_HEADROOM_US` | `50` | us |  |
| `LAND_NEAR_THROTTLE_HEADROOM_US` | `20` | us |  |
| `LAND_THROTTLE_MAX_US` | `1530` | us |  |
| `BLIND_THROTTLE_DOWN_US_PER_S` | `25` | us/s |  |
| `ALT_POS_KP` | `0.7` |  | 1.30 -> 0.70 (0xA41F1220) |
| `ALT_POS_DEADBAND_M` | `0.015` | m |  |
| `ALT_VEL_DEADBAND_MPS` | `0.025` | m/s |  |
| `ALT_VEL_MAX_UP_MPS` | `0.3` | m/s | 0.22 -> 0.30 (0xA41F1212) |
| `ALT_VEL_MAX_DOWN_MPS` | `0.1` | m/s | Giam lai tu 0.25 de tranh lao xuong qua nhanh |
| `ALT_VEL_ACCEL_UP_MPS2` | `0.6` | m/s² | 0.30 -> 0.60 (0xA41F1212) |
| `ALT_VEL_ACCEL_DOWN_MPS2` | `0.6` | m/s² |  |
| `ALT_VEL_KP_US_PER_MPS` | `70` | us/(m/s) | 100 -> 70 (0xA41F1220) |
| `ALT_VEL_KI_US_PER_M` | `40` | us/m | 80 -> 40 (0xA41F1220) |
| `ALT_I_LIMIT_US` | `120` | us | Tang 50->120 cho I-term du vung hoat dong |
| `ALT_CORRECTION_UP_US` | `100` | us | Tang 70->100 de keo drone len dut khoat |
| `ALT_CORRECTION_DOWN_US` | `60` | us |  |
| `TAKEOFF_I_MAX_VERR_MPS` | `0.15` | m/s |  |
| `TOUCHDOWN_START_BELOW_HOVER_US` | `40` | us |  |
| `ALT_HOLD_TOLERANCE_M` | `0.08` | m |  |
| `ALT_MAX_M` | `1` | m |  |
| `ALT_LANDED_M` | `0.1` | m |  |
| `ALT_LANDED_VZ_MPS` | `0.25` | m/s |  |
| `ALT_LANDED_CONFIRM_S` | `0.4` | s |  |
| `LAND_TOUCHDOWN_DOWN_US_PER_S` | `250` | us/s |  |
| `LAND_TOUCHDOWN_TIMEOUT_S` | `2` | s |  |
| `LAND_MOTOR_RAMP_S` | `1` | s |  |
| `TAKEOFF_NO_RISE_S` | `4` | s |  |
| `TAKEOFF_TIMEOUT_S` | `20` | s |  |
| `MAX_FLIGHT_S` | `60` | s |  |
| `LAND_TIMEOUT_S` | `24` | s |  |
| `ARMED_IDLE_TIMEOUT_MS` | `15000` | ms |  |
| `RANGE_FRESH_MS` | `250` | ms |  |
| `RANGE_FAILSAFE_MS` | `800` | ms |  |
| `BARO_FRESH_MS` | `250` | ms |  |
| `ALT_COAST_MS` | `600` | ms |  |
| `BLIND_LAND_MS` | `8000` | ms |  |
| `ALTITUDE_SNAPSHOT_STALE_MS` | `100` | ms |  |

## Hợp nhất MTF01P và BMP388

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ALT_SOURCE_NONE` | `0` |  |  |
| `ALT_SOURCE_MTF` | `1` |  |  |
| `ALT_SOURCE_BARO` | `2` |  |  |
| `ALT_SOURCE_FUSED` | `3` |  |  |
| `ALT_SOURCE_COAST` | `4` |  |  |
| `RANGE_VELOCITY_SAMPLES` | `7` |  |  |
| `RANGE_FILTER_TAU_S` | `0.06` | s |  |
| `RANGE_MIN_STRENGTH` | `60` |  |  |
| `RANGE_VELOCITY_TAU_S` | `0.1` | s |  |
| `FUSION_BARO_HEIGHT_WEIGHT` | `0.1` |  |  |
| `FUSION_BARO_VEL_WEIGHT` | `0.05` |  |  |
| `FUSION_HEIGHT_TAU_MTF_S` | `0.08` | s |  |
| `FUSION_HEIGHT_TAU_BARO_S` | `0.45` | s |  |
| `FUSION_VELOCITY_TAU_S` | `0.08` | s |  |
| `BARO_ALIGN_TAU_S` | `8` | s |  |
| `BARO_INNOVATION_GATE_M` | `0.45` | m |  |

## Giữ vị trí ngang bằng optical flow

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `FLOW_SWAP_XY` | `1` |  |  |
| `FLOW_X_SIGN` | `+1` |  |  |
| `FLOW_Y_SIGN` | `-1` |  |  |
| `FLOW_GOOD_STATUS` | `0x01` |  |  |
| `FLOW_MIN_QUALITY` | `40` |  |  |
| `FLOW_KEEP_QUALITY` | `30` |  |  |
| `FLOW_MIN_HEIGHT_MM` | `50` | mm |  |
| `FLOW_FRESH_MS` | `250` | ms |  |
| `FLOW_FILTER_TAU_S` | `0.08` | s |  |
| `FLOW_REFERENCE_HEIGHT_M` | `1` | m |  |
| `FLOW_CM_S_TO_M_S` | `0.01` | s |  |
| `FLOW_DEADBAND_MPS` | `0.01` | m/s |  |
| `FLOW_ZERO_SIGMA_MULTIPLIER` | `2` |  |  |
| `FLOW_MAX_DEADBAND_MPS` | `0.04` | m/s |  |
| `FLOW_MAX_SPEED_MPS` | `3` | m/s |  |
| `FLOW_BIAS_TRACK_ENABLE` | `1` |  |  |
| `FLOW_BIAS_TRACK_TAU_S` | `3` | s |  |
| `FLOW_BIAS_TRACK_MAX_ALT_M` | `0.03` | m |  |

## Trang OLED thu dau flow (TEST_PLAN B2 buoc 4)

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `FLOW_TEST_LIFT_ALT_M` | `0.15` | m |  |
| `FLOW_TEST_RESET_ALT_M` | `0.06` | m |  |
| `FLOW_TEST_SHOW_MIN_M` | `0.05` | m | nho hon: chua ket luan chieu |

## Thu motor bang tay (motor KHONG quay)

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `MOTOR_PREVIEW_LOCK_S` | `1` | s |  |
| `MOTOR_PREVIEW_STILL_MPS` | `0.08` | m/s | /v flow/, /vz/ duoi muc nay la yen |
| `MOTOR_PREVIEW_STILL_DPS` | `15` | deg/s | rate pitch/roll/yaw duoi muc nay la yen |

## Bù quay cho optical flow

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `FLOW_GYRO_GAIN_FWD` | `1` |  | ghep pitchRate -> forward |
| `FLOW_GYRO_GAIN_RIGHT` | `-1` |  | ghep rollRate  -> right |
| `FLOW_SENSOR_FORWARD_M` | `0.06` | m |  |
| `FLOW_TILT_COS_MIN` | `0.866` |  |  |
| `FLOW_GYRO_DELAY_MS` | `40` | ms | tre flow so voi gyro |
| `FLOW_CAL_ENABLE` | `1` |  |  |
| `FLOW_CAL_MIN_RATE_DPS` | `15` | deg/s | chi lay mau khi co kich thich |
| `FLOW_CAL_REPORT_MS` | `3000` | ms |  |
| `FLOW_CAL_MIN_SAMPLES` | `60` |  |  |
| `MTF_UART_RECOVERY_MS` | `1000` | ms |  |
| `GYRO_ONLINE_BIAS_MAX_DPS` | `3` | deg/s |  |

## Bù trôi yaw

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `YAW_DRIFT_COMP_ENABLE` | `1` |  |  |
| `YAW_DRIFT_TAU_S` | `10` | s | cua so trung binh |
| `YAW_DRIFT_MIN_S` | `5` | s | can it nhat chung nay giay dung yen |
| `YAW_DRIFT_MAX_DPS` | `0.5` | deg/s | kep do troi bu |
| `YAW_DRIFT_STILL_DPS` | `2` | deg/s | nguong coi la dung yen |
| `POS_HOLD_FLOW_CONFIRM_S` | `0.1` | s |  |
| `POS_HOLD_KP_PER_S` | `0.8` | 1/s |  |
| `POS_HOLD_MAX_VEL_MPS` | `0.35` | m/s |  |
| `POS_HOLD_VEL_KP_DEG_PER_MPS` | `8` | deg/(m/s) |  |
| `POS_HOLD_VEL_KI_DEG_PER_M` | `4` | deg/m |  |
| `POS_HOLD_I_LIMIT_DEG` | `8` | deg |  |
| `POS_HOLD_MAX_TILT_DEG` | `12` | deg |  |
| `POS_HOLD_TILT_SLEW_DEG_PER_S` | `30` | deg/s |  |
| `POS_HOLD_MIN_ALT_M` | `0.12` | m |  |
| `POS_HOLD_ESTIMATE_LIMIT_M` | `2` | m |  |
| `POS_HOLD_ABORT_RADIUS_M` | `1.2` | m |  |
| `POS_HOLD_ABORT_SPEED_MPS` | `0.7` | m/s |  |
| `POS_HOLD_ABORT_CONFIRM_S` | `0.25` | s |  |
| `POS_HOLD_PITCH_SIGN` | `-1` |  |  |

## Hoc lech goc MPU bang flow (so sanh gia toc)

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ATT_TRIM_LEARN_ENABLE` | `0` |  |  |
| `ATT_TRIM_OBS_L1_PER_S` | `2.3` | 1/s | keo van toc du doan ve flow |
| `ATT_TRIM_OBS_L2_DEG_PER_M` | `12` | deg/m | toc do hoc lech, wn ~1.4 rad/s |
| `ATT_TRIM_MAX_DEG` | `8` | deg |  |
| `ATT_TRIM_LEARN_MAX_SPEED_MPS` | `0.6` | m/s | nhanh hon: luc can khong con nho |
| `ATT_TRIM_LEARN_MAX_RATE_DPS` | `30` | deg/s | bu quay flow kem khi xoay nhanh |
| `ATT_TRIM_INNOVATION_GATE_MPS` | `0.5` | m/s | giat day/nhieu flow: dong bo lai |
| `GRAVITY_MPS2` | `9.80665` | m/s² |  |
| `ATT_TRIM_SETPOINT_LIMIT_DEG` | `12` | deg |  |
| `POS_HOLD_ROLL_SIGN` | `+1` |  |  |

## Goc nghieng co flow ho tro (uoc luong)

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `FLOW_AIDED_ATT_ENABLE` | `1` |  |  |
| `FLOW_AID_DERIV_TAU_S` | `0.1` | s | loc dao ham van toc flow |
| `FLOW_AID_MATCH_TAU_S` | `0.12` | s | moi tang loc accel/goc uoc luong |
| `FLOW_AID_GAIN_PER_S` | `1.5` | 1/s | tau ~0.7 s |
| `FLOW_AID_ERR_LIMIT_DEG` | `10` | deg |  |
| `FLOW_AID_MAX_ACCEL_MPS2` | `5` | m/s² | lon hon: bo qua mau (flow nhay) |
| `FLOW_AID_MAX_RATE_DPS` | `120` | deg/s |  |
| `FLOW_AID_FAULT_ERR_DEG` | `8` | deg |  |
| `FLOW_AID_FAULT_S` | `0.6` | s |  |
| `FLOW_AID_FAULT_ARM_S` | `0.8` | s |  |
| `SAFE_ANGLE_ERR` | `45` |  |  |
| `SAFE_ANGLE_HOLD_S` | `0.25` | s |  |
| `ARM_VIB_MAX` | `0.35` |  | g, bien do dinh moi truc |
| `ARM_CLIP_MAX` | `0` |  | so mau bao hoa cho phep |

## Hướng lắp MPU6050 (1 = +Y chip về mũi)

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `MPU_MOUNT_Y_FORWARD` | `1` |  |  |

## Dấu mixer

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `MIX_PITCH_SIGN` | `+1` |  |  |
| `MIX_ROLL_SIGN` | `+1` |  |  |
| `MIX_YAW_SIGN` | `+1` |  |  |

## Bù trọng tâm và trim

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `TRIM_M1` | `0` |  |  |
| `TRIM_M2` | `0` |  |  |
| `TRIM_M3` | `0` |  |  |
| `TRIM_M4` | `0` |  |  |
| `CG_PITCH_COMP_US_AT_HOVER` | `0` |  |  |
| `CG_ROLL_COMP_US_AT_HOVER` | `0` |  |  |
| `CG_COMP_MAX_US` | `30` | us |  |
| `YAW_TORQUE_COMP_US_AT_HOVER` | `75` |  |  |
| `YAW_TORQUE_COMP_MAX_US` | `100` | us |  |
| `PITCH_TRIM_DEG` | `0` | deg |  |
| `ROLL_TRIM_DEG` | `0` | deg |  |
| `TRIM_DEG_MAX` | `5` |  |  |

## Bộ lọc

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `GYRO_LPF_HZ` | `30` | Hz |  |
| `GYRO_YAW_LPF_HZ` | `30` | Hz |  |
| `DTERM_LPF_HZ` | `25` | Hz |  |
| `ACC_LPF_HZ` | `20` | Hz |  |
| `SETPOINT_LPF_HZ` | `20` | Hz | loc setpoint truoc khi lay sai so |
| `MADGWICK_BETA` | `0.1` |  |  |
| `MADGWICK_ZETA` | `0.05` |  |  |

## Độ tin cậy accel

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ACC_DEV_FULL` | `0.06` |  |  |
| `ACC_DEV_ZERO` | `0.25` |  |  |
| `CLIP_LSB` | `32000` |  |  |

## PID

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ATT_US_PER_DEG` | `5` | us/deg |  |
| `PITCH_RATE_KP` | `1.5` |  |  |
| `PITCH_RATE_KI` | `1.2` |  |  |
| `PITCH_RATE_KD` | `0.04` |  |  |
| `PITCH_ANGLE_KP` | `ATT_US_PER_DEG / PITCH_RATE_KP` |  |  |
| `ROLL_RATE_KP` | `1.5` |  |  |
| `ROLL_RATE_KI` | `1.2` |  |  |
| `ROLL_RATE_KD` | `0.04` |  |  |
| `ROLL_ANGLE_KP` | `ATT_US_PER_DEG / ROLL_RATE_KP` |  |  |
| `YAW_RATE_KP` | `2.5` |  |  |
| `YAW_RATE_KI` | `2` |  |  |
| `YAW_RATE_KD` | `0.015` |  |  |
| `YAW_ANGLE_KP` | `0.6` |  |  |
| `MAX_RATE` | `200` |  |  |
| `MAX_YAW_RATE` | `160` |  |  |
| `ANGLE_ACCEL_MAX` | `200` |  |  |
| `RATE_OUT_LIMIT` | `120` |  |  |
| `YAW_RATE_OUT_LIMIT` | `110` |  |  |
| `RATE_I_LIMIT_PR` | `60` |  |  |
| `RATE_I_LIMIT_YAW` | `90` |  |  |
| `ITERM_RELAX_DEG` | `7` | deg |  |
| `ITERM_RELAX_RATE` | `ITERM_RELAX_DEG * PITCH_ANGLE_KP` |  |  |
| `BIAS_LEARN_MAX_RATE` | `30` |  |  |
| `ANGLE_DEADBAND` | `0.2` |  |  |

## Mixer: sàn thẩm quyền yaw

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `YAW_HEADROOM_PCT` | `0.2` | tỉ lệ 0..1 |  |

## Bù ga theo góc nghiêng

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `ANGLE_BOOST_ON` | `1` |  |  |
| `ANGLE_BOOST_COS_MIN` | `0.5` |  | tran boost = 1/0.5 = 2x |

## Hiệu chuẩn gyro

| Tên | Giá trị | Đơn vị | Ghi chú trong code |
|---|---|---|---|
| `CAL_BATCH` | `100` |  | mau moi lo |
| `CAL_MAX_BATCH` | `40` |  | toi da ~12s |
| `CAL_CONVERGE_DPS` | `0.15` | deg/s | hai lo lien tiep phai khop trong nguong nay |
| `CAL_ACC_MOVE_G` | `0.02` | g | accel doi hon muc nay -> bo lo |

Tổng cộng 312 tham số.
