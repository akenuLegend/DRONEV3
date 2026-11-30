"""Analyze tutorial CSV logs with explicit SI schema and independent references.

This is an offline metric tool, not an estimator, flight controller or decoder
for the legacy packed telemetry. It never treats estimated pose as truth.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import sys

SCHEMA = 'drone_manual_log_v1'
UNITS = 'SI_m_s_rad_us'
REQUIRED = {
    'schema_version', 'units', 'dataset_kind', 'run_id', 'config_id', 't_s',
    'ref_source', 'ref_independent', 'ref_uncertainty_h_m', 'ref_uncertainty_xy_m',
    'h_sp_m', 'h_est_m', 'h_ref_m', 'x_sp_m', 'y_sp_m', 'x_est_m', 'y_est_m',
    'x_ref_m', 'y_ref_m', 'range_age_s', 'flow_age_s', 'imu_age_s',
    'flow_valid', 'range_valid', 'saturation', 'c_request_us', 'c_effective_us',
    'stop_commanded', 'pwm_at_stop',
}
TEXT = {'schema_version', 'units', 'dataset_kind', 'run_id', 'config_id', 'ref_source'}
BOOL = {'ref_independent', 'flow_valid', 'range_valid', 'saturation', 'stop_commanded', 'pwm_at_stop'}

def finite(value: str, field: str, line: int) -> float:
    try:
        result = float(value)
    except (ValueError, TypeError):
        raise ValueError(f'line {line}: {field} is not a number') from None
    if not math.isfinite(result):
        raise ValueError(f'line {line}: {field} is not finite')
    return result

def load_csv(path: Path) -> list[dict]:
    rows = []
    identity = None
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if len(reader.fieldnames or []) != len(set(reader.fieldnames or [])):
            raise ValueError('duplicate CSV column names are not allowed')
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError('missing columns: ' + ', '.join(sorted(missing)))
        for line, raw in enumerate(reader, 2):
            if None in raw or any(raw.get(k) in {None, ''} for k in REQUIRED):
                raise ValueError(f'line {line}: incomplete or over-wide CSV row; all required fields need values')
            if raw['schema_version'] != SCHEMA or raw['units'] != UNITS:
                raise ValueError(f'line {line}: wrong schema/units; expected {SCHEMA}, {UNITS}')
            if raw['dataset_kind'] not in {'synthetic', 'measured'}:
                raise ValueError(f'line {line}: dataset_kind must be synthetic or measured')
            if raw['ref_source'].strip().lower() in {'', 'estimator', 'h_est', 'flow', 'range', 'aligned_baro', 'none'}:
                raise ValueError(f'line {line}: reference is missing or is a control sensor/estimate')
            if raw['ref_independent'] != '1':
                raise ValueError(f'line {line}: independent reference required; ref_independent must be 1')
            if raw['dataset_kind'] == 'measured' and raw['ref_source'].lower().startswith('synthetic'):
                raise ValueError(f'line {line}: synthetic truth cannot certify a measured run')
            if not raw['run_id'] or not raw['config_id']:
                raise ValueError(f'line {line}: run_id and config_id required')
            key = tuple(raw[k] for k in ('dataset_kind', 'run_id', 'config_id', 'ref_source'))
            if identity is None:
                identity = key
            if key != identity:
                raise ValueError(f'line {line}: mixed runs/configs/references; analyze separately')
            row = {k: raw[k] for k in TEXT}
            for k in REQUIRED - TEXT:
                if k in BOOL:
                    if raw[k] not in {'0', '1'}:
                        raise ValueError(f'line {line}: {k} must be 0 or 1')
                    row[k] = int(raw[k])
                else:
                    row[k] = finite(raw[k], k, line)
            for k in ('t_s', 'range_age_s', 'flow_age_s', 'imu_age_s', 'ref_uncertainty_h_m', 'ref_uncertainty_xy_m'):
                if row[k] < 0:
                    raise ValueError(f'line {line}: {k} cannot be negative')
            if rows and row['t_s'] <= rows[-1]['t_s']:
                raise ValueError(f'line {line}: timestamps must increase; duplicate/reordered records require decoding first')
            rows.append(row)
    if len(rows) < 2:
        raise ValueError('at least two complete records required')
    return rows

def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    index = (len(ordered)-1)*q
    left = math.floor(index)
    right = math.ceil(index)
    return ordered[left] + (ordered[right]-ordered[left])*(index-left)

def metrics(errors: list[float]) -> dict:
    absolute = [abs(x) for x in errors]
    return {'sample_rms': math.sqrt(statistics.fmean(x*x for x in errors)),
            'p95_absolute': percentile(absolute, .95), 'max_absolute': max(absolute),
            'mean_signed': statistics.fmean(errors)}

def longest_flag_span(rows: list[dict], field: str, active: int, gap_limit: float) -> float:
    """Duration between first/last flagged records; lower bound, no gap bridging."""
    start = None
    longest = 0.0
    previous = None
    for r in rows:
        if previous is not None and r['t_s']-previous > gap_limit:
            start = None
        if r[field] == active:
            if start is None:
                start = r['t_s']
            longest = max(longest, r['t_s']-start)
        else:
            start = None
        previous = r['t_s']
    return longest

def analyze(rows: list[dict], start: float | None, end: float | None, gap_limit: float) -> dict:
    window = [r for r in rows if (start is None or r['t_s'] >= start) and (end is None or r['t_s'] <= end)]
    if len(window) < 2:
        raise ValueError('selected window has fewer than two records')
    diffs = [b['t_s']-a['t_s'] for a,b in zip(window, window[1:])]
    height_tracking = [r['h_ref_m']-r['h_sp_m'] for r in window]
    height_estimation = [r['h_est_m']-r['h_ref_m'] for r in window]
    xy_tracking = [math.hypot(r['x_ref_m']-r['x_sp_m'], r['y_ref_m']-r['y_sp_m']) for r in window]
    xy_estimation = [math.hypot(r['x_est_m']-r['x_ref_m'], r['y_est_m']-r['y_ref_m']) for r in window]
    gaps = [{'after_t_s': a['t_s'], 'duration_s': b['t_s']-a['t_s']}
            for a,b in zip(window, window[1:]) if b['t_s']-a['t_s'] > gap_limit]
    final_stop = next((r['t_s'] for r in rows if r['stop_commanded'] and r['pwm_at_stop']), None)
    return {
        'schema_version': SCHEMA, 'dataset_kind': window[0]['dataset_kind'],
        'notice': 'MINH HỌA — dữ liệu mô phỏng; không nghiệm thu phần cứng' if window[0]['dataset_kind']=='synthetic'
                  else 'Offline metrics; reference identity/synchronization must also be reviewed',
        'run_id': window[0]['run_id'], 'config_id': window[0]['config_id'],
        'ref_source': window[0]['ref_source'],
        'window_s': [window[0]['t_s'], window[-1]['t_s']], 'samples': len(window),
        'metric_definition': 'sample RMS/p95 on retained synchronized rows; no interpolation over gaps',
        'height_tracking_m': metrics(height_tracking), 'height_estimator_error_m': metrics(height_estimation),
        'xy_tracking_radius_m': metrics(xy_tracking), 'xy_estimator_error_radius_m': metrics(xy_estimation),
        'reference_uncertainty_max_m': {'height': max(r['ref_uncertainty_h_m'] for r in window),
                                       'xy': max(r['ref_uncertainty_xy_m'] for r in window)},
        'height_max_positive_error_m': max(0.0, max(height_tracking)),
        'height_positive_error_scope': 'maximum reference-minus-setpoint above zero within selected window; not omitted takeoff/transient overshoot',
        'record_intervals_s': {'median': statistics.median(diffs), 'max': max(diffs)},
        'record_gaps': gaps, 'gap_limit_s': gap_limit,
        'saturation_sample_fraction': statistics.fmean(r['saturation'] for r in window),
        'longest_saturation_span_lower_bound_s': longest_flag_span(window, 'saturation', 1, gap_limit),
        'longest_flow_invalid_span_lower_bound_s': longest_flag_span(window, 'flow_valid', 0, gap_limit),
        'longest_range_invalid_span_lower_bound_s': longest_flag_span(window, 'range_valid', 0, gap_limit),
        'ages_max_s': {name: max(r[name] for r in window) for name in ('imu_age_s','range_age_s','flow_age_s')},
        'collective_residual_us': metrics([r['c_effective_us']-r['c_request_us'] for r in window]),
        'stop_command_and_pwm_confirmed_at_s': final_stop,
        'stop_notice': 'PWM stop does not prove mechanical rotor spin-down',
        'unobserved': 'record gaps may hide peaks/faults; no causal PID diagnosis or flight PASS is inferred',
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path, help='CSV with drone_manual_log_v1 SI metadata and independent reference')
    parser.add_argument('--start', type=float, help='inclusive window start [s]')
    parser.add_argument('--end', type=float, help='inclusive window end [s]')
    parser.add_argument('--gap-limit-s', type=float, default=.05, help='offline record-gap threshold [s], default 0.05; not a flight gate')
    parser.add_argument('--require-measured', action='store_true', help='reject synthetic tutorial data')
    parser.add_argument('--json-out', type=Path, help='also write UTF-8 JSON report to this file')
    args = parser.parse_args()
    try:
        for name, value in [('start', args.start), ('end', args.end), ('gap-limit-s', args.gap_limit_s)]:
            if value is not None and (not math.isfinite(value) or value < 0):
                raise ValueError(f'{name} must be finite and nonnegative')
        if args.gap_limit_s == 0:
            raise ValueError('gap-limit-s must be positive')
        if args.start is not None and args.end is not None and args.end <= args.start:
            raise ValueError('end must be greater than start')
        rows = load_csv(args.csv)
        if args.json_out and args.json_out.resolve() == args.csv.resolve():
            raise ValueError('JSON output must not overwrite the source CSV')
        if args.require_measured and rows[0]['dataset_kind'] != 'measured':
            raise ValueError('synthetic dataset rejected by --require-measured')
        report = analyze(rows, args.start, args.end, args.gap_limit_s)
        output = json.dumps(report, ensure_ascii=False, indent=2)
        print(output)
        if args.json_out:
            args.json_out.write_text(output+'\n', encoding='utf-8')
    except (ValueError, OSError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
