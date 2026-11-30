"""Reproduce three compact SVGs and synthetic fixture CSVs for manual v1.1.

No airframe dynamics simulator or flight record. Uses exact formula datasets,
reference AlphaBeta replay and least-squares fits from tuning_workbench.
"""
from pathlib import Path
import math
import sys

HERE=Path(__file__).resolve().parent
EXAMPLES=HERE.parent/'examples'
sys.path.insert(0,str(EXAMPLES))
from tuning_workbench import height_trace, thrust_fit, xy_fit, write_csv, svg_panel, save_svg

META=dict(dataset_kind='synthetic',run_id='TUNING_DEMO',config_id='NO_FLIGHT_CONFIG')
BLUE,AMBER,BLACK,GREEN='#2366bc','#b66b16','#172634','#188647'
height=[]
for i in range(701):
    t=i*.01
    ref=.9 if t<1 else .9+.04*math.sin(2*math.pi*.7*(t-1))
    noise=.003*math.sin(2*math.pi*17*t)
    height.append(dict(META,t_s=t,range_m=ref+.08+noise,ct=1,sensor_z_W_m=-.02,bottom_z_W_m=-.10,h_ref_m=ref))
write_csv(EXAMPLES/'tuning_height.csv',height)
slow=height_trace(height,4,.02);fast=height_trace(height,20,.02)
thrust=[]
for voltage,hover,slope in [(11.4,1450,.030),(10.8,1462,.027)]:
    for dc in (-10,0,10):
        thrust.append(dict(META,Vbat_V=voltage,mass_kg=.6,c_us=hover+dc,T_total_N=.6*9.81+slope*dc))
write_csv(EXAMPLES/'tuning_thrust.csv',thrust)
fits=thrust_fit(thrust)

def panel(col,row,title,xname,yname,series,xlim,ylim):
    return svg_panel(15+col*490,55+row*345,480,340,title,xname,yname,series,xlim,ylim)

body=panel(0,0,'A. Sửa mốc đáy, giữ nguyên gain','t [s]','h [m]',
           [('Thước tổng hợp',BLACK,[(r['t_s'],r['h_ref_m']) for r in slow]),
            ('Raw bị coi là đáy',AMBER,[(r['t_s'],r['raw_as_bottom_m']) for r in slow]),
            ('Đã sửa geometry',BLUE,[(r['t_s'],r['corrected_bottom_m']) for r in slow])],(0,7),(.84,1.04))
body+=panel(1,0,'B. Cùng raw: đổi bộ ước lượng','t [s]','h_bottom [m]',
            [('Reference',BLACK,[(r['t_s'],r['h_ref_m']) for r in slow]),('ω_z = 4 1/s',AMBER,[(r['t_s'],r['h_est_m']) for r in slow]),
             ('ω_z = 20 1/s',BLUE,[(r['t_s'],r['h_est_m']) for r in fast])],(1,4),(.85,.95))
body+=panel(0,1,'C. Đo tổng thrust ở V cố định','c [µs]','T_total [N]',
            [('11,4 V; slope 0,030',BLUE,[(r['c_us'],r['T_total_N']) for r in thrust if r['Vbat_V']==11.4]),
             ('10,8 V; slope 0,027',AMBER,[(r['c_us'],r['T_total_N']) for r in thrust if r['Vbat_V']==10.8]),
             ('mg = 5,886 N',BLACK,[(1440,5.886),(1472,5.886)])],(1440,1472),(5.5,6.25))
body+=panel(1,1,'D. Đổi lệnh theo mô hình thrust','az [m/s²]','c [µs]',
            [('Dùng nhầm model 11,4 V',AMBER,[(a,1450+20*a) for a in (-.2,0,.2)]),
             ('Fit tại 10,8 V',BLUE,[(a,1462+(.6/.027)*a) for a in (-.2,0,.2)])],(-.2,.2),(1445,1470))
save_svg(HERE/'10_tuning_height_thrust.svg','DỮ LIỆU MÔ PHỎNG — mốc đáy, bộ ước lượng và lực đẩy',body,755)

xy=[]
# S=[[0,1.25],[-1,0]]; K=[[0,.5,0],[.4,0,0]]. Raw bias (1,-2).
# Sensor 5 cm forward from CG. Fit rotation pivots at optical origin;
# check rotation pivots at CG, hence sensor velocity = omega cross r.
def add(segment,h,ref,rates,drift=0):
    p,q,r=rates
    lever=(0,.05*r)
    vf,vl=ref
    uf=(vf+lever[0])/h+.5*q+drift/h
    ul=(vl+lever[1])/h+.4*p
    xy.append(dict(META,t_s=len(xy)*.02,segment=segment,h_sensor_m=h,raw_x=1-100*ul,raw_y=-2+80*uf,
                   ref_vf_m_s=vf,ref_vl_m_s=vl,p_rad_s=p,q_rad_s=q,r_rad_s=r,
                   sensor_x_m=.05,sensor_y_m=0,sensor_z_m=-.02))
for _ in range(20):add('bias',.8,(0,0),(0,0,0))
for h in (.8,1.):
    for v in (-.2,.2):
        add('fit_translation',h,(v,0),(0,0,0));add('fit_translation',h,(0,v),(0,0,0))
for axis in range(3):
    for sign in (-1,1):
        rates=[0,0,0];rates[axis]=sign*.4
        # Full omega cross (0.05,0,-0.02), so CG = -lever at fixed optical origin.
        p,q,r=rates;add('fit_rotation',.8,(.02*q,-.05*r-.02*p),rates)
for i in range(101):
    v=.2*math.sin(2*math.pi*i/100)
    add('check_translation',.8,(v,0),(0,0,0))
for i in range(101):
    q=.4*math.sin(2*math.pi*i/100)
    # Sensor x/z lever handled in add via corrected full cross below.
    add('check_rotation',.8,(0,0),(0,q,0))
for _ in range(51):add('check_static',.8,(0,0),(0,0,0),.003)
# Correct raw for full r_sensor cross: add had only yaw term; x=-.02*q,y=.05*r+.02*p.
for row in xy:
    row['raw_y']+=80*(-.02*row['q_rad_s'])/row['h_sensor_m']
    row['raw_x']-=100*(.02*row['p_rad_s'])/row['h_sensor_m']
write_csv(EXAMPLES/'tuning_xy.csv',xy)
xyreport,checks=xy_fit(xy,1e-8,1e-6)
tr=[r for r in checks if r['segment']=='check_translation'];rot=[r for r in checks if r['segment']=='check_rotation']
body=panel(0,0,'A. Tịnh tiến: sai map / scale','t đoạn [s]','v_forward [m/s]',
           [('Reference',BLACK,[(r['t_s']-tr[0]['t_s'],r['ref_vf_m_s']) for r in tr]),
            ('Trước: dùng raw_y',AMBER,[(r['t_s']-tr[0]['t_s'],.8*(xy[34+i]['raw_y']+2)*.01) for i,r in enumerate(tr)]),
            ('Sau S_flow',BLUE,[(r['t_s']-tr[0]['t_s'],r['corrected_vf_m_s']) for r in tr])],(0,2),(-.23,.23))
body+=panel(1,0,'B. Quay quanh CG: bù K + lever','t đoạn [s]','v_forward [m/s]',
            [('Reference CG = 0',BLACK,[(r['t_s']-rot[0]['t_s'],0) for r in rot]),
             ('Sau S, chưa bù quay',AMBER,[(r['t_s']-rot[0]['t_s'],.8*.5*xy[135+i]['q_rad_s']-.02*xy[135+i]['q_rad_s']) for i,r in enumerate(rot)]),
             ('Sau K + lever',BLUE,[(r['t_s']-rot[0]['t_s'],r['corrected_vf_m_s']) for r in rot])],(0,2),(-.2,.2))
body+=panel(0,1,'C. Bias dư đổi thời lượng local','t [s]','Sai số vị trí [m]',
            [('Bias trước 0,010 m/s',AMBER,[(t,.01*t) for t in range(31)]),
             ('Bias sau 0,003 m/s',BLUE,[(t,.003*t) for t in range(31)]),
             ('Budget còn 0,070 m',BLACK,[(0,.07),(30,.07)])],(0,30),(0,.32))
body+=panel(1,1,'D. Đổi position gain không sửa bias','t [s]','e_est − e_ref [m]',
            [('Config A: bias dư 0,003',BLUE,[(t,.003*t) for t in range(31)]),
             ('Config B: cùng phép đo',AMBER,[(t,.003*t) for t in range(31)])],(0,30),(0,.1))
save_svg(HERE/'11_tuning_xy.svg','DỮ LIỆU MÔ PHỎNG — kiểm tịnh tiến, quay và bias dư',body,755)

# Rollback dataset: three separate synthetic steady records, same target.
# Analytic sinusoidal reference error, delayed estimate and known constraints.
rollback=[]
for name,amp,lag,sat_end in [('A',.04,.02,0),('B',.07,.06,.9),('A_RETURN',.04,.02,0)]:
    for i in range(501):
        t=i*.01;err=amp*math.sin(2*math.pi*.8*t)
        sat=int(name=='B' and t<=sat_end)
        rollback.append(dict(dataset_kind='synthetic',run_id=name,config_id='A' if name!='B' else 'B',t_s=t,h_sp_m=.9,
                             h_ref_m=.9+err,h_est_m=.9+amp*math.sin(2*math.pi*.8*(t-lag)),
                             c_request_us=1450+30*err/amp,c_effective_us=1450+30*err/amp-18*sat,saturation=sat))
write_csv(EXAMPLES/'tuning_rollback.csv',rollback)
series=[(name,color,[(r['t_s'],r['h_ref_m']-.9) for r in rollback if r['run_id']==name]) for name,color in [('A',BLUE),('B',AMBER),('A_RETURN',GREEN)]]
body=svg_panel(15,55,970,345,'A. Cùng cửa sổ: bước B phải hoàn tác','t [s]','h_ref − h_sp [m]',series,(0,5),(-.08,.08))
body+=panel(0,1,'B. Estimator B đi sau reference','t [s]','h_bottom [m]',
            [('Reference B',BLACK,[(r['t_s'],r['h_ref_m']) for r in rollback if r['run_id']=='B']),
             ('Estimate B trễ 60 ms',AMBER,[(r['t_s'],r['h_est_m']) for r in rollback if r['run_id']=='B'])],(0,1.5),(.82,.98))
body+=panel(1,1,'C. Final B thiếu request','t [s]','c_eff − c_request [µs]',
            [('A / A_RETURN: 0',BLUE,[(0,0),(5,0)]),('B: −18 µs tới 0,90 s',AMBER,[(r['t_s'],r['c_effective_us']-r['c_request_us']) for r in rollback if r['run_id']=='B'])],(0,5),(-20,2))
save_svg(HERE/'12_tuning_rollback.svg','DỮ LIỆU MÔ PHỎNG — A → B → A_RETURN; đọc log để hoàn tác',body,755)
print('Created 3 editable SVGs and 4 synthetic tuning_ CSVs.')
print('Thrust:',fits)
print('XY:',xyreport)
