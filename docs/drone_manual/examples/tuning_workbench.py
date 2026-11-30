"""Offline fixture workbench, stdlib only; see chapter 10–12 and --help.

CSV is already decoded, calibrated in time, and synchronized to a reference.
This tool does not decode firmware, choose gains, or declare flight PASS.
Every row requires dataset_kind (synthetic/measured), run_id, config_id.
height: t_s, range_m, ct, sensor_z_W_m, bottom_z_W_m, h_ref_m
  ct is the measured beam-aligned cos(roll)*cos(pitch); z offsets are already
  rotated to W at the effective range timestamp. Horizontal floor only.
thrust: Vbat_V, mass_kg, c_us, T_total_N (steady TOTAL four-motor force).
xy: t_s, segment, h_sensor_m, raw_x, raw_y, ref_vf_m_s, ref_vl_m_s,
  p_rad_s, q_rad_s, r_rad_s, sensor_x_m, sensor_y_m, sensor_z_m.
  Near-level FLU fixture, raw protocol cm/s at 1 m, common corrected gyro.
  Segments: bias; fit_translation; fit_rotation (around optical origin);
  check_translation/check_rotation/check_static held out from the fit.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from pathlib import Path
from html import escape
from reference_core import AlphaBeta, cross


def rows(path, fields, timed=False):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        header=reader.fieldnames or []
        if len(header)!=len(set(header)):
            raise ValueError('duplicate CSV headers')
        required = {'dataset_kind', 'run_id', 'config_id'} | set(fields)
        if not required <= set(reader.fieldnames or []):
            raise ValueError('missing columns: ' + ', '.join(sorted(required-set(reader.fieldnames or []))))
        result = []
        for line, row in enumerate(reader, 2):
            if None in row or any(row.get(k) in (None,'') for k in required):
                raise ValueError(f'row {line}: short/overwide row or empty required value')
            if row['dataset_kind'] not in ('measured', 'synthetic') or not row['run_id'] or not row['config_id']:
                raise ValueError(f'row {line}: invalid provenance')
            for key in fields:
                if key == 'segment':
                    continue
                row[key] = float(row[key])
                if not math.isfinite(row[key]):
                    raise ValueError(f'row {line}: nonfinite {key}')
            if timed and result and row['t_s'] <= result[-1]['t_s']:
                raise ValueError(f'row {line}: timestamps must increase strictly; duplicate/late samples need upstream review')
            result.append(row)
    if not result:
        raise ValueError('empty dataset')
    for key in ('dataset_kind', 'run_id', 'config_id'):
        if len({r[key] for r in result}) != 1:
            raise ValueError(f'mixed {key}; analyze one run/config at a time')
    return result


def rms(values):
    values = list(values)
    if not values:
        raise ValueError('empty evaluation segment')
    return math.sqrt(sum(v*v for v in values)/len(values))


def height_trace(data, omega, gap):
    if omega <= 0 or gap <= 0 or not math.isfinite(omega+gap):
        raise ValueError('omega and gap must be positive finite values')
    observer = AlphaBeta(omega, gap)
    trace = []
    for r in data:
        if r['range_m'] <= 0 or not 0 < r['ct'] <= 1:
            raise ValueError('invalid range/ct')
        z = r['range_m']*r['ct']-r['sensor_z_W_m']
        status = observer.update(z, r['t_s'])
        if not observer.valid:
            raise ValueError('gap: explicit reacquire required; no interpolation or automatic reset')
        trace.append(dict(t_s=r['t_s'], h_ref_m=r['h_ref_m'],
                          raw_as_bottom_m=r['range_m'],
                          corrected_bottom_m=z+r['bottom_z_W_m'],
                          h_est_m=observer.h+r['bottom_z_W_m'], vz_CG_m_s=observer.v,
                          observer_status=status))
    return trace


def linear_fit(x, y):
    n = len(x)
    if n < 3:
        raise ValueError('fit requires at least three steady points')
    mx, my = sum(x)/n, sum(y)/n
    denom = sum((v-mx)**2 for v in x)
    if denom <= 1e-12:
        raise ValueError('fit inputs have no spread')
    slope = sum((a-mx)*(b-my) for a, b in zip(x,y))/denom
    return slope, my-slope*mx


def thrust_fit(data):
    reports = []
    if len({r['mass_kg'] for r in data})!=1:
        raise ValueError('mass must be consistent for the full run')
    if any(r['c_us']<=0 for r in data):
        raise ValueError('pulse must be positive')
    for voltage in sorted({r['Vbat_V'] for r in data}):
        group = [r for r in data if r['Vbat_V'] == voltage]
        masses = {r['mass_kg'] for r in group}
        if voltage <= 0 or len(masses) != 1 or next(iter(masses)) <= 0 or any(r['T_total_N'] < 0 for r in group):
            raise ValueError('invalid voltage/mass/force or mixed mass at fixed voltage')
        mass = next(iter(masses))
        slope, intercept = linear_fit([r['c_us'] for r in group], [r['T_total_N'] for r in group])
        if slope <= 0:
            raise ValueError('nonpositive thrust slope')
        hover = (mass*9.81-intercept)/slope
        if not min(r['c_us'] for r in group) <= hover <= max(r['c_us'] for r in group):
            raise ValueError('mg outside measured interval: refusing extrapolated hover')
        reports.append(dict(Vbat_V=voltage, mass_kg=mass, slope_N_per_us=slope,
                            c_hover_us=hover, k_c_us_per_m_s2=mass/slope,
                            force_fit_RMS_N=rms(r['T_total_N']-(slope*r['c_us']+intercept) for r in group),
                            c_interval_us=[min(r['c_us'] for r in group),max(r['c_us'] for r in group)]))
    return reports


def solve(matrix, rhs):
    """Tiny pivoted linear solver; reject singular/near singular fit geometry."""
    n = len(rhs)
    a = [list(row)+[value] for row,value in zip(matrix,rhs)]
    scale = max(abs(v) for row in matrix for v in row)
    if scale == 0:
        raise ValueError('fit geometry singular')
    for i in range(n):
        pivot = max(range(i,n), key=lambda j: abs(a[j][i]))
        if abs(a[pivot][i]) < scale*1e-8:
            raise ValueError('fit geometry near singular; use independent directions/axes')
        a[i],a[pivot] = a[pivot],a[i]
        divisor = a[i][i]
        a[i] = [v/divisor for v in a[i]]
        for j in range(n):
            if j != i:
                multiplier = a[j][i]
                a[j] = [v-multiplier*w for v,w in zip(a[j],a[i])]
    return [row[-1] for row in a]


def matrix_fit(inputs, targets):
    if not inputs:
        raise ValueError('missing fit segment')
    n = len(inputs[0])
    gram = [[sum(v[i]*v[j] for v in inputs) for j in range(n)] for i in range(n)]
    return [solve(gram,[sum(v[i]*y[axis] for v,y in zip(inputs,targets)) for i in range(n)]) for axis in range(2)]


def mv(matrix, vector):
    return [sum(a*b for a,b in zip(row,vector)) for row in matrix]


def xy_fit(data,still_rate_max,fixture_speed_tolerance):
    if min(still_rate_max,fixture_speed_tolerance)<0 or not math.isfinite(still_rate_max+fixture_speed_tolerance):
        raise ValueError('fixture tolerances must be finite and nonnegative, measured by user')
    segments = {r['segment'] for r in data}
    allowed = {'bias','fit_translation','fit_rotation','check_translation','check_rotation','check_static'}
    if not segments <= allowed:
        raise ValueError('unknown XY segment')
    stationary = [r for r in data if r['segment']=='bias']
    if not stationary:
        raise ValueError('missing stationary bias segment')
    for r in stationary:
        if max(abs(r[k]) for k in ('p_rad_s','q_rad_s','r_rad_s'))>still_rate_max or math.hypot(r['ref_vf_m_s'],r['ref_vl_m_s'])>fixture_speed_tolerance:
            raise ValueError('bias segment body must be stationary within declared rate/reference tolerances')
    bias = [sum(r[k] for r in stationary)/len(stationary) for k in ('raw_x','raw_y')]
    raw = lambda r: [(r[k]-b)*.01 for k,b in zip(('raw_x','raw_y'),bias)]
    rates = lambda r: [r[k] for k in ('p_rad_s','q_rad_s','r_rad_s')]
    if any(r['h_sensor_m'] <= 0 for r in data):
        raise ValueError('sensor height must be positive')
    translation = [r for r in data if r['segment']=='fit_translation']
    if any(max(abs(v) for v in rates(r)) > still_rate_max for r in translation):
        raise ValueError('translation fit requires no rotation')
    scale = matrix_fit([raw(r) for r in translation],
                       [[r[k]/r['h_sensor_m'] for k in ('ref_vf_m_s','ref_vl_m_s')] for r in translation])
    rotation = [r for r in data if r['segment']=='fit_rotation']
    for r in rotation:
        lever=cross(rates(r),[r[k] for k in ('sensor_x_m','sensor_y_m','sensor_z_m')])
        if math.hypot(r['ref_vf_m_s']+lever[0],r['ref_vl_m_s']+lever[1]) > fixture_speed_tolerance:
            raise ValueError('rotation fit requires optical origin fixed: ref CG velocity = -omega cross r')
    compensation = matrix_fit([rates(r) for r in rotation], [mv(scale,raw(r)) for r in rotation])
    trace=[]
    block_id=-1
    previous_segment=None
    for r in data:
        if r['segment']!=previous_segment:
            block_id+=1
            previous_segment=r['segment']
        if not r['segment'].startswith('check_'):
            continue
        u=mv(scale,raw(r)); kr=mv(compensation,rates(r))
        lever=cross(rates(r),[r[k] for k in ('sensor_x_m','sensor_y_m','sensor_z_m')])
        v=[r['h_sensor_m']*(u[i]-kr[i])-lever[i] for i in range(2)]
        trace.append(dict(t_s=r['t_s'],segment=r['segment'],block_id=block_id,
                          before_vf_m_s=r['h_sensor_m']*raw(r)[0],
                          before_vl_m_s=r['h_sensor_m']*raw(r)[1],
                          corrected_vf_m_s=v[0],corrected_vl_m_s=v[1],
                          ref_vf_m_s=r['ref_vf_m_s'],ref_vl_m_s=r['ref_vl_m_s']))
    checks={}
    for segment in sorted({r['segment'] for r in trace}):
        rr=[r for r in trace if r['segment']==segment]
        checks[segment]={'vector_error_RMS_m_s':rms(math.hypot(r['corrected_vf_m_s']-r['ref_vf_m_s'],r['corrected_vl_m_s']-r['ref_vl_m_s']) for r in rr),
                         'mean_corrected_vf_m_s':sum(r['corrected_vf_m_s'] for r in rr)/len(rr)}
    if not checks:
        raise ValueError('held-out check data required; fit residual alone is insufficient')
    return dict(flow_bias_raw=bias,S_flow=scale,K_rot=compensation,held_out=checks,
                declared_fixture_tolerances={'still_rate_max_rad_s':still_rate_max,'fixture_speed_tolerance_m_s':fixture_speed_tolerance}),trace


def write_csv(path, data):
    with Path(path).open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)


def svg_panel(x,y,w,h,title,xname,yname,series,xlim,ylim):
    """Editable SVG panel. Points are exact data, never smoothed/interpolated."""
    def txt(xx,yy,s,size=18,anchor='start'):
        return f'<text x="{xx}" y="{yy}" font-size="{size}" text-anchor="{anchor}">{escape(s)}</text>'
    left,top,width,height=x+68,y+58,w-92,h-180
    sx=lambda v:left+(v-xlim[0])*width/(xlim[1]-xlim[0])
    sy=lambda v:top+height-(v-ylim[0])*height/(ylim[1]-ylim[0])
    def tick(v,lim):
        span=lim[1]-lim[0]
        if span>=10 and abs(v)>=100:
            return f'{v:.0f}'
        return f'{v:.3f}'.rstrip('0').rstrip('.') if abs(v)<10 else f'{v:.2f}'.rstrip('0').rstrip('.')
    clip_id=f'plot_{x}_{y}'.replace('.','_')
    result=txt(x+6,y+26,title,21)+txt(x+7,y+49,yname,16)
    result+=f'<defs><clipPath id="{clip_id}"><rect x="{left}" y="{top}" width="{width}" height="{height}"/></clipPath></defs>'
    for i in range(5):
        xx=xlim[0]+(xlim[1]-xlim[0])*i/4
        yy=ylim[0]+(ylim[1]-ylim[0])*i/4
        result+=f'<path d="M{sx(xx):.2f},{top} V{top+height} M{left},{sy(yy):.2f} H{left+width}" stroke="#dbe1e6"/>'
        result+=txt(sx(xx),top+height+24,tick(xx,xlim),16,'middle')+txt(left-9,sy(yy)+5,tick(yy,ylim),16,'end')
    result+=txt(left+width/2,top+height+47,xname,17,'middle')
    legend_i=0
    for legend,color,points in series:
        result+=f'<polyline points="'+ ' '.join(f'{sx(a):.2f},{sy(b):.2f}' for a,b in points)+f'" fill="none" stroke="{color}" stroke-width="2.5" clip-path="url(#{clip_id})"/>'
        if len(points)==1:
            a,b=points[0]
            result+=f'<circle cx="{sx(a):.2f}" cy="{sy(b):.2f}" r="3" fill="{color}" clip-path="url(#{clip_id})"/>'
        if legend:
            yy=y+h-55+20*legend_i
            result+=f'<path d="M{x+12},{yy-5} h22" stroke="{color}" stroke-width="3"/>'+txt(x+42,yy,legend,16)
            legend_i+=1
    return result


def save_svg(path,title,panels,height=760):
    content=f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}"><rect width="1000" height="{height}" fill="white"/><g font-family="Arial,DejaVu Sans,sans-serif" fill="#172634"><text x="25" y="34" font-size="24">{escape(title)}</text>{panels}</g></svg>'
    Path(path).write_text(content,encoding='utf-8')


def trace_svg(kind,trace,metadata,plot_gap_max):
    if len(trace)<2 or trace[-1]['t_s']<=trace[0]['t_s']:
        raise ValueError('SVG needs at least two distinct increasing timestamps')
    if plot_gap_max<=0 or not math.isfinite(plot_gap_max):
        raise ValueError('plot gap threshold must be positive finite [s]')
    if kind=='height':
        panels=[('Độ cao đáy', 'h_bottom [m]', [('Reference','#172634','h_ref_m'),('Raw coi là đáy','#b66b16','raw_as_bottom_m'),('Observer','#2366bc','h_est_m')])]
    else:
        panels=[(f'Vận tốc {axis}',f'v_{axis} [m/s]', [('Reference','#172634',f'ref_{axis}_m_s'),('Trước map/bù','#b66b16',f'before_{axis}_m_s'),('Sau map/bù','#2366bc',f'corrected_{axis}_m_s')]) for axis in ('vf','vl')]
    body=''
    for i,(title,unit,channels) in enumerate(panels):
        # Separate held-out segments: joining across calibration gaps would invent a trajectory.
        blocks=[]
        for r in trace:
            if not blocks or r.get('block_id',0)!=blocks[-1][-1].get('block_id',0) or r.get('segment','height')!=blocks[-1][-1].get('segment','height') or r['t_s']-blocks[-1][-1]['t_s']>plot_gap_max:
                blocks.append([])
            blocks[-1].append(r)
        series=[]
        for legend,color,key in channels:
            for j,block in enumerate(blocks):
                points=[(r['t_s'],r[key]) for r in block]
                series.append((legend if j==0 else '',color,points))
        vals=[v for _,_,pp in series for _,v in pp]
        margin=max((max(vals)-min(vals))*.08,.001)
        # Legends are only three entries; each held-out segment is its own polyline.
        body+=svg_panel(15,i*345+50,970,340,title,'t [s]',unit,series,
                        (trace[0]['t_s'],trace[-1]['t_s']),(min(vals)-margin,max(vals)+margin))
    return f"{metadata['dataset_kind']} | {metadata['run_id']} | {metadata['config_id']} — offline fixture",body,60+345*len(panels)


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('kind', choices=['height','thrust','xy'])
    parser.add_argument('csv_path')
    parser.add_argument('--omega', type=float, help='height observer omega [1/s], trial value supplied by user')
    parser.add_argument('--gap-max-s',type=float, help='height stream explicit allowed sample gap [s]')
    parser.add_argument('--trace-out',help='new CSV trace for plotting; refuses to overwrite source')
    parser.add_argument('--svg-out',help='editable SVG from actual input values (height/xy only)')
    parser.add_argument('--still-rate-max-rad-s',type=float,help='XY stationary/translation rate tolerance from measured noise; no hardware default')
    parser.add_argument('--fixture-speed-tolerance-m-s',type=float,help='XY stationary/optical-pivot reference tolerance from reference uncertainty')
    parser.add_argument('--plot-gap-max-s',type=float,help='SVG polylines split above this recording gap; height may reuse --gap-max-s')
    args=parser.parse_args()
    try:
        if args.trace_out and args.svg_out and Path(args.trace_out).resolve()==Path(args.svg_out).resolve():
            raise ValueError('trace and SVG output paths must differ')
        for output in (args.trace_out,args.svg_out):
            if output and Path(output).resolve()==Path(args.csv_path).resolve():
                raise ValueError('output must differ from input')
        if args.kind=='height':
            if args.omega is None or args.gap_max_s is None:
                raise ValueError('height requires --omega and --gap-max-s; no hardware defaults')
            data=rows(args.csv_path,['t_s','range_m','ct','sensor_z_W_m','bottom_z_W_m','h_ref_m'],True)
            trace=height_trace(data,args.omega,args.gap_max_s)
            report={'sample_error_RMS_m':rms(r['h_est_m']-r['h_ref_m'] for r in trace),
                    'raw_as_bottom_mean_error_m':sum(r['raw_as_bottom_m']-r['h_ref_m'] for r in trace)/len(trace),
                    'corrected_raw_mean_error_m':sum(r['corrected_bottom_m']-r['h_ref_m'] for r in trace)/len(trace)}
        elif args.kind=='thrust':
            data=rows(args.csv_path,['Vbat_V','mass_kg','c_us','T_total_N']);report=thrust_fit(data);trace=[]
        else:
            if args.still_rate_max_rad_s is None or args.fixture_speed_tolerance_m_s is None:
                raise ValueError('xy requires measured --still-rate-max-rad-s and --fixture-speed-tolerance-m-s')
            data=rows(args.csv_path,['t_s','segment','h_sensor_m','raw_x','raw_y','ref_vf_m_s','ref_vl_m_s',
                                     'p_rad_s','q_rad_s','r_rad_s','sensor_x_m','sensor_y_m','sensor_z_m'],True)
            report,trace=xy_fit(data,args.still_rate_max_rad_s,args.fixture_speed_tolerance_m_s)
        svg=None
        for row in trace:
            row.update({key:data[0][key] for key in ('dataset_kind','run_id','config_id')})
        if args.svg_out:
            if not trace:
                raise ValueError('thrust has no temporal trace; use fixed-voltage report')
            plot_gap=args.plot_gap_max_s if args.plot_gap_max_s is not None else args.gap_max_s
            if plot_gap is None:
                raise ValueError('SVG requires explicit --plot-gap-max-s for xy')
            svg=trace_svg(args.kind,trace,data[0],plot_gap)
        if args.trace_out:
            if not trace:
                raise ValueError('thrust has no temporal trace')
            write_csv(args.trace_out,trace)
        if args.svg_out:
            save_svg(args.svg_out,*svg)
        print(json.dumps({'dataset_kind':data[0]['dataset_kind'],'run_id':data[0]['run_id'],
                          'config_id':data[0]['config_id'],'result':report,
                          'limits':'Offline fixture math; reference/time/uncertainty verified by user; no gain selection or flight PASS.'},ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,str(exc)+'\n')


if __name__=='__main__':
    main()
