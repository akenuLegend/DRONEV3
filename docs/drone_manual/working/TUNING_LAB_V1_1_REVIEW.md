# Tuning Lab v1.1 — independent model and teaching review

Date: 2026-10-03. Reviewer: **gpt-6.1-sol / xhigh**. Scope: local educational simulator, frozen DESIGN v1.0, manual v1.1. The reviewer only reads simulator/manual sources and writes this review file. No firmware, book, hosting or calibration changes are authorized for this reviewer.

**Status: pre-change review complete; implementation review pending.** The v1.0 plant supports useful parameter experiments, but the default balanced hover and general RMS cards conceal many intended effects. No parameter is structurally unreferenced in `sim.js`; several parameters are correctly conditional or remain below their activation thresholds. A separate zero-accelerometer robustness defect is reproducible with valid control values.

## Actionable findings

| ID | Finding | Evidence and disposition |
|---|---|---|
| V11-01 | A legal zero specific-force sample aborts the simulation. | `attitudeStep()` rejects norm below 1e-12 before considering correction weight. `simulate({...defaults,mass:1.4,accelNoise:0,duration:12},'hover')` throws `Accel không hợp lệ`. The same occurs with `plantHover:1550`, `mass:1.2`, or `hoverEst:1250`. LAND, flow-loss and range-loss also fail with `accelNoise:0`, duration30/fault4, after contact/stop. Treat zero specific force as unavailable for gravity correction and continue gyro propagation; do not normalize a zero vector. This is a teaching-model robustness correction, not a production IMU policy. |
| V11-02 | Several controls are exact no-ops in the chosen default lesson. | With normal noise, duration14/fault4, changing `voltageComp` or `voltageSlope` to70 at V=11.6, baroNoise to.1/baroDrift to.01/baroAlignTau to8 while range remains primary, windX to1 in hover, impulse to.06 in hover, or stepHeight to-.1 in hover changes no recorded physical/controller state. Explain the activation condition and route the learner to a suitable experiment. |
| V11-03 | A balanced hover does not excite rate or flow calibration dynamics. | Independent quiet-hover sweep varied 115 controls (duration excluded), once each, to the farther bound: 76 caused exactly zero delta in the tested recorded state columns. This is conditional evidence, not a claim that those parameters never work. Roll/Pitch gains need angular disturbance; yaw gains need heading demand or yaw disturbance; S-flow needs translation; K-rotation needs rotation on the relevant axis. A roll-only moment experiment does not directly teach pitch/yaw tuning. |
| V11-04 | Generic height RMS barely changes when roll tracking changes greatly. | At duration14/fault4, impulse Kp25/55/90 gives peak true roll2.742/1.580/1.045°, but whole height RMS is1.152/1.247/1.134mm. The height card does not explain the rate lesson. Focus the response chart and KPIs on the variable under study and the post-event window. |
| V11-05 | Step amplitude can be silently clipped to zero. | `heightSp=1,stepHeight=.1` produces target1.00, no height demand change. Show actual clamped target and actual Δh; report no step rather than rise/overshoot/settling metrics for a zero change. Likewise event time can lie beyond duration, leaving a configured disturbance unobserved. |
| V11-06 | Threshold and budget controls need a visible reason when they do not affect motion. | Raising localRadius or uncertaintyMax does nothing before those budgets are reached. Changing pwmMin to1250 or pwmMax to1500 does nothing in a hover whose commands remain near1420. `flowBiasBound` changes the diagnostic budget, not sensor bias correction; it can later cause LAND. AW still back-calculates small final-command residuals even when no residual exceeds the authority-loss tolerance, so do not label AW fully disabled solely from limitedFraction=0. |
| V11-07 | Timing combinations can lose eligibility or stop without the named scenario fault. | latency80/coast80 loses height confidence at.081s; sensorHz20/coast20 stops at.021s. sensorHz20/ageMax20 makes flow eligibility intermittent while the bad-data intervals remain shorter than flowLoss100. These are real effects of the stated gates. Explain cadence+latency versus age/coast budgets instead of presenting them as gain tuning failure. |
| V11-08 | Instantaneous force zero at KILL is a declared idealization. | DESIGN requires immediate stopped command/PWM and explicitly distinguishes PWM-at-stop from physical rotor stop. The present model force=0 does not violate its declared v1.0 teaching scope, but a more physical v1.1 can retain immediate final/applied STOP and let existing first-order motor force decay to target0. Label this synthetic force coast; it does not measure RPM, braking, ESC latency or real spin-down. No new calibrated coast value should be invented. |
| V11-09 | Fast-loop precision must not be inferred from a 50Hz trace. | Physics1kHz and PID250Hz are model cadences; exported/drawn rows are50Hz. Small slow transients are inspectable, but rate noise, aliasing, high-frequency ringing or FFT claims need faster diagnostic samples. Keep displayed response resolution explicit. |

## Independent sensitivity evidence

All following runs use the existing v1.0 simulator, seed20261003, duration14s and faultAt4s, with normal default noise. Values describe the synthetic plant and are not flight gains.

| Experiment | Controlled change | Observation after event |
|---|---|---|
| Roll moment, 0.02N·m for0.2s | Kp roll25 /55 /90 | Peak true roll2.742 /1.580 /1.045°; peak true roll rate.2432 /.1538 /.1162rad/s. |
| Roll moment | motorTau .025→.07s | Peak roll1.580→2.015°. |
| Roll moment | commandDelay10→30ms | Peak roll1.580→1.772°. |
| Roll moment | D roll0 /.8 /2 | Peak roll1.668 /1.580 /1.453°; useful damping difference is smaller than P's effect in this particular plant. |
| Height step, actual +.08m | zPos .8→1.6 | Post-event true height-error RMS.02174→.01808m. |
| Height step | observerOmega8→2 | Model becomes unstable, peak height1.889m; range confidence fails and LAND begins10.92s. A settling KPI must not regard the ensuing contact as successful height control. |
| Wind (+.35,−.15)m/s² | XY Ki0 /.25 /.5 | True radius at14s .6024 /.1829 /.06549m; all three remain in LOCAL_HOLD. |
| Wind | XY Kp1.5→3 | Peak true radius.4003→.2129m. |
| Flow-bias hover | flowBiasX1cm/s@1m | Final XY estimate error.12218m; true radius.11080m. Plot true and estimate separately. |
| Yaw-bias hover | gyroBiasZ.01rad/s | True yaw−8.091°, estimated yaw−.052°. Gravity does not correct yaw drift; stable estimated yaw hides the physical heading error. |
| Geometry-bias hover | geometryBias+.04m | True bottom height.93747m, estimated.90047m. Controller can hold the biased estimate near target while true height remains wrong. |

The quiet-hover sweep uses all IMU/range/flow/baro noises and baroDrift set to0, duration12/fault4, and compares height, pose, estimates, velocities, setpoints, motor commands/applied force, integrals, accepted acceleration, ages and uncertainty. It is an excitation audit, not a test of production hardware. The two throwing extremes were mass1.4 and plantHover1550; no values outside the supported parameter ranges were passed.

## KPI and chart requirements for v1.1

Use one shared response time interval for A/B. Include a short pre-event interval in charts for context; calculate event KPIs after the event, with the actual window and sample count available. Compare every displayed A/B series with the same axis extent, unit and target semantics. Ensure A/B use the same excitation settings as well as the same seed and duration; a gain experiment should not silently compare different force/step/wind amplitudes. If a compared setting intentionally changes the plant or sensor error, explain that difference.

| Lesson | Useful measures | Interpretation requirements |
|---|---|---|
| Rate moment disturbance | Peak true roll displacement; peak absolute p; RMS of true roll minus angle command, or rate minus rate command | Impulse is a disturbance, not a step response; rise10–90% is inapplicable. Recovery tolerance and dwell must be specified if a recovery time is added. Distinguish return-to-level from tracking a changing angle command. |
| Height step | True-bottom error RMS; signed overshoot beyond new target; rise10–90%; settling with declared tolerance/dwell | Use actual nonzero clamped step; handle both step directions. Missing crossings or insufficient horizon return an unavailable value. Stop success metrics when the controller leaves HOLD. |
| Wind rejection | Peak/RMS/end norm(trueXY−p_sp); tilt/cap use; true-minus-estimate error | Constant wind rejection may have steady displacement when velocity I is absent. This is not automatically an estimator problem. Keep component traces for directional interpretation. |
| Sensor bias/drift | True-minus-estimate error at end and across time; true-minus-target separately; yaw error when gyro-z bias is varied | Bias is active from t=0 in current model. A post-fault window must not imply that a bias began at faultAt. A correction/gain response can hide estimate error while moving the real plant. |
| Flow/range/radio failure | First invalid delivery, elapsed health-loss delay, LAND/FAULT time, source switch, odometry-validity latch | Ground contact is synthetic truth. Do not advertise production fault confirmation, recover/blend, radio heartbeat timing or measured touchdown. |
| LAND/KILL | Command-stop time; final versus applied pulse; synthetic force trace/contact time | Preserve command latch/bypass-slew invariants. Force decay is separate from command stop. Physical RPM-stop remains unmodelled. |
| Limits/AW | Raw request, final inverse/effective, residual; I contribution; fraction of active rate ticks limited | A small-noise hover rarely teaches strong saturation. The denominator should include active controller intervals when reporting a post-event controller statistic, not dilute it with stopped ticks. |

Settling cannot be reported as0 just because its target was never crossed or an event never occurred. Counted traces and the time window must agree. Use units in labels; rate rad/s and attitude degrees are not interchangeable. A 20ms sampled response is not a measurement of sub20ms timing or firmware WCET.

## Preservation checked

The shipped `actual-config.js` JSON equals `examples/sample_config.json` exactly as parsed. All41 measurement_required fields remain null; all10 arming_validation_flags remain false; arm_allowed remains false. Synthetic exports have their own schema and cannot be presented as calibrated hardware configuration.

Initial reviewed SHA256: sim.js `472f00773e59fe0a26fb70b50ee5cf3138d6aa999f0dbdcd14425d9e800b9a78`; parameters.js `460219b309dd4fc4153c73fde94d0d954d0bae93f4d2c6497aab6303b9fa0448`; app.js `c62b2f0f5c9c676dd1fd5fd3d7de7ef8b29ce4a1998f6db9aea049696a60d2b8`.

## Final implementation review

Root's revised model (`sim.js` SHA256 `227203ae1224d09711d2e4cf1454a948b38aba40b2655b7e48d86c86f54200c4`) passes **21 independent runtime checks**. All12 scenarios produce finite normal and fast traces, 50Hz/250Hz sample counts and cadence, exact inverse(final) ownership, residual identities and configured angle cone bounds. Touchdown motors stay non-increasing. KILL and IMU-loss retain immediate final/applied STOP; motor force is positive at the event and then decays monotonically with the stated exp(−dt/motorTau) ratio. All four zero-accel/mismatch cases and all three zero-accel LAND/loss cases complete without the earlier normalization error. This resolves V11-01 and addresses the model part of V11-08/V11-09.

Two draft KPI issues have been reported to root before the UI handoff: actual-zero height steps must be identified from target change instead of before-event true-height error; height step metrics must distinguish a controller mode change from a successful step response. Example: heightSp1, stepHeight.1, geometryBias.04 has exactly zero target change yet the draft helper describes a nonzero step because before-event true height is1.0357m. No-active-tick allocation fraction should be unavailable rather than0%.

The UI and final KPI implementation review remains pending root's handoff. No final v1.1 approval is implied by the model-only checks above.
