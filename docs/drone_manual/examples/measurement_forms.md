# Phiếu đo và nghiệm thu — để trống cho phần cứng thật

Mỗi phiếu gắn với hardware/build/calibration/config ID. Không chép số minh họa vào ô đo. `PASS` phải có measurement/log/source; chưa đo ghi `CHƯA ĐO`.

## A. Nhận dạng, nguồn và cơ khí

| Mục | Giá trị đo/nhãn | Unit | Method/source | Uncertainty | PASS/FAIL |
|---|---|---|---|---|---|
| Board / revision / USB nguồn | | | | | |
| IMU ID / config / axes | | | | | |
| BMP ID / breakout / rail | | | | | |
| MTF variant / firmware / cable | | | | | |
| ESC / motor / cánh | | | | | |
| Pin chemistry / cell / full voltage | | V | | | |
| 5V / 3V3 min-max dưới load | | V | | | |
| Rail ripple / load step | | V / s | | | |
| Mass đầy đủ | | kg | | | |
| CG / motor coordinates | | m FLU | | | |
| r_sensor_B / r_bottom_B | | m FLU | | | |
| h_bottom_ground | | m | | | |
| Pulse stop / minrun / max / period | | µs / s | | | |
| Voltage monitor calibration / sag | | V | | | |

## B. Sensor và plant

| Run ID | Input/fixture | Noise / bias / scale | Latency / sample age | Residual / reference | Gate / action |
|---|---|---|---|---|---|
| | Stationary IMU/flow | | | | |
| | Six-face / axes ± | | | | |
| | Height / tilt ruler | | | | |
| | Translation + return | | | | |
| | Pure roll/pitch/yaw rotation | | | | |
| | Vertical motion | | | | |
| | Small collective / thrust stand | | | | |
| | PWM / stop / reset | | | | |

| Vbat | mass kg | c_hover µs | dT_total/dc N/µs | k_c µs/(m/s²) | Current A / thermal | Method/uncertainty |
|---|---|---|---|---|---|---|
| | | | | | | |

## C. Phiếu thay tham số và rollback

| Run/config trước | Giả thuyết | Duy nhất nhóm đổi + before/after/units | Log/video ID | Rise/overshoot/RMS | Sat/age/voltage/temp | Quyết định / rollback |
|---|---|---|---|---|---|---|
| | | | | | | |

## D. Nghiệm thu độc lập

Run ID: ______; date/time: ______; hardware/build/calibration/config IDs: ______.

Reference: ______; point/datum: ______; calibration/extrinsics: ______; synchronization method/error: ______.

Lighting/floor/wind: ______; battery start/end V: ______; mass/prop/mount: ______.

Window steady start/end s: ______; record/sample rate: ______; missing/gaps/drops: ______.

| Metric | Proposed criterion | Result | Reference uncertainty | PASS/FAIL |
|---|---|---|---|---|
| Height RMS | ≤0.05 m | | | |
| Height p95 absolute | ≤0.10 m | | | |
| XY RMS radius | ≤0.10 m | | | |
| XY p95 radius | ≤0.20 m | | | |
| Height overshoot / transient | Report separately | | | |
| Max XY radius / marked area | Must not leave tested area | | | |
| Drift stationary/return | Report cm/s or m/min | | | |
| Ages/WCET/deadline/PWM | Measured manifest bounds | | | |
| Mode/WHY/fault/stop | Required transitions/invariants | | | |

Stop reason/event: ______; PWM_at_stop all four confirmed: ______; observed mechanical spin-down: ______.

Failures and gate to return to: ______. Overall interpretation: ______. Multiple repeated runs attached: ______.

## E. Fault replay/bench

| Fault injected | Ground/airborne simulated state | Expected mode/WHY/severity | Actual event/time | Final pulses/stop | PASS/FAIL |
|---|---|---|---|---|---|
| Healthy flow + slow spool >2 s | | No false FLOW_LOST | | | |
| Link / flow / range / BMP loss | | | | | |
| Duplicate / gap / clock reset | | | | | |
| IMU age / nonfinite / deadline | | | | | |
| Queue full + valid KILL | | KILL slot bypass queue | | | |
| Touchdown latch | | Each output only decreases | | | |
| Reboot / brownout | | No auto ARM/spool | | | |
