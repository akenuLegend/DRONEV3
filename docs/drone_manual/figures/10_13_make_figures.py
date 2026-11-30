"""Generate editable SVG tutorial plots and a clearly synthetic metric CSV.

Equations below are illustrative response curves, not an airframe model or PID
simulation. No plot/CSV is a measured flight record. Standard library only.
"""
from pathlib import Path
from html import escape
import csv
import math

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent/'examples'
RED, GREEN, BLUE = '#d33535', '#188647', '#2366bc'

def label(x,y,content,size=22,color='#172634',anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(content)}</text>'

def save(name,h,body):
    src=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}">
<defs><marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0 0 L10 4 L0 8 Z" fill="#34495e"/></marker></defs>
<rect width="1000" height="{h}" fill="white"/>
<g font-family="Arial,DejaVu Sans,sans-serif">{body}</g></svg>'''
    (HERE/name).write_text(src,encoding='utf-8')

def box(x,y,w,h,lines):
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#edf3f8" stroke="#63768a" stroke-width="2"/>'
    return s+''.join(label(x+w/2,y+32+29*i,l,anchor='middle') for i,l in enumerate(lines))

def arrow(x1,y1,x2,y2):
    return f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="#34495e" stroke-width="3" marker-end="url(#a)"/>'

def plot(title,xlim,ylim,xname,yname,series,notes,name):
    x0,y0,w,h=120,140,810,440
    sx=lambda x:x0+(x-xlim[0])/(xlim[1]-xlim[0])*w
    sy=lambda y:y0+h-(y-ylim[0])/(ylim[1]-ylim[0])*h
    s=label(30,40,title,28)+label(30,80,'MINH HỌA — dữ liệu mô phỏng; đường cong học cơ chế, không là log bay.',20)
    s+=label(35,117,yname,22)
    for i in range(6):
        x=xlim[0]+(xlim[1]-xlim[0])*i/5
        y=ylim[0]+(ylim[1]-ylim[0])*i/5
        s+=f'<path d="M{sx(x)},{y0} V{y0+h} M{x0},{sy(y)} H{x0+w}" stroke="#dbe1e6" stroke-width="1"/>'
        s+=label(sx(x),y0+h+30,f'{x:g}',20,anchor='middle')+label(x0-15,sy(y)+7,f'{y:.2f}',20,anchor='end')
    s+=f'<path d="M{x0},{y0} V{y0+h} H{x0+w}" fill="none" stroke="#647586" stroke-width="3"/>'
    s+=label(x0+w/2,640,xname,22,anchor='middle')
    for i,(legend,color,points) in enumerate(series):
        s+=f'<polyline points="{" ".join(f"{sx(x):.2f},{sy(y):.2f}" for x,y in points)}" fill="none" stroke="{color}" stroke-width="4"/>'
        yy=685+33*i
        s+=f'<path d="M40,{yy-7} H85" stroke="{color}" stroke-width="4"/>'+label(100,yy,legend,22)
    offset=700+33*len(series)
    for i,n in enumerate(notes):s+=label(35,offset+i*32,n,20)
    save(name,offset+len(notes)*32+25,s)

s=label(30,40,'Vòng đứng: điều khiển đáy, ước lượng tại CG',28)
s+=box(30,100,270,150,['Range + q cùng sample','r_sensor_B đã đo','z_CG_measure','Sàn ngang; gate geometry'])
s+=box(370,100,270,150,['Observer z_CG / vz_CG','Sample mới, dt_m thật','Range primary','Baro align / fallback'])
s+=box(710,100,260,150,['Derived h_bottom','r_bottom_B đã đo','v_rot_bottom','So thước độc lập'])
s+=arrow(300,175,370,175)+arrow(640,175,710,175)
s+=box(710,350,260,145,['h_sp đáy 0,90 m','Height P →','vz_bottom_sp','Caps + trajectory'])+arrow(840,250,840,350)
s+=box(370,350,270,145,['vz_CG_sp =','vz_bottom_sp','− v_rot_bottom','Velocity PI → az_CG'])+arrow(710,410,640,410)
s+=box(30,350,270,145,['c_hover(V), k_c đo','Tilt compensation','Collective raw'])+arrow(370,410,300,410)
s+=box(30,580,270,120,['Allocator + output','4 final pulses','Inverse c_eff'])+arrow(165,495,165,580)
s+=box(370,580,270,120,['az_feedback từ c_eff','Proxy theo local model','AW velocity đúng units'])+arrow(300,640,370,640)+arrow(505,580,505,495)
s+=box(710,580,260,120,['Góc/rates khỏe','Modes + stop policy','Touchdown: chỉ giảm'])
s+=label(35,770,'ARM capture mốc một lần; liftoff preserve observer; ramp setpoint từ height hiện tại.',20)
s+=label(35,805,'az_feedback không là gia tốc thật; tham số thrust/lag/noise còn cần đo.',20)
save('10_height_loop.svg',835,s)

times=[i*.02 for i in range(251)]
truth=lambda t:.9+.04*math.sin(2*math.pi*.7*t)*math.exp(-.5*t)
fast=[]; slow=[]; a=.9; b=.9
for t in times:
    val=truth(t); a+=.25*(val-a); b+=.035*(val-b)
    fast.append((t,a));slow.append((t,b))
plot('Lọc có thể che và làm trễ một đáp ứng cao độ',(0,5),(.84,.96),'Thời gian [s]','h_bottom [m]',
     [('Reference minh họa', '#172634',[(t,truth(t)) for t in times]),('Ước lượng ít lag', BLUE,fast),('Ước lượng nhiều lag', '#bb731b',slow)],
     ['Đánh giá noise cùng với lệch thời điểm/peak so reference; không chỉ xem đường mượt.','Nếu tăng gain mà ringing mạnh hơn: kiểm lag trước, quay lại gate observer.'],'10_lag_response.svg')

s=label(30,40,'Flow → velocity CG → odometry W; origin giữ một lần',28)
for x,y,lines in [(35,115,['Raw flow + range','Cùng frame/time','Status / quality gates']),(365,115,['Bias + S_flow','K_rot * omega_B','Bù quay đã kiểm']),(695,115,['Scale h_sensor','Trừ omega × r_sensor','v_CG_B_xy [m/s]']),
                  (695,350,['LPF sample mới','Rz(psi): B → W','Không hard deadband']),(365,350,['Trapezoid hai samples','Gap lớn → unknown','Không clamp p làm mốc']),(35,350,['p_W / v_W / bounds','Origin tại ARM','Không reset first hold'])]:
    s+=box(x,y,270,140,lines)
s+=arrow(305,185,365,185)+arrow(635,185,695,185)+arrow(830,255,830,350)+arrow(695,420,635,420)+arrow(365,420,305,420)
s+=box(35,590,270,120,['Position P → v_sp','Velocity PI → a_W','Cap norm + slew'])
s+=box(365,590,270,120,['Rz(−psi): W → level B','a_f → pitch + mũi xuống','a_l → roll −'])
s+=box(695,590,270,120,['Angle / rate / allocator','AW + authority loss','Bad flow → level + LAND'])
s+=arrow(170,490,170,590)+arrow(305,650,365,650)+arrow(635,650,695,650)
s+=label(35,780,'x đỏ: trước ARM; y xanh lá: trái ARM; z xanh dương: lên.',20)
s+=label(35,815,'S_flow/K_rot/latency/drift phải đo; schema host không là firmware anchored hoàn chỉnh.',20)
save('11_xy_pipeline.svg',845,s)

tt=[i*.1 for i in range(301)]
plot('Bias nhỏ tạo drift lớn qua thời gian',(0,30),(0,.32),'Thời gian giữ local [s]','Sai số vị trí [m]',
     [('Bias x 0,01 m/s',RED,[(t,.01*t) for t in tt]),('Bias y 0,003 m/s',GREEN,[(t,.003*t) for t in tt]),('Budget minh họa 0,10 m','#647586',[(t,.1) for t in tt])],
     ['Không có anchor: tăng PID không cung cấp một phép đo absolute position.','Budget bị vượt phải giảm thời lượng/local envelope hoặc bổ sung anchor đã kiểm.'],'11_bias_drift.svg')

tt=[i*.01 for i in range(501)]
step=lambda t:0 if t<.5 else .2
response=lambda t,z,w:0 if t<.5 else .2*(1-math.exp(-z*w*(t-.5))*(math.cos(w*math.sqrt(1-z*z)*(t-.5))+z/math.sqrt(1-z*z)*math.sin(w*math.sqrt(1-z*z)*(t-.5))))
plot('Nhìn step response để chọn bước tuning kế tiếp',(0,5),(0,.32),'Thời gian [s]','Rate [rad/s]',
     [('Setpoint nhỏ minh họa','#172634',[(t,step(t)) for t in tt]),('Tracking có damping',RED,[(t,response(t,.75,5)) for t in tt]),('Ringing: dừng tăng P','#bb731b',[(t,response(t,.18,7)) for t in tt])],
     ['Curves dùng mô hình bậc hai học cơ chế, không mô hình drone hay gains bay.','So rise/overshoot/ringing + D noise + final residual; một đường không đủ chẩn đoán.'],'12_step_decisions.svg')

tt=[i*.02 for i in range(401)]
raw_bad=[];raw_aw=[];cap=[]
for t in tt:
    if t<3: bad=1+.5*t; good=1+.12*(1-math.exp(-2*t)); lim=1
    else: bad=max(0,1.5-.35*(t-3));good=.1*math.exp(-3*(t-3));lim=0
    raw_bad.append((t,bad));raw_aw.append((t,good));cap.append((t,lim))
plot('Demand đã windup còn kéo dài sau đổi mục tiêu',(0,8),(0,2.6),'Thời gian [s]','Lệnh chuẩn hóa [không đơn vị]',
     [('Demand thiếu AW','#bb731b',raw_bad),('Demand có tháo I',BLUE,raw_aw),('Output giới hạn minh họa','#172634',cap)],
     ['Đường vẽ là kịch bản giả định để giải thích residual, không chạy PID airframe.','Nếu final khác request lâu: tìm constraint/units/thrust trước tăng integral.'],'13_windup.svg')

EXAMPLES.mkdir(exist_ok=True)
columns=['schema_version','units','dataset_kind','run_id','config_id','t_s','ref_source','ref_independent','ref_uncertainty_h_m','ref_uncertainty_xy_m',
         'h_sp_m','h_est_m','h_ref_m','x_sp_m','y_sp_m','x_est_m','y_est_m','x_ref_m','y_ref_m','range_age_s','flow_age_s','imu_age_s',
         'flow_valid','range_valid','saturation','c_request_us','c_effective_us','stop_commanded','pwm_at_stop']
with (EXAMPLES/'illustrative_log.csv').open('w',encoding='utf-8',newline='') as f:
    out=csv.DictWriter(f,fieldnames=columns);out.writeheader()
    for i in range(2001):
        t=i*.02
        if 17<t<17.14:continue
        href=.9+.055*math.exp(-.18*t)*math.sin(2*math.pi*.6*t)
        xref=.0025*t+.035*math.sin(.55*t);yref=.02*math.cos(.4*t)
        sat=int(10<=t<=12.5);flowgood=int(not 22<=t<=22.18)
        request=1450+35*math.sin(.6*t)
        row=dict(schema_version='drone_manual_log_v1',units='SI_m_s_rad_us',dataset_kind='synthetic',run_id='ILLUSTRATION_001',config_id='NO_FLIGHT_CONFIG',
                 t_s=f'{t:.3f}',ref_source='synthetic_truth',ref_independent=1,ref_uncertainty_h_m=0,ref_uncertainty_xy_m=0,h_sp_m=.9,
                 h_est_m=f'{href+.008*math.sin(2*t):.6f}',h_ref_m=f'{href:.6f}',x_sp_m=0,y_sp_m=0,x_est_m=f'{xref+.001*t:.6f}',y_est_m=f'{yref-.0004*t:.6f}',
                 x_ref_m=f'{xref:.6f}',y_ref_m=f'{yref:.6f}',range_age_s=.008,flow_age_s=.22 if not flowgood else .009,imu_age_s=.001,
                 flow_valid=flowgood,range_valid=1,saturation=sat,c_request_us=f'{request:.3f}',c_effective_us=f'{request-18*sat:.3f}',
                 stop_commanded=int(t>=39.98),pwm_at_stop=int(t>=40))
        if t>=40:row['c_effective_us']=1000
        out.writerow(row)
print('Created 6 SVG figures and synthetic illustrative_log.csv.')
