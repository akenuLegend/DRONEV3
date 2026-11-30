"""Deterministic algebra/scenario checks; not flight/board acceptance."""
from math import exp, pi, sin, sqrt
from random import Random
from reference_core import *


def near(a, b, tolerance=1e-9):
    assert abs(a-b) < tolerance, (a, b)


def scenario(name, function):
    function()
    print('PASS', name)


def rotations():
    r = R_BS
    for i in range(3):
        for j in range(3):
            near(sum(r[k][i]*r[k][j] for k in range(3)), float(i == j))
    near(sum(r[0][i]*cross(r[1], r[2])[i] for i in range(3)), 1.)
    near(matvec(r, (1., 2., 3.))[1], -1.)
    theta = 5*pi/180
    rb = qmatrix(qeuler(pitch=theta))
    static_force = matvec(transpose(rb), (0., 0., G))
    assert static_force[0] < 0
    af, _ = angles_to_accel(0., theta, 0.)
    assert af > 0  # static accelerometer projection != thrust acceleration
    q_eb = qeuler(roll=.03, pitch=-.02, yaw=1.2)
    q_wb = arm_frame(q_eb, qyaw(q_eb))
    near(qyaw(q_wb), 0.)
    near(qmatrix(q_wb)[2][2], qmatrix(q_eb)[2][2])
    qbad = qeuler(roll=.10)
    qnext = attitude_step(qbad, (0., 0., 0.), (0., 0., G), .001, 2., 1.)
    assert abs(qnext[1]) < abs(qbad[1])  # correction sign restores level


def mixer_and_allocator():
    near(inverse(mix(1450., 10., -20., 5.))[2], -20.)
    assert mix(1450., 10., -20., 5.) == (1485., 1455., 1425., 1435.)
    random = Random(603)
    for _ in range(1000):
        request = tuple(random.uniform(-400, 400) for _ in range(4))
        for a, b in zip(request, inverse(mix(*request))):
            near(a, b)
        result = allocate(1450+request[0], *request[1:], 1100, 1800)
        assert all(1100 <= m <= 1800 for m in result['final'])
        for a, b in zip(result['effective'], inverse(result['final'])):
            near(a, b)
    limited = allocate(1790, 150, 120, 100, 1100, 1800,
                       previous=(1400,)*4, slew_per_s=1000, dt=.004)
    assert all(abs(m-1400) <= 4 for m in limited['final'])
    assert abs(limited['residual'][0]) > 100
    i = aw_step(10., .5, 1., 2., limited['effective'][1], 150., .004, 50.)
    assert i < 10.
    # Intentional FF is part of total request; no fictitious windup residual.
    near(aw_step(0., 0., 0., 2., 30., 20.+10., .004, 50.), 0.)


def observer_timeline():
    obs = AlphaBeta(8., .10)
    obs.initialize(1., 0.)
    obs.update(1.01, .02)
    lam = exp(-8*.02)
    near(obs.h, 1+(1-lam*lam)*.01)
    near(obs.v, (1-lam)**2/.02*.01)
    before = obs.h, obs.v, obs.t
    assert obs.update(99, .02) == 'duplicate_or_late'
    assert obs.update(99, .01) == 'duplicate_or_late'
    assert (obs.h, obs.v, obs.t) == before
    assert obs.update(1.5, .50) == 'gap_requires_explicit_reacquire'
    assert not obs.valid
    obs.initialize(1.5, .50)  # explicit reacquire, not automatic airborne recovery
    odom = Odometry(.1, .01, .002)
    odom.start_airborne(.50)
    assert paired_frame(obs, odom, .51, 1.5, (.1, 0.))[0] == 'updated'
    pair = paired_frame(obs, odom, .52, 1.5, (.1, 0.))
    assert pair == ('updated', 'integrated')
    near(odom.p[0], .001)
    near(obs.t, odom.t)
    # variable dt coefficients, no hardcoded 10ms update
    for dt in (.005, .01, .02, .04):
        l = exp(-8*dt)
        a, b = 1-l*l, (1-l)**2
        near(2-a-b, 2*l)
        near(1-a, l*l)


def geometry():
    theta = 10*pi/180
    sensor, bottom = (0., 0., -.03), (0., 0., -.15)
    omega = (0., .4, 0.)
    geo = height_geometry(1.02, qeuler(pitch=theta), sensor, bottom, omega)
    near(geo['h_bottom'], (1.02-.12)*cos(theta))
    near(geo['v_rotation'], .15*.4*sin(theta))
    # derivative of R*r at CG agrees with R*(omega cross r)
    dt = 1e-6
    z0 = matvec(qmatrix(qeuler(pitch=theta)), bottom)[2]
    z1 = matvec(qmatrix(qeuler(pitch=theta+.4*dt)), bottom)[2]
    near((z1-z0)/dt, geo['v_rotation'], 1e-7)


def flow_and_gap():
    identity = ((1., 0.), (0., 1.))
    k = ((0., .5, 0.), (0., 0., 0.))  # synthetic calibrated fixture ONLY
    omega, sensor = (0., .4, 0.), (0., 0., -.03)
    # rate .2 from rotation + sensor lever -.012m/s + CG translation .3
    # h_sensor=1.02 => raw = (v_sensor/h + optical rotation)*100
    raw = ((.3-.012)/1.02*100+20, 0.)
    velocity = flow_velocity(raw, (0., 0.), identity, k, omega, sensor, 1.02, 0.)
    near(velocity[0], .3)
    wrong = flow_velocity(raw, (0., 0.), identity, k, omega, sensor, .90, 0.)
    assert abs(wrong[0]-.3) > .02  # bottom height produces scale error
    v90 = flow_velocity(raw, (0., 0.), identity, k, omega, sensor, 1.02, pi/2)
    near(v90[0], 0.)
    near(v90[1], .3)
    odom = Odometry(.10, .02, .003)
    odom.update((.3, 0.), 1.)
    odom.update((.3, 0.), 1.02)
    near(odom.p[0], .006)
    before = odom.p
    assert odom.update((.3, 0.), 1.50) == 'unobserved_gap'
    assert odom.p == before and not odom.valid
    assert odom.update((.3, 0.), 1.51).startswith('invalid')


def multirate_aw():
    window = ResidualWindow()
    for _ in range(5):
        window.add(feedback=.5, raw_held=1., dt_rate=.004)
    near(window.consume(0., 1., .2, 2., .020, 1.), -.016)
    near(window.residual_dt, 0.)
    for _ in range(5):
        window.add(.5, 1., .004, loss=True)
    near(window.consume(0., 1., .2, 2., .020, 1.), -.020)


def health_and_modes():
    health = FlowHealth()
    for _ in range(750):  # 3s slow spool, valid flow, below eligibility height
        result = health.tick(True, False, .004)
        assert not result['flow_lost'] and not result['control_enabled']
    for _ in range(30):
        result = health.tick(False, True, .004)
    assert result['flow_lost']
    modes = TeachingModes()
    modes.request_land(10., .9)
    modes.target, modes.phase, modes.integral = .85, 'approach', 3.
    modes.request_land(11., .8)
    assert (modes.landing_first_time, modes.target, modes.phase, modes.integral) == (
        10., .85, 'approach', 3.)
    assert modes.enqueue_normal('LAND') and modes.enqueue_normal('HEARTBEAT')
    assert not modes.enqueue_normal('TAKEOFF')
    modes.kill_callback()
    assert modes.rate_tick((1600,)*4, (1800,)*4, .004, 100) == (1000.,)*4
    assert modes.state == 'FAULT_LATCH'
    modes = TeachingModes(state='TOUCHDOWN')
    previous = (1400, 1300, 1200, 1100)
    for _ in range(1100):
        final = modes.rate_tick(previous, (1800,)*4, .004, 100)
        assert all(1000 <= final[i] <= previous[i] for i in range(4))
        previous = final
    assert previous == (1000.,)*4


def main():
    scenario('SO3, specific force, ARM frame, correction sign', rotations)
    scenario('mixer inverse, 1000 allocations, final slew/AW, feedforward', mixer_and_allocator)
    scenario('alpha-beta actual dt, duplicates, gaps, paired streams', observer_timeline)
    scenario('CG/bottom geometry and rotational velocity derivative', geometry)
    scenario('raw flow, sensor height, rotation, lever arm, odometry gap', flow_and_gap)
    scenario('50/250Hz residual ownership and authority loss', multirate_aw)
    scenario('3s healthy ground flow, LAND idempotence, full queue KILL, touchdown', health_and_modes)
    print('7 scenario groups PASS; host algebra only, NOT firmware/flight PASS')


if __name__ == '__main__':
    main()
