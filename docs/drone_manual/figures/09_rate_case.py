"""Reproducible teaching traces; synthetic one-axis plant, not a drone model.

Run with Python stdlib. Outputs an editable SVG, complete 250 Hz CSV and metrics.
"""
from pathlib import Path
from html import escape
import csv
import json
import math

ROOT = Path(__file__).resolve().parent
DT = 0.004
STEP_TIME = 0.100
STEP = 0.5
CASES = (("A: P=65, D=0", 65., 0.), ("B: P=125, D=0", 125., 0.),
         ("C: P=125, D=0,5", 125., 0.5), ("D: P=125, D=2", 125., 2.))
COLORS = ("#64748b", "#dc2626", "#15803d", "#7c3aed")


def simulate(kp, kd):
    # dot(omega) = k*u_applied - b*omega. Delay is exactly four rate ticks.
    # D acts on measured rate, with tau_D=8 ms and exact EMA alpha.
    omega, previous, derivative = 0., 0., 0.
    delayed = [0.] * 4
    rows = []
    for i in range(500):
        t = i * DT
        target = STEP if t >= STEP_TIME else 0.
        noise = .006 * math.sin(2*math.pi*65*t) + .003 * math.sin(2*math.pi*100*t)
        measured = omega + noise
        derivative += -math.expm1(-DT/.008) * ((measured-previous)/DT-derivative)
        previous = measured
        p_term, d_term = kp*(target-measured), -kd*derivative
        requested = p_term + d_term
        final = max(-80., min(80., requested))
        rows.append(dict(t_s=t, sp_rad_s=target, rate_rad_s=omega,
                         raw_rate_rad_s=measured, P_us=p_term, D_us=d_term,
                         request_us=requested, final_us=final, residual_us=final-requested))
        applied = delayed.pop(0)
        delayed.append(final)
        omega += DT*(.3*applied-.5*omega)
    return rows


def rms(values):
    return math.sqrt(sum(v*v for v in values)/len(values))


def metrics(rows):
    def crossing(fraction):
        return next(r["t_s"] for r in rows if r["t_s"] >= STEP_TIME and r["rate_rad_s"] >= STEP*fraction)
    quiet = [r for r in rows if 1.2 <= r["t_s"] < 2.]
    mean_final = sum(r["final_us"] for r in quiet)/len(quiet)
    return dict(rise_10_90_ms=1000*(crossing(.9)-crossing(.1)),
                overshoot_pct=max(0., 100*(max(r["rate_rad_s"] for r in rows)/STEP-1)),
                D_rms_us=rms([r["D_us"] for r in quiet]),
                final_ripple_rms_us=rms([r["final_us"]-mean_final for r in quiet]),
                limited_samples=sum(abs(r["residual_us"]) > 1e-9 for r in rows),
                tracking_rms_rad_s=rms([r["rate_rad_s"]-STEP for r in quiet]))


def svg(traces):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="725" viewBox="0 0 1000 725">',
           '<rect width="1000" height="725" fill="white"/>',
           '<g font-family="Arial, DejaVu Sans, sans-serif" font-size="23" fill="#172033">']
    def text(x,y,s,size=23,color="#172033"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(s)}</text>')
    text(28,36,"Hình 9.2 — Đổi P/D: nhanh hơn, bớt vọt, hay thêm nhiễu?",28)
    text(28,73,"Minh họa bằng plant một trục giả định; dữ liệu 250 Hz, không phải log bay.",23)
    for i,((label,_,_),color) in enumerate(zip(CASES,COLORS)):
        text(40+240*i,112,label,23,color)
    # Panel 1: full step, panel 2: short steady D trace, panel 3: final moment ripple.
    panels = (("rate_rad_s",0.,.6,-.03,.63,150,315,"Tốc độ quay [rad/s]",(0.,.2,.4,.6)),
              ("D_us",1.2,1.32,-3.,3.,380,490,"D term [µs] — sau khi ổn định",(1.2,1.24,1.28,1.32)),
              ("final_us",1.2,1.32,-4.,6.,555,665,"Lệnh moment cuối [µs]",(1.2,1.24,1.28,1.32)))
    for key,t0,t1,y0,y1,top,bottom,label,ticks in panels:
        left,right=100,950
        sx=lambda t:left+(right-left)*(t-t0)/(t1-t0)
        sy=lambda v:bottom-(bottom-top)*(v-y0)/(y1-y0)
        text(30,top-12,label)
        for fraction in (0.,.5,1.):
            value=y0+fraction*(y1-y0);yy=sy(value)
            out.append(f'<line x1="{left}" y1="{yy}" x2="{right}" y2="{yy}" stroke="#dbe3ed"/>')
            text(32,yy+7,f"{value:.2f}".replace('.',','),20)
        for tick in ticks:
            xx=sx(tick)
            out.append(f'<line x1="{xx}" y1="{top}" x2="{xx}" y2="{bottom}" stroke="#e2e8f0"/>')
            text(xx-22,bottom+25,f"{tick:.2f}".replace('.',','),20)
        for rows,color in zip(traces,COLORS):
            points=' '.join(f'{sx(r["t_s"]):.2f},{sy(r[key]):.2f}' for r in rows if t0<=r['t_s']<=t1)
            out.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        if key=="rate_rad_s":
            out.append(f'<polyline points="{left},{sy(0)} {sx(.1)},{sy(0)} {sx(.1)},{sy(.5)} {right},{sy(.5)}" fill="none" stroke="#172033" stroke-width="2" stroke-dasharray="7 5"/>')
            text(690,top+27,"Nét đứt: mục tiêu 0,5 rad/s",20)
    text(470,714,"Thời gian [s]; cửa sổ dưới: 120 ms",20)
    out.append('</g></svg>')
    return '\n'.join(out)


if __name__ == "__main__":
    traces=[simulate(kp,kd) for _,kp,kd in CASES]
    result={label:metrics(rows) for (label,_,_),rows in zip(CASES,traces)}
    payload=dict(synthetic=True, dt_s=DT, step_time_s=STEP_TIME, step_rad_s=STEP,
                 plant_k_rad_s2_per_us=.3, plant_b_per_s=.5, actuator_delay_s=.016,
                 D_filter_tau_s=.008, moment_bounds_us=[-80,80], Ki=0,
                 quiet_window_s=[1.2,2.0], sample_count_per_case=500, metrics=result)
    (ROOT/'09_rate_metrics.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (ROOT/'09_rate_traces.csv').open('w',encoding='utf-8',newline='') as stream:
        fields=['case']+list(traces[0][0])
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for (label,_,_),rows in zip(CASES,traces):
            for row in rows: writer.writerow(dict(case=label,**row))
    (ROOT/'09_rate_tuning.svg').write_text(svg(traces),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
