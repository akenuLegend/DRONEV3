"""Mo phong vong do cao altitudeThrottle() tu pha ALTITUDE_CAPTURE toi ALT_HOLD.

Plant nhan dang tu log 20261208_124733 (cfg 0xA41F1219): k 0.024..0.030 m/s^2 moi us,
tre van chuyen 0.06..0.14 s, tre motor 0.08..0.12 s, loc vz 0.15..0.18 s, hover that 1495..1505.
gate: verr = cong TAKEOFF cu (|loi van toc| >= 0.15), vz = cong theo |vz| (bi loai),
neg = cong hien hanh tu 0xA41F1220 (chi chan loi van toc <= -0.15).
Hang so 100/60 (ALT_CORRECTION_UP/DOWN_US), 0.30/0.10 (ALT_VEL_MAX_UP/DOWN_MPS), 0.6 m/s^2,
600 us/s, deadband 0.015 m / 0.025 m/s phai sua tay neu code doi.
Mo hinh khong co mat dat: z am nghia la drone da roi cham dat.
Cach dung: python tools/alt_loop_sim.py
"""
import math

DT = 0.004


def sdb(x, d):
    return x - d if x > d else (x + d if x < -d else 0.0)


def run(pos_kp, vel_kp, vel_ki, gate='verr', k=0.024, h_true=1500.0, motor_tau=0.10,
        motor_delay=0.10, z_tau=0.08, v_tau=0.15, z0=0.34, i0=-20.0, t_end=30.0,
        sag=0.0, hover=1495.0, kick_t=None):
    z, v, zm, vm = z0, 0.0, z0, 0.0
    sp, vsp, integ = 0.50, 0.0, i0
    thr = thrust = hover + i0
    pipe = [thr] * max(1, int(motor_delay / DT))
    mode = 'TAKEOFF'
    hold_s = 0.0
    t_hold = None
    log = []
    t = 0.0
    while t < t_end:
        zm += (z - zm) * (1 - math.exp(-DT / z_tau))
        vm += (v - vm) * (1 - math.exp(-DT / v_tau))
        perr = sdb(sp - zm, 0.015)
        raw = max(-0.10, min(0.30, pos_kp * perr))
        if mode == 'TAKEOFF' and zm < 0.5:
            raw = max(0.0, raw)
        st = 0.6 * DT
        vsp += max(-st, min(st, raw - vsp))
        verr = sdb(vsp - vm, 0.025)
        pre = vel_kp * verr + integ
        hi, lo = pre >= 100, pre <= -60
        if gate == 'verr':
            frozen = mode == 'TAKEOFF' and abs(verr) >= 0.15
        elif gate == 'vz':
            frozen = mode == 'TAKEOFF' and abs(vm) >= 0.15
        else:
            frozen = mode == 'TAKEOFF' and verr <= -0.15
        if not frozen and ((not hi and not lo) or (hi and verr < 0) or (lo and verr > 0)):
            integ = max(-120, min(120, integ + vel_ki * verr * DT))
        corr = max(-60, min(100, vel_kp * verr + integ))
        des = max(hover + corr, hover - 60)
        thr += max(-600 * DT, min(600 * DT, des - thr))
        pipe.append(thr)
        thrust += (pipe.pop(0) - thrust) * (1 - math.exp(-DT / motor_tau))
        a = k * (thrust - (h_true + sag * t))
        if kick_t is not None and abs(t - kick_t) < 0.2:
            a += 1.5
        v += a * DT
        z += v * DT
        if mode == 'TAKEOFF':
            if abs(0.5 - zm) < 0.08 and abs(vm) < 0.15:
                hold_s += DT
                if hold_s >= 0.6:
                    mode, t_hold = 'HOLD', t
            else:
                hold_s = 0.0
        log.append((t, z, thr, mode))
        t += DT
    tail = [p for p in log if p[0] > t_end - 8]
    zmin = min(p[1] for p in tail)
    zmax = max(p[1] for p in tail)
    after = [p[1] for p in log if t_hold is not None and p[0] >= t_hold]
    peak = max(after) if after else float('nan')
    trough = min(after) if after else float('nan')
    return t_hold, peak, trough, zmin, zmax


PLANTS = [
    dict(k=0.024, motor_delay=0.10, v_tau=0.15, motor_tau=0.10),
    dict(k=0.030, motor_delay=0.14, v_tau=0.15, motor_tau=0.10),
    dict(k=0.024, motor_delay=0.14, v_tau=0.18, motor_tau=0.12),
    dict(k=0.030, motor_delay=0.06, v_tau=0.18, motor_tau=0.08),
]

if __name__ == '__main__':
    cands = [('1.30/100/80 (0xA41F1219)', 1.3, 100, 80), ('0.70/70/40 (0xA41F1220)', 0.7, 70, 40)]
    for gate in ('verr', 'neg'):
        print(f'--- cong I TAKEOFF: {gate}; bat dau z 0.20 m, I -30 us, hover that 1505; day 1.5 m/s^2 0.2 s o 12 s')
        for name, kp, kv, ki in cands:
            for p in PLANTS:
                th, pk, tr, zmin, zmax = run(kp, kv, ki, gate=gate, z0=0.20, i0=-30.0, h_true=1505.0,
                                             t_end=30.0, kick_t=12.0, **p)
                ths = f'{th:4.1f} s' if th is not None else 'khong vao'
                print(f'{name:26s} vao ALT_HOLD {ths:9s} | 22-30 s z {zmin:.2f}..{zmax:.2f} m')
