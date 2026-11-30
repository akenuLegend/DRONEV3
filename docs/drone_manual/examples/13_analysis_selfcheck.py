"""Meaningful offline metric/CSV guard checks; no hardware or flight assertions."""
from pathlib import Path
import csv
import math
import subprocess
import sys
import tempfile

import log_analysis as a

HERE = Path(__file__).resolve().parent

def row(t, href=1.0):
    return dict(schema_version=a.SCHEMA,units=a.UNITS,dataset_kind='synthetic',run_id='TOY',config_id='NO_FLIGHT_CONFIG',t_s=t,
                ref_source='synthetic_truth',ref_independent=1,ref_uncertainty_h_m=0,ref_uncertainty_xy_m=0,
                h_sp_m=1,h_est_m=1,h_ref_m=href,x_sp_m=0,y_sp_m=0,x_est_m=0,y_est_m=0,x_ref_m=0,y_ref_m=0,
                range_age_s=.001,flow_age_s=.002,imu_age_s=.001,flow_valid=1,range_valid=1,saturation=0,
                c_request_us=1400,c_effective_us=1400,stop_commanded=0,pwm_at_stop=0)

def write(path,rows,fields=None):
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields or list(rows[0]))
        writer.writeheader();writer.writerows(rows)

def rejected(path):
    try:
        a.load_csv(path)
    except ValueError:
        return
    raise AssertionError('malformed dataset was accepted')

with tempfile.TemporaryDirectory(prefix='13_metric_check_',dir=HERE) as temporary:
    folder=Path(temporary)
    good=folder/'good.csv'
    rows=[row(0,1.1),row(.02,.9),row(.12,1)]
    rows[1].update(x_ref_m=3,y_ref_m=4,saturation=1,flow_valid=0)
    rows[2].update(stop_commanded=1,pwm_at_stop=1,flow_valid=0)
    write(good,rows)
    report=a.analyze(a.load_csv(good),None,None,.05)
    assert math.isclose(report['height_tracking_m']['sample_rms'],math.sqrt(.02/3),abs_tol=1e-12)
    assert math.isclose(report['xy_tracking_radius_m']['sample_rms'],math.sqrt(25/3),abs_tol=1e-12)
    assert math.isclose(report['record_gaps'][0]['duration_s'],.1,abs_tol=1e-12)
    assert report['longest_flow_invalid_span_lower_bound_s']==0  # do not bridge the observation gap
    assert report['stop_command_and_pwm_confirmed_at_s']==.12
    below=[row(0,.8),row(.02,.9)]
    write(folder/'below.csv',below)
    assert a.analyze(a.load_csv(folder/'below.csv'),None,None,.05)['height_max_positive_error_m']==0
    mutations=[('schema_version','WRONG_SCHEMA'),('units','mm_ms'),('ref_independent',0),('ref_source','estimator'),
               ('h_ref_m','nan'),('flow_age_s',-1),('range_valid',2),('h_ref_m','')]
    for field,value in mutations:
        bad=[dict(r) for r in rows];bad[1][field]=value
        write(folder/'bad.csv',bad);rejected(folder/'bad.csv')
    bad=[dict(r) for r in rows];bad[1]['t_s']=0
    write(folder/'bad.csv',bad);rejected(folder/'bad.csv')
    bad=[dict(r,dataset_kind='measured') for r in rows]
    write(folder/'bad.csv',bad);rejected(folder/'bad.csv')
    fields=[k for k in rows[0] if k!='h_ref_m']
    write(folder/'missing.csv',[{k:r[k] for k in fields} for r in rows],fields);rejected(folder/'missing.csv')
    original=good.read_bytes()
    for extra in [['--require-measured'],['--json-out',str(good)]]:
        result=subprocess.run([sys.executable,str(HERE/'log_analysis.py'),str(good),*extra],capture_output=True,text=True,encoding='utf-8')
        assert result.returncode==2,result.stdout+result.stderr
    assert good.read_bytes()==original
print('PASS: canonical height/XY metrics, positive-only height error, no gap bridging, metadata/reference/unit/time/nonfinite guards, CLI rejection and source preservation. No hardware validation.')
