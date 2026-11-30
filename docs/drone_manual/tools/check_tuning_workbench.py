"""Independent known-answer and malformed-input checks for the offline workbench.

Creates synthetic fixtures under build/workbench_checks/ for review. No hardware.
Run from any directory with Python 3.10 or later.
"""
from pathlib import Path
import csv
import hashlib
import json
import math
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
PROGRAM = BASE / 'examples' / 'tuning_workbench.py'
OUTPUT = BASE / 'build' / 'workbench_checks' / uuid.uuid4().hex[:12]
OUTPUT.mkdir(parents=True)
CHECKS = []
META = {'dataset_kind': 'synthetic', 'run_id': 'KNOWN_ANSWER', 'config_id': 'HOST_ONLY'}


def write(name, records):
    path = OUTPUT / name
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    return path


def run(name, kind, path, options=(), reject=None):
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    result = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(PROGRAM), kind,
                             str(path), *map(str, options)], capture_output=True, text=True,
                            encoding='utf-8', timeout=20)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before, 'source overwritten: ' + name
    if reject is not None:
        assert result.returncode == 2, (name, result.returncode, result.stdout, result.stderr)
        if reject:
            assert reject.lower() in result.stderr.lower(), (name, result.stderr)
        CHECKS.append({'name': name, 'result': 'PASS', 'exit_code': 2})
        return None
    assert result.returncode == 0, (name, result.stderr)
    report = json.loads(result.stdout)
    assert report['dataset_kind'] == 'synthetic'
    CHECKS.append({'name': name, 'result': 'PASS', 'exit_code': 0})
    return report['result']


def close(actual, expected, tolerance=1e-9):
    assert math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance), (actual, expected)


def main():
    height = [dict(META, t_s=i * .01, range_m=.98, ct=1., sensor_z_W_m=-.02,
                   bottom_z_W_m=-.10, h_ref_m=.90) for i in range(10)]
    hp = write('height.csv', height)
    hopts = ['--omega', '10', '--gap-max-s', '.03']
    h = run('height: independent sensor/CG/bottom datum', 'height', hp, hopts)
    close(h['sample_error_RMS_m'], 0.)
    close(h['raw_as_bottom_mean_error_m'], .08)
    close(h['corrected_raw_mean_error_m'], 0.)

    for label, field, value, reason in [
        ('duplicate time', 't_s', 0., 'timestamp'),
        ('gap requires reacquire', 't_s', .10, 'gap'),
        ('nonfinite measurement', 'range_m', 'NaN', 'nonfinite'),
        ('invalid geometry cosine', 'ct', 0., 'range/ct')]:
        modified = [dict(r) for r in height[:2]]
        modified[1][field] = value
        run(label, 'height', write(label.replace(' ', '_') + '.csv', modified), hopts, reject=reason)

    raw = hp.read_text(encoding='utf-8').splitlines()
    malformed = {
        'duplicate_header.csv': raw[0] + ',range_m\n' + raw[1] + ',.98\n',
        'short_row.csv': raw[0] + '\n' + raw[1].rsplit(',', 1)[0] + '\n',
        'wide_row.csv': raw[0] + '\n' + raw[1] + ',extra\n',
    }
    for name, content in malformed.items():
        path = OUTPUT / name
        path.write_text(content, encoding='utf-8')
        run(name, 'height', path, hopts, reject='')

    run('input cannot be output', 'height', hp, hopts + ['--trace-out', hp], reject='input')
    collision = OUTPUT / 'collision.out'
    run('CSV and SVG cannot collide', 'height', hp,
        hopts + ['--trace-out', collision, '--svg-out', collision], reject='differ')
    assert not collision.exists()
    partial = OUTPUT / 'must_not_exist.csv'
    run('one-point SVG rejected before trace write', 'height', write('one_point.csv', height[:1]),
        hopts + ['--trace-out', partial, '--svg-out', OUTPUT / 'one_point.svg'], reject='')
    assert not partial.exists()

    # Independently specified force line: T = 9.81 + .05*(c-1500), mass 1 kg.
    thrust = [dict(META, Vbat_V=12., mass_kg=1., c_us=c,
                   T_total_N=9.81 + .05 * (c - 1500)) for c in (1480., 1500., 1520.)]
    tr = run('thrust: total force in N, hover and acceleration slope', 'thrust', write('thrust.csv', thrust))
    close(tr[0]['slope_N_per_us'], .05)
    close(tr[0]['c_hover_us'], 1500.)
    close(tr[0]['k_c_us_per_m_s2'], 20.)
    close(tr[0]['force_fit_RMS_N'], 0.)
    outside = [dict(r, T_total_N=r['T_total_N'] - 5.) for r in thrust]
    run('no hover extrapolation', 'thrust', write('outside_hover.csv', outside), reject='outside')
    invalid = [dict(r, c_us=-r['c_us']) for r in thrust]
    run('invalid pulse rejected', 'thrust', write('negative_pulse.csv', invalid), reject='')

    # Known physical mapping, generated independently of workbench helpers:
    # S = [[0, 2], [-1, 0]], K as below, bias raw=(4,-2), lever=(.02,-.01,-.05).
    expected_s = [[0., 2.], [-1., 0.]]
    expected_k = [[.1, .2, .3], [-.2, .05, .4]]
    lever = (.02, -.01, -.05)
    xy = []

    def row(segment, velocity=(0., 0.), omega=(0., 0., 0.), height_m=1., optical_fixed=False):
        p, q, r = omega
        rotational = (q * lever[2] - r * lever[1], r * lever[0] - p * lever[2])
        if optical_fixed:
            velocity = tuple(-v for v in rotational)
        u = [(velocity[a] + rotational[a]) / height_m +
             sum(expected_k[a][j] * omega[j] for j in range(3)) for a in range(2)]
        # Explicit inverse of S, independent of the production linear solver.
        xy.append(dict(META, t_s=.01 * len(xy), segment=segment, h_sensor_m=height_m,
                       raw_x=4. - 100. * u[1], raw_y=-2. + 50. * u[0],
                       ref_vf_m_s=velocity[0], ref_vl_m_s=velocity[1],
                       p_rad_s=p, q_rad_s=q, r_rad_s=r,
                       sensor_x_m=lever[0], sensor_y_m=lever[1], sensor_z_m=lever[2]))

    row('bias'); row('bias')
    for v in ((.2, 0.), (-.2, 0.), (0., .2), (0., -.2)):
        row('fit_translation', v)
    for axis in range(3):
        for sign in (-1., 1.):
            w = [0., 0., 0.]
            w[axis] = .2 * sign
            row('fit_rotation', omega=w, optical_fixed=True)
    for _ in range(2): row('check_translation', (.13, -.07), height_m=.9)
    for _ in range(2): row('check_rotation', omega=(.11, -.08, .14), height_m=1.1)
    for _ in range(2): row('check_translation', (-.09, .04), height_m=1.2)
    for _ in range(2): row('check_static')
    opts = ['--still-rate-max-rad-s', '1e-7', '--fixture-speed-tolerance-m-s', '1e-7']
    xp = write('xy.csv', xy)
    plot = OUTPUT / 'xy.svg'
    xr = run('XY: map/rotation/lever/height with held-out data', 'xy', xp,
             opts + ['--svg-out', plot, '--plot-gap-max-s', '.03'])
    for key, expected in [('S_flow', expected_s), ('K_rot', expected_k)]:
        for a, b in zip(xr[key], expected):
            for actual, want in zip(a, b): close(actual, want)
    for item in xr['held_out'].values(): close(item['vector_error_RMS_m_s'], 0.)
    xml = ET.parse(plot)
    lines = xml.findall('.//{http://www.w3.org/2000/svg}polyline')
    assert lines and all(len(node.attrib['points'].split()) <= 2 for node in lines), 'joined disjoint check segments'

    run('measured tolerances must be explicit', 'xy', xp, reject='')
    moving_bias = [dict(r) for r in xy]
    moving_bias[0]['p_rad_s'] = .1
    run('moving bias segment rejected', 'xy', write('moving_bias.csv', moving_bias), opts, reject='stationary')
    wrong_pivot = [dict(r) for r in xy]
    first_rotation = next(r for r in wrong_pivot if r['segment'] == 'fit_rotation')
    first_rotation['ref_vf_m_s'] = 0.
    first_rotation['ref_vl_m_s'] = 0.
    run('optical pivot cannot be confused with CG pivot', 'xy', write('wrong_pivot.csv', wrong_pivot),
        opts, reject='optical')
    singular = [dict(r) for r in xy if r['segment'] != 'fit_rotation' or abs(r['p_rad_s']) > 0]
    run('unobservable calibration axes rejected', 'xy', write('singular.csv', singular), opts, reject='singular')
    report = {'result': 'PASS', 'scope': 'Synthetic host fixtures; no hardware or flight acceptance',
              'checks': CHECKS, 'count': len(CHECKS), 'workbench_sha256': hashlib.sha256(PROGRAM.read_bytes()).hexdigest(),
              'fixtures': OUTPUT.relative_to(BASE).as_posix()}
    (BASE / 'build' / 'workbench_selfcheck_v1_1.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
