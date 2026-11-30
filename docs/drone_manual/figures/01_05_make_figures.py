"""Recreate editable technical SVG figures for chapters 1–5; stdlib only."""
from pathlib import Path
import base64
from html import escape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BLUE, RED, GREEN = '#2366bc', '#d33535', '#188647'

def svg(name, height, content):
    head = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}">
<defs><marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0 0 L10 4 L0 8 Z" fill="context-stroke"/></marker></defs>
<rect width="1000" height="{height}" fill="white"/>
<style>text{{font-family:Arial,DejaVu Sans,sans-serif;font-size:22px;fill:#172634}}.title{{font-size:28px;font-weight:bold}}.small{{font-size:20px}}.box{{fill:#edf3f8;stroke:#63768a;stroke-width:2}}.wire{{fill:none;stroke:#34495e;stroke-width:3;marker-end:url(#arrow)}}</style>'''
    (HERE/name).write_text(head+content+'</svg>', encoding='utf-8')

def text(x,y,s,cls='',anchor='start',color=None):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}"'+(f' style="fill:{color}"' if color else '')+f'>{escape(s)}</text>'

def box(x,y,w,h,lines):
    out=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="box"/>'
    for i,s in enumerate(lines): out+=text(x+w/2,y+32+i*28,s,anchor='middle')
    return out

def arrow(x1,y1,x2,y2,color='#34495e',dash=False):
    return f'<path d="M{x1},{y1} L{x2},{y2}" class="wire" style="stroke:{color}"'+(' stroke-dasharray="8 6"' if dash else '')+'/>'

s=text(30,40,'Hệ thống đề xuất v1.0 — dữ liệu, lệnh và lực', 'title')
s+=box(30,95,280,145,['MPU: gia tốc, gyro','MTF: range + flow','BMP3xx: áp suất'])
s+=box(370,95,260,145,['Driver + timestamp','Calibration + gates','Ước lượng trạng thái'])
s+=box(690,95,280,145,['Vòng điều khiển','Giới hạn + allocator','Output ESC'])
s+=arrow(310,165,370,165)+arrow(630,165,690,165)
s+=box(690,305,280,115,['ESC → motor → cánh','Lực và moment','Khung chuyển động'])+arrow(830,240,830,305)
s+='<path d="M690,363 L170,363 L170,240" class="wire"/>'+text(385,350,'Chuyển động được cảm biến đo lại',anchor='middle')
s+=box(30,465,280,115,['Sender / người vận hành','ARM, TAKEOFF, LAND','KILL + heartbeat'])
s+=box(370,465,260,115,['Modes + health','Cho phép / chặn lệnh','Stop latched khi fatal'])
s+=arrow(310,520,370,520)+'<path d="M630,520 L660,520 L660,215 L690,215" class="wire"/>'
s+=text(35,635,'Nguồn pin → ESC; regulator đã đo → MCU và cảm biến.', 'small')
s+=text(35,665,'Đường tín hiệu có feedback; nguồn điện phải được kiểm riêng.', 'small')
svg('01_system.svg',700,s)

s=text(30,40,'Body FLU tại CG — nhìn từ trên, mũi hướng lên', 'title')
s+='<path d="M300,200 L700,600 M700,200 L300,600" stroke="#9faebe" stroke-width="28"/>'
for x,y,n,pos,rot,pin in [(300,200,1,'FL / trước trái','CW',26),(700,200,2,'FR / trước phải','CCW',13),(700,600,3,'BR / sau phải','CW',14),(300,600,4,'BL / sau trái','CCW',27)]:
    s+=f'<circle cx="{x}" cy="{y}" r="78" fill="#f4f6f8" stroke="#65798e" stroke-width="3"/>'
    s+=text(x,y-12,f'M{n} · {rot}',anchor='middle')+text(x,y+20,f'GPIO{pin}',anchor='middle')
    s+=text(x,y+105,pos,anchor='middle',cls='small')
    path=f'M{x-47},{y+33} A58,58 0 1,{1 if rot=="CW" else 0} {x+49},{y+31}'
    s+=f'<path d="{path}" class="wire"/>'
s+='<circle cx="500" cy="400" r="12" fill="#172634"/>'
s+=arrow(500,400,500,95,RED)+text(520,100,'+x: trước',color=RED)
s+=arrow(500,400,80,400,GREEN)+text(70,375,'+y: trái',color=GREEN)
s+='<circle cx="550" cy="440" r="18" fill="none" stroke="#2366bc" stroke-width="3"/><circle cx="550" cy="440" r="5" fill="#2366bc"/>'
s+=text(580,448,'+z: lên / ra khỏi trang',color=BLUE)+text(505,380,'CG')
s+=text(30,775,'Roll +: phải xuống. Pitch +: mũi xuống. Yaw +: CCW nhìn từ trên.')
s+=text(30,810,'Rotor CW tạo phản lực yaw CCW trên khung; kiểm chiều quay thật không cánh.', 'small')
svg('02_axes_rotors.svg',840,s)

s=text(30,40,'Ba mốc cao khác nhau — minh họa khung phẳng', 'title')
s+='<path d="M65,560 H940" stroke="#647586" stroke-width="5"/>'+text(70,600,'Sàn phẳng ngang: z = 0')
s+='<path d="M180,210 H780 M270,210 L270,480 M690,210 L690,480" stroke="#647586" stroke-width="14"/>'
s+='<circle cx="480" cy="210" r="10" fill="#172634"/>'+text(500,190,'CG: gốc body')
s+='<rect x="440" y="285" width="80" height="35" fill="#bfd0de" stroke="#34495e"/>'+text(535,310,'Optical origin: cảm biến nhìn xuống')
s+='<circle cx="480" cy="385" r="8" fill="#172634"/>'+text(530,392,'Điểm chuẩn đáy dưới tâm khung')
s+=arrow(480,320,480,560,BLUE)+text(495,520,'range: dọc tia')
s+=arrow(140,560,140,210,BLUE)+text(45,365,'z_CG',color=BLUE)
s+=arrow(850,560,850,320,BLUE)+text(865,430,'h_sensor',color=BLUE)
s+=arrow(790,560,790,385,BLUE)+text(610,540,'h_bottom',color=BLUE)
s+=arrow(395,320,395,385)+text(230,365,'d_sb đã đo')
s+=text(30,650,'Khung phẳng: h_bottom = range − d_sb; mục tiêu h_bottom = 0,90 m.')
s+=text(30,685,'Khi nghiêng: dùng R_WB và lever arm; hình này không theo tỉ lệ.', 'small')
s+=text(30,720,'Điểm chuẩn không nhất thiết là chân đáp thấp nhất; ghi h_bottom_ground thật.', 'small')
svg('02_height_datums.svg',755,s)

s=text(30,40,'Vòng ngoài đặt mục tiêu cho vòng trong', 'title')
for y,l in [(95,['Vị trí P','m → m/s']),(265,['Vận tốc PI','m/s → m/s²']),(435,['Góc P','rad → rad/s']),(605,['Rate PID','rad/s → µs'])]:
    s+=box(65,y,230,100,l)
s+=arrow(180,195,180,265)+arrow(180,365,180,435)+arrow(180,535,180,605)
s+=text(335,240,'Gia tốc ngang → tilt; az → collective')
s+=box(410,605,240,100,['Mixer / limits','Round / clamp / slew'])+arrow(295,655,410,655)
s+=box(720,605,230,100,['4 output cuối','ESC + airframe'])+arrow(650,655,720,655)
s+=box(720,95,230,100,['Cảm biến + estimator','p, v, góc, rate'])
s+='<path d="M835,605 L835,195" class="wire"/>'
for y in [145,315,485,655]:
    s+=f'<path d="M720,145 L680,145 L680,{y} L295,{y}" class="wire" stroke-dasharray="7 6"/>'
s+=box(385,770,290,90,['Inverse output cuối','AW bằng residual cùng đơn vị'])
s+='<path d="M835,705 L835,815 L675,815" class="wire"/>'
s+='<path d="M385,815 L30,815 L30,315 L65,315" class="wire"/>'
s+=text(30,920,'Minh họa cấu trúc: các vòng có dt riêng; feedback và AW không phải phép đo mới.', 'small')
svg('03_cascade_aw.svg',955,s)

s=text(30,40,'Bố trí minh họa — chưa có ảnh airframe hoàn thiện', 'title')
s+='<path d="M220,190 L650,620 M650,190 L220,620" stroke="#acb9c4" stroke-width="28"/>'
for x,y,n in [(220,190,1),(650,190,2),(650,620,3),(220,620,4)]:
    s+=f'<circle cx="{x}" cy="{y}" r="65" fill="#f4f6f8" stroke="#65798e" stroke-width="3"/>'+text(x,y+8,f'M{n}',anchor='middle')
s+=box(290,235,290,340,['Pin: dịch để cân CG','','ESP32: cố định + thoáng','','IMU: gần CG','','MTF: mặt dưới → sàn','','PDB/ESC: dây lực riêng'])
s+='<circle cx="435" cy="395" r="8" fill="#172634"/>'
s+=arrow(435,230,435,85,RED)+text(455,100,'Mũi / +x',color=RED)
s+=arrow(435,395,70,395,GREEN)+text(55,365,'+y',color=GREEN)
s+=box(710,150,260,170,['BMP3xx','Che thoáng áp','Tránh luồng cánh','Tránh nhiệt regulator'])
s+=box(710,385,260,170,['MTF nhìn xuống','Không che lens / tia','Đo r_sensor_B','Đo r_bottom_B'])
s+=text(40,755,'Không gắn cảm biến chỉ theo vị trí trên hình; đo axes, CG và field of view thật.', 'small')
svg('04_layout.svg',790,s)

for name,orig,title,notes in [
    ('04_bmp_identification.svg','BMP388.png','Ảnh repo BMP388.png: silkscreen đọc được BMP390', ['Ảnh không xác nhận module đang lắp là BMP390.','Xác minh chipID: BMP388 = 0x50; BMP390 = 0x60.','Dây màu/chú thích trong ảnh không chứng minh pinout cable thật.']),
    ('04_mtf_identification.svg','MTF01.png','Ảnh repo MTF01.png: nhãn MTF-01 V1.1', ['Không suy ra đây là MTF-01P từ tên biến firmware.','RXD/TXD trên ảnh là của cảm biến: nối TX sensor → RX MCU.','Kiểm model, firmware, thứ tự connector và mức logic trước cấp nguồn.'])]:
    data=base64.b64encode((ROOT/'main'/orig).read_bytes()).decode('ascii')
    s=text(25,40,title,'title')+f'<image x="30" y="65" width="940" height="610" href="data:image/png;base64,{data}" preserveAspectRatio="xMidYMid meet"/>'
    for i,n in enumerate(notes):s+=text(30,720+35*i,n,cls='small')
    svg(name,835,s)

s=text(30,40,'Nguồn có điều kiện — phải xác minh board/module thật', 'title')
s+=box(40,100,230,100,['Pin đã nhận dạng','Chemistry / cell / Vmax'])
s+=box(335,100,270,100,['Đầu ngắt + PDB','Đường dòng motor riêng'])+arrow(270,150,335,150,RED)
s+=box(700,85,260,130,['ESC 1–4: VBAT/GND','Motor 1–4','Cánh sau gate kiểm'])+arrow(605,150,700,150,RED)
s+=box(335,285,270,120,['Buck / BEC đã đo','Input/output/load','Nhiệt + ripple'])+arrow(470,200,470,285,RED)
s+=box(700,285,260,145,['Rail 5V sạch','MTF nếu model yêu cầu','ESP VIN: nếu đúng','board cho phép'])+arrow(605,345,700,345,RED)
s+=box(335,490,270,145,['Regulator 3V3','đã xác minh','Current budget','Pull-up logic 3V3'])+arrow(470,405,470,490,RED)
s+=box(700,490,260,120,['IMU / BMP / OLED','Theo breakout thật','Không suy VIN từ chip'])+arrow(605,550,700,550,RED)
s+=box(40,490,230,120,['Giám sát pin đề xuất','Divider → GPIO34','ADC1; ratio đã đo'])+'<path d="M150,200 L150,490" class="wire" style="stroke:#d33535"/>'
s+='<path d="M40,660 H960" stroke="#172634" stroke-width="5"/>'+text(40,700,'GND chung có đường hồi chủ ý; dòng ESC không qua dây GND cảm biến.')
s+=text(40,740,'Không ghép nhiều +5V BEC; kiểm USB cấp ngược; VBAT không vào 3V3.', 'small')
svg('05_power.svg',775,s)

s=text(30,40,'Tín hiệu theo pin map source — mức logic 3V3', 'title')
s+=box(360,95,300,565,['ESP32 classic','','GPIO32 SDA / 33 SCL','','GPIO21 SDA / 22 SCL','','GPIO19 RX1 / 23 TX1','','GPIO26 / 13 / 14 / 27','','GPIO34 ADC1 (đề xuất)','','USB UART0 RX3 / TX1'])
s+=box(35,145,250,100,['MPU đúng chip','I2C0; AD0 xác minh'])+arrow(285,190,360,190,BLUE)
s+=box(35,310,250,125,['BMP3xx + OLED','I2C1 AUX','Địa chỉ không trùng'])+arrow(285,345,360,345,BLUE)
s+=box(725,150,240,125,['MTF','TX → RX19','RX ← TX23'])+arrow(725,200,660,200,BLUE)+arrow(660,240,725,240,BLUE)
s+=box(725,365,240,150,['ESC signal + GND','M1: 26; M2: 13','M3: 14; M4: 27','PWM 200Hz có điều kiện'])+arrow(660,440,725,440,BLUE)
s+=box(35,510,250,100,['Divider đã tính','Không đưa VBAT vào ADC'])+arrow(285,555,360,555,BLUE)
s+=text(35,725,'GPS16/17/4 có trong tài liệu cũ, chưa có driver: không nối làm navigation baseline.', 'small')
s+=text(35,760,'Số chân là GPIO, không phải số thứ tự pad. Kiểm silk board trước nối dây.', 'small')
svg('05_signals.svg',795,s)
print('Created 9 SVG figures for chapters 1–5.')
