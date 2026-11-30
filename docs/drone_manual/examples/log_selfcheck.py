"""Check the offline metric tool with known synthetic data and bad inputs.

All fixtures are artificial. A 'measured' tag used in a rejection case tests
metadata validation; it does not represent a flight. Temporary CSVs are deleted.
"""
from copy import deepcopy
import csv
import json
from math import isclose, sqrt
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def main():
    with (HERE / 'illustrative_log.csv').open(encoding='utf-8', newline='') as stream:
        template = next(csv.DictReader(stream))
    rows = []
    for time, height, x, y in [(0, .8, .3, .4), (.02, .9, 0, 0), (.14, 1., -.3, -.4)]:
        row = template.copy()
        row.update(t_s=str(time), h_sp_m='.9', h_est_m='.9', h_ref_m=str(height),
                   x_sp_m='0', y_sp_m='0', x_est_m='0', y_est_m='0',
                   x_ref_m=str(x), y_ref_m=str(y), saturation='0',
                   flow_valid='1', range_valid='1', stop_commanded='0', pwm_at_stop='0')
        rows.append(row)
    checks = []
    with TemporaryDirectory(prefix='log_checks_') as directory:
        csv_path = Path(directory) / 'synthetic_fixture.csv'

        def run(data, *args):
            with csv_path.open('w', encoding='utf-8', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(template))
                writer.writeheader()
                writer.writerows(data)
            return subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'log_analysis.py'),
                                   str(csv_path), *args], capture_output=True, text=True,
                                  encoding='utf-8', timeout=10)

        result = run(rows)
        assert result.returncode == 0, result.stderr
        report = json.loads(result.stdout)
        assert isclose(report['height_tracking_m']['sample_rms'], sqrt(.02 / 3))
        assert isclose(report['height_tracking_m']['p95_absolute'], .1)
        assert isclose(report['xy_tracking_radius_m']['sample_rms'], sqrt(.5 / 3))
        assert isclose(report['xy_tracking_radius_m']['p95_absolute'], .5)
        assert len(report['record_gaps']) == 1
        assert isclose(report['record_gaps'][0]['duration_s'], .12)
        assert report['dataset_kind'] == 'synthetic'
        checks.append('known height/XY RMS and p95, gap and synthetic label')

        result = run(rows, '--require-measured')
        assert result.returncode == 2 and 'synthetic' in result.stderr
        checks.append('synthetic input rejected for measured-only analysis')
        mislabeled = deepcopy(rows)
        for row in mislabeled:
            row['dataset_kind'] = 'measured'
        result = run(mislabeled, '--require-measured')
        assert result.returncode == 2 and 'synthetic truth' in result.stderr
        checks.append('reject measured tag attached to declared synthetic truth')

        bad_cases = [('units', 'mm_ms_deg_pwm', 'wrong schema/units'),
                     ('h_ref_m', 'NaN', 'not finite'),
                     ('ref_independent', '0', 'independent reference'),
                     ('ref_source', 'estimator', 'control sensor/estimate'),
                     ('t_s', '0', 'timestamps must increase')]
        for field, value, message in bad_cases:
            bad = deepcopy(rows)
            bad[1][field] = value
            result = run(bad)
            assert result.returncode == 2 and message in result.stderr, result.stderr
            checks.append('reject ' + field + '=' + value)
        result = run(rows, '--start', '.1', '--end', '.01')
        assert result.returncode == 2 and 'greater than start' in result.stderr
        checks.append('reject reversed assessment window')
        # A run always below the target must have zero above-target overshoot.
        below = deepcopy(rows)
        for row in below:
            row['h_ref_m'] = '.8'
        result = run(below)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)['height_max_positive_error_m'] == 0.
        checks.append('no negative above-target overshoot when always below target')
    print(json.dumps({'checks': checks, 'result': 'PASS',
                      'scope': 'synthetic host fixtures; no hardware or flight acceptance'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
