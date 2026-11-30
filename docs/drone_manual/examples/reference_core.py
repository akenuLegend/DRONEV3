"""Host educational kernels for frozen DESIGN v1.0; Python standard library.

No board driver, packet parser, clock unwrapping, concurrent scheduler, PWM
backend, calibrated plant or anchored estimator is implemented here. Values
in the demonstration are illustrative. Do not upload this file to an ESC.
Frames: B FLU at CG; quaternion scalar-first body -> world; SI except motor
command proxies in microseconds. Observers/odometry consume unique NEW samples;
control/health ticks use actual elapsed intervals. Callers supply finite inputs
already checked for sensor quality, geometry and valid operating envelope.
"""
from dataclasses import dataclass, field
from math import atan2, cos, exp, pi, sin, sqrt, tan

G = 9.81
R_BS = ((0., 1., 0.), (-1., 0., 0.), (0., 0., 1.))


def clip(x, lo, hi):
    return max(lo, min(hi, x))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2],
            a[0]*b[1]-a[1]*b[0])


def matvec(r, v):
    return tuple(sum(row[j]*v[j] for j in range(3)) for row in r)


def transpose(r):
    return tuple(zip(*r))


def qmul(a, b):
    w, x, y, z = a
    s, u, v, t = b
    return (w*s-x*u-y*v-z*t, w*u+x*s+y*t-z*v,
            w*v-x*t+y*s+z*u, w*t+x*v-y*u+z*s)


def qnormal(q):
    n = sqrt(sum(x*x for x in q))
    if not n > 1e-12 or not n < float('inf'):
        raise ValueError('invalid quaternion: fatal attitude fault')
    return tuple(x/n for x in q)


def qeuler(roll=0., pitch=0., yaw=0.):
    qx = (cos(roll/2), sin(roll/2), 0., 0.)
    qy = (cos(pitch/2), 0., sin(pitch/2), 0.)
    qz = (cos(yaw/2), 0., 0., sin(yaw/2))
    return qmul(qmul(qz, qy), qx)


def qmatrix(q):
    w, x, y, z = qnormal(q)
    return ((1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)),
            (2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)),
            (2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)))


def qyaw(q):
    r = qmatrix(q)
    return atan2(r[1][0], r[0][0])


def arm_frame(q_eb, psi_arm):
    """Apply the same constant left transform to ALL history in real firmware."""
    return qnormal(qmul(qeuler(yaw=-psi_arm), q_eb))


def attitude_step(q, corrected_omega, accel_b, dt, k_att, w_acc):
    if dt <= 0:
        raise ValueError('dt must be positive, never integrate a duplicate')
    n = sqrt(sum(x*x for x in accel_b))
    if n < 1e-12:
        raise ValueError('invalid acceleration')
    gravity_b = matvec(transpose(qmatrix(q)), (0., 0., 1.))
    error = cross(tuple(x/n for x in accel_b), gravity_b)
    omega = tuple(corrected_omega[i]+k_att*clip(w_acc, 0., 1.)*error[i]
                  for i in range(3))
    dq = qmul(q, (0., *omega))
    return qnormal(tuple(q[i]+0.5*dq[i]*dt for i in range(4)))


def height_geometry(range_m, q, sensor_b, bottom_b, omega_b, z_cg=None, vz_cg=0.):
    """Aligned downward beam, flat floor; lever arms measured from CG."""
    r = qmatrix(q)
    h_sensor = range_m*r[2][2]
    z_measured = h_sensor-matvec(r, sensor_b)[2]
    z = z_measured if z_cg is None else z_cg
    h_bottom = z+matvec(r, bottom_b)[2]
    v_rotation = matvec(r, cross(omega_b, bottom_b))[2]
    return {'h_sensor': h_sensor, 'z_measured': z_measured,
            'h_bottom': h_bottom, 'v_rotation': v_rotation,
            'vz_bottom': vz_cg+v_rotation}


@dataclass
class AlphaBeta:
    omega_z: float
    gap_max: float
    h: float = 0.
    v: float = 0.
    t: float | None = None
    valid: bool = False

    def initialize(self, height, time, velocity=0.):
        self.h, self.v, self.t, self.valid = height, velocity, time, True

    def update(self, height, time):
        if self.t is None:
            self.initialize(height, time)
            return 'initialized'
        dt = time-self.t
        if dt <= 0:
            return 'duplicate_or_late'
        if dt > self.gap_max or not self.valid:
            self.valid = False
            return 'gap_requires_explicit_reacquire'
        prediction = self.h+self.v*dt
        residual = height-prediction
        lam = exp(-self.omega_z*dt)
        alpha, beta = 1-lam*lam, (1-lam)**2
        self.h = prediction+alpha*residual
        self.v += beta/dt*residual
        self.t = time
        return 'updated'

    def predict(self, now, coast_max):
        if not self.valid or self.t is None or not 0 <= now-self.t <= coast_max:
            raise ValueError('prediction exceeds coast budget')
        return self.h+self.v*(now-self.t), self.v


def flow_velocity(raw, raw_bias, s_flow, k_rot, omega_b, sensor_b,
                  h_sensor, yaw):
    """2D near-level model. Raw units cm/s at 1m -> optical rate 1/s.

    s_flow (2x2) and k_rot (2x3) MUST be measured, not inferred here.
    Caller guarantees same-frame range, timestamp history and quality gates.
    """
    u = tuple(sum(s_flow[i][j]*(raw[j]-raw_bias[j])*0.01
                  for j in range(2)) for i in range(2))
    rotation = tuple(sum(k_rot[i][j]*omega_b[j] for j in range(3))
                     for i in range(2))
    lever = cross(omega_b, sensor_b)
    vb = tuple(h_sensor*(u[i]-rotation[i])-lever[i] for i in range(2))
    return (cos(yaw)*vb[0]-sin(yaw)*vb[1],
            sin(yaw)*vb[0]+cos(yaw)*vb[1])


@dataclass
class Odometry:
    gap_max: float
    sigma_v: float
    bias_bound: float
    p: tuple = (0., 0.)
    velocity: tuple | None = None
    t: float | None = None
    valid: bool = True
    noise_variance: float = 0.
    systematic_bound: float = 0.

    def start_airborne(self, time):
        """Preserve ARM origin; do not bridge the unobserved ground interval."""
        self.t, self.velocity = time, None

    def update(self, velocity, time):
        if not self.valid:
            return 'invalid_until_disarmed_or_anchor_reacquire'
        if self.t is not None and time <= self.t:
            return 'duplicate_or_late'
        if self.t is None or self.velocity is None:
            self.t, self.velocity = time, tuple(velocity)
            return 'first_sample_no_integration'
        dt = time-self.t
        if dt > self.gap_max:
            self.valid = False
            return 'unobserved_gap'
        self.p = tuple(self.p[i]+0.5*(self.velocity[i]+velocity[i])*dt
                       for i in range(2))
        self.noise_variance += self.sigma_v**2*dt**2
        self.systematic_bound += self.bias_bound*dt
        self.velocity, self.t = tuple(velocity), time
        return 'integrated'


def paired_frame(height_observer, odometry, time, z_measured, velocity):
    """Separate t_h/t_xy: range cannot consume flow's timestamp."""
    return height_observer.update(z_measured, time), odometry.update(velocity, time)


def accel_to_angles(af, al, az):
    a = G+az
    if a <= 0:
        raise ValueError('vertical acceleration outside model')
    return -atan2(al, sqrt(a*a+af*af)), atan2(af, a)


def angles_to_accel(roll, pitch, az_feedback):
    a = G+az_feedback
    return a*tan(pitch), -a*tan(roll)/cos(pitch)


def collective_request(hover, kc, az, ct):
    if ct <= 0 or kc <= 0:
        raise ValueError('invalid local thrust model')
    return hover+kc*((G+az)/ct-G)


def collective_accel(hover, kc, effective, ct):
    return ct*(G+(effective-hover)/kc)-G


def mix(c, roll, pitch, yaw):
    return (c+roll-pitch+yaw, c-roll-pitch-yaw,
            c-roll+pitch+yaw, c+roll+pitch-yaw)


def inverse(m):
    a, b, c, d = m
    return ((a+b+c+d)/4, (a-b-c+d)/4,
            (-a-b+c+d)/4, (a-b+c-d)/4)


def allocate(c, roll, pitch, yaw, lo, hi, previous=None, slew_per_s=None, dt=None):
    """Airborne RP -> yaw -> collective, then quantization/clamp/slew.

    Ground ramp/blend are deliberately outside this kernel. KILL never uses it.
    Effective commands are a PWM proxy, not measured force or torque.
    """
    if hi <= lo:
        raise ValueError('invalid actuator bounds')
    rp = (roll-pitch, -roll-pitch, -roll+pitch, roll+pitch)
    width = hi-lo
    span = max(rp)-min(rp)
    scale = min(1., width/span) if span > 0 else 1.
    rp = tuple(x*scale for x in rp)
    signs = (1., -1., 1., -1.)
    ymin, ymax = -float('inf'), float('inf')
    for i in range(4):
        for j in range(i):
            a, b = rp[i]-rp[j], signs[i]-signs[j]
            if b:
                bounds = sorted(((-width-a)/b, (width-a)/b))
                ymin, ymax = max(ymin, bounds[0]), min(ymax, bounds[1])
    y = clip(yaw, ymin, ymax)
    offsets = tuple(rp[i]+signs[i]*y for i in range(4))
    cmin, cmax = max(lo-x for x in offsets), min(hi-x for x in offsets)
    ca = clip(c, cmin, cmax)
    allocated = tuple(ca+x for x in offsets)
    final = tuple(clip(round(x), lo, hi) for x in allocated)
    if previous is not None:
        if dt is None or dt <= 0 or slew_per_s is None or slew_per_s < 0:
            raise ValueError('slew needs positive actual dt and nonnegative rate')
        step = slew_per_s*dt
        final = tuple(clip(clip(final[i], previous[i]-step, previous[i]+step), lo, hi)
                      for i in range(4))
    effective = inverse(final)
    requested = (c, roll, pitch, yaw)
    return {'allocated': allocated, 'final': final, 'effective': effective,
            'residual': tuple(effective[i]-requested[i] for i in range(4)),
            'rp_scale': scale}


def aw_step(integral, ki, error, kaw, effective, total_request, dt, imax,
            allow_error=True):
    """I contribution units follow controller output; baseline moment FF=0.

    If adding known feedforward, compare final effective vs TOTAL request.
    This is single-rate. Multi-rate velocity PI uses ResidualWindow below.
    """
    if dt <= 0:
        raise ValueError('invalid controller dt')
    slope = (ki*error if allow_error else 0.)+kaw*(effective-total_request)
    return clip(integral+slope*dt, -imax, imax)


@dataclass
class ResidualWindow:
    residual_dt: float = 0.
    authority_loss: bool = False

    def add(self, feedback, raw_held, dt_rate, loss=False):
        if dt_rate <= 0:
            raise ValueError('invalid rate interval')
        self.residual_dt += (feedback-raw_held)*dt_rate
        self.authority_loss |= loss

    def consume(self, integral, ki, held_error, kaw, dt_outer, imax):
        if dt_outer <= 0:
            raise ValueError('invalid outer controller interval')
        change = kaw*self.residual_dt
        if not self.authority_loss:
            change += ki*held_error*dt_outer
        result = clip(integral+change, -imax, imax)
        self.residual_dt, self.authority_loss = 0., False
        return result


@dataclass
class FlowHealth:
    """Health timing is independent of controller eligibility."""
    bad_elapsed: float = 0.

    def tick(self, data_ok, eligible, dt):
        if dt <= 0:
            raise ValueError('invalid health clock interval')
        self.bad_elapsed = 0. if data_ok else self.bad_elapsed+dt
        return {'flow_lost': self.bad_elapsed >= .10,
                'control_enabled': data_ok and eligible}


@dataclass
class TeachingModes:
    """Only LAND/KILL/touchdown invariants, NOT a complete flight FSM.

    kill_callback stands for a packet ALREADY validated by production code.
    A Python bool is not the C++ atomic release/acquire mailbox contract.
    """
    state: str = 'ALT_HOLD'
    landing_first_time: float | None = None
    target: float = .9
    phase: str = 'steady'
    integral: float = 0.
    kill_latched: bool = False
    normal_queue: list = field(default_factory=list)
    queue_capacity: int = 2
    stop: float = 1000.

    def request_land(self, time, height):
        if self.state in ('LAND', 'TOUCHDOWN', 'FAULT_LATCH', 'DISARMED'):
            return 'already_active_no_reentry'
        self.state, self.phase = 'LAND', 'descent'
        self.landing_first_time, self.target = time, height
        return 'entered'

    def enqueue_normal(self, command):
        if len(self.normal_queue) >= self.queue_capacity:
            return False
        self.normal_queue.append(command)
        return True

    def kill_callback(self):
        self.kill_latched = True

    def rate_tick(self, previous, requested, dt, touchdown_slew):
        if self.kill_latched:
            self.state = 'FAULT_LATCH'
            return (self.stop,)*4
        if self.state == 'TOUCHDOWN':
            return tuple(max(self.stop, min(previous[i], requested[i],
                                            previous[i]-touchdown_slew*dt))
                         for i in range(4))
        return tuple(requested)


def demo():
    q = qeuler(pitch=5*pi/180)
    geo = height_geometry(1.02, q, (0., 0., -.03), (0., 0., -.15), (0., .4, 0.))
    obs = AlphaBeta(8., .10)
    obs.initialize(1., 0.)
    obs.update(1.01, .02)
    motors = allocate(1450., 10., -20., 5., 1100., 1800.)
    print('ILLUSTRATION ONLY: host kernels, no board/plant simulation')
    print('height geometry:', {k: round(v, 6) for k, v in geo.items()})
    print('observer z/v:', round(obs.h, 6), round(obs.v, 6))
    print('final motor us:', motors['final'], 'inverse:', motors['effective'])


if __name__ == '__main__':
    demo()
