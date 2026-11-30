# Tuning Lab — independent simulation review

Date: 2026-10-03. Reviewer: **gpt-6.1-sol / xhigh**. Scope: educational simulator under `tuning_lab/`, frozen DESIGN v1.0 and manual v1.1. This review does not validate a measured airframe, firmware timing, calibration or flight gains.

**Final verdict: PASS for the declared educational scope. No unresolved findings.** The active controller uses FLU signs, CG observer/bottom target geometry, timestamped range/flow, final-command inverse and multi-rate residual ownership correctly. KILL/TOUCHDOWN now mark local acceleration feedback inactive, and the chart leaves those intervals blank.

## Findings and disposition

| ID | Finding | Evidence / required disposition | Status |
|---|---|---|---|
| R01 | Known invalid flow frames remained healthy until cached velocity aged out. | Initial `flow-loss` at 8 s received an invalid frame at 8.016 s but still reported `flowDataOK=true` at 8.02/8.04 s. The final code records `latestFlowFrameOK`; data health now turns false immediately on that received frame, while elapsed loss duration remains separate. | Resolved; runtime checked |
| R02 | Bottom velocity slew reconstructed its previous value using the **current** rotational velocity. | CG velocity setpoint is not the state to slew for a bottom position loop. The code now keeps `vzBottomSp` separately, limits/slews it, then subtracts current `v_rot_bottom` to obtain `vz_CG_sp`. | Resolved; source checked |
| R03 | A fixed 0.55 µs tolerance could classify PWM quantization as authority loss at 50 Hz. | Without saturation/slew, `c=1595.5` can yield `c_eff=1594.848633` after 1 µs and LEDC quantization: residual magnitude 0.651367 µs. Final code uses `0.5 + 0.5*duty_quantum + epsilon`; the residual itself is retained. | Resolved; numeric boundary checked |
| R04 | Duty quantization originally happened after the inverse used for AW. | Root identified this before the independent review. The final code quantizes the bounded motor command, then recomputes effective commands/residuals before rate AW and velocity windows. PWM cadence/applied command delay remain separate from this command proxy. | Resolved; source and final-inverse runtime checked |
| R05 | Baro fallback originally reused stale range-observer velocity. | Root identified this before the independent review. The fallback now has its own CG alpha-beta observer updated on new baro samples; offset alignment remains limited to stable primary range and freezes during loss. | Resolved; source and range-loss trace checked |
| R06 | Scene geometry omitted rotated bottom offset and motor-to-CG offset. | Estimated CG height now derives from `hEst - (R_est*r_bottom)_z`; drawn motor positions subtract `cgX/cgY` like the plant. The velocity diagnostic now explicitly says CG. | Resolved; source checked |
| R07 | `azFeedback` was stale after the controller was bypassed. | The final rows expose `controllerActive=false` and `azFeedback=null` after fatal latch/contact. The z chart masks requested/residual values in the same interval, and its line renderer breaks across non-finite/null values. It does not extrapolate the hover model to imply measured stopping acceleration. | Resolved; source and runtime checked |
| R08 | A local linear thrust curve can predict positive thrust at pulse stop for other plant parameters. | Root added an explicit `pulse <= STOP -> targetForce=0` branch. Touchdown retains normal force lag; fatal teaching stop intentionally sets force zero immediately. This is an idealized fault scenario, not physical rotor spin-down verification. | Resolved; source checked |

## Independent checks performed

- Read DESIGN §3–8, host `reference_core.py`, `sample_config.json`, the synthetic rate case in figure 09, and relevant chapters 8–11 before examining the simulator.
- Ran all ten scenarios with 14 s duration, fault at 4 s, and the same synthetic seed. All recorded numeric states were finite. For every row, `effective == inverse(final)` exactly and `residual == effective - requested` within floating point precision.
- Checked accepted roll/pitch commands against the total thrust-tilt cone, rather than independent angle limits. All ten scenario traces stayed within the configured cone.
- Checked per-motor monotonicity after touchdown and exact final/applied stop after KILL or IMU-fault latch. Ran 30 s LAND, radio-loss, flow-loss and range-loss traces to cover actual contact; all reached teaching TOUCHDOWN and motor stop.
- Repeated the same seed/configuration: complete run objects matched. A different seed changed noise-derived metrics.
- After the final display fix, reran KILL, IMU-loss, LAND, range-loss and flow-loss at 30 s/fault at 4 s. Every inactive row had `controllerActive=false` and `azFeedback=null`. Received flow-loss health was false at the first 50 Hz row after 4.016 s; XY I was zero during the invalid interval. Every row after the first invalid odometry state remained invalid.
- Evaluated the actual configuration snapshot independently in a Node VM and compared its JSON value with the original `examples/sample_config.json`: equal. Every `measurement_required` value remains null, every `arming_validation_flags` value remains false, and `arm_allowed` remains false.
- Read root's separate parity harness and its PASS artifact: 970 independently generated fixtures from the frozen host reference plus scenario/behavior checks. This is supporting evidence, distinct from the independent runtime checks above.

These checks use synthetic ground truth and validate implementation invariants. They do not prove real sensor accuracy, a safe gain set, ESC compatibility, realtime deadlines or hardware acceptance. The reviewer did not edit simulator/UI code, firmware sources or manual sources, and did not rerun the completed manual validation suite.

## Coverage and declared boundaries

The simulator contains 116 numerical controls for the mission, rate/angle/velocity/position cascade, limits/AW, local thrust and rigid-body plant, residual IMU errors, range geometry/observer, calibrated-map errors in optical flow, timing/PWM and teaching fault events. Values are a separate synthetic configuration with true/estimated states and command/applied stages distinguishable in the UI and exports.

Hover is initialized after assumed liftoff. BOOT/PREARM/ARM/TAKEOFF_GROUND/TRANSFER, production session/parser/mailboxes, measured contact detection and timing scheduling are not implemented. The contact event deliberately uses the plant's ground truth. The health timer is independent of controller eligibility, odometry does not reacquire a missing displacement, LAND is idempotent, and fatal stop bypasses command slew.

Absolute anchor/history replay, electrical/thermal/chemistry, actual ADC/rails, raw chip calibration fixtures and MCU WCET remain unsupported and are labelled accordingly. The 2D flow and Euler/body-rate approximations are near-level models; increasing a slider beyond the initial envelope does not establish physical validity. Linear thrust, motor lag and plateau-voltage shifts are deliberately local hypothetical plant models.

## Meaningful regression checks to retain

1. A received invalid flow status disables data eligibility immediately, before the last valid sample ages out; the loss timer then accumulates elapsed bad-data time.
2. A changing `v_rot_bottom` does not alter the previous bottom-frame velocity slew state; the CG setpoint changes only through the explicit conversion.
3. A PWM frequency of 50 Hz with an unconstrained fractional collective request does not trigger authority loss solely due to quantization; final inverse still includes duty quantization.
4. Five rate intervals contribute exactly 20 ms to a velocity residual window, which is consumed/reset once; an authority-loss interval suppresses only the error-integral term while back-calculation can unwind.
5. After the first invalid odometry state, **all subsequent rows** remain invalid without explicit disarmed/anchor reacquisition. Filtering only invalid rows and asserting they are invalid would not test this property.
6. After contact, each individual motor remains non-increasing; after fatal latch, normal events cannot reopen controller output. Check model-feedback validity as well as motor output in these states.
7. The shipped actual-config snapshot equals the preserved manual template, with null/false values intact, and exported simulation data always carries synthetic provenance and `arm_allowed=false`.
