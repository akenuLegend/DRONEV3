"""Editable stdlib SVG source for chapters 6-9. Run from any directory."""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent


class Figure:
    def __init__(self, title, height):
        self.height = height
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}">',
                      '<rect width="1000" height="100%" fill="#ffffff"/>',
                      '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="#334155"/></marker></defs>',
                      '<g font-family="Arial, DejaVu Sans, sans-serif" font-size="23" fill="#172033">']
        self.text(35, 42, title, 28, weight='bold')

    def text(self, x, y, text, size=23, color='#172033', weight='normal'):
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(text)}</text>')

    def box(self, x, y, width, lines, color='#e8f0fb'):
        height = len(lines)*32+28
        self.parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="12" fill="{color}" stroke="#52647c" stroke-width="2"/>')
        for i, line in enumerate(lines):
            self.text(x+15, y+32+i*32, line)
        return height

    def line(self, x1, y1, x2, y2, color='#334155', arrow=True, dash=False):
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3"'+
                          (' marker-end="url(#arrow)"' if arrow else '')+
                          (' stroke-dasharray="9 6"' if dash else '')+'/>' )

    def save(self, name):
        (ROOT/name).write_text('\n'.join(self.parts+['</g></svg>']), encoding='utf-8')


f = Figure('Hình 6.1 — Lịch xử lý đề xuất; số thời gian phải đo', 780)
f.text(35, 88, 'IMU cập nhật ngay; reorder 10 ms chỉ cho navigation.', 24)
for row, label in enumerate(('IMU / q: 1 kHz', 'Rate / output: 250 Hz', 'Outer z / XY: 50 Hz', 'MTF nav: ~100 Hz', 'PWM: 200 Hz (có điều kiện)')):
    y = 160+row*95
    f.text(35, y+7, label, 22)
    f.line(350, y, 940, y, arrow=False)
    interval = (1, 4, 20, 10, 5)[row]
    for t in range(0, 21, interval):
        x = 365+t*26
        f.line(x, y-16, x, y+16, color=('#2563eb', '#dc2626', '#15803d', '#a16207', '#6d28d9')[row], arrow=False)
    if row == 0:
        for t in (0, 4, 8, 12, 16, 20):
            f.text(353+t*26, y-31, str(t), 20)
f.text(360, 660, 'Thời gian [ms] — minh họa nhịp danh định', 23)
f.text(35, 707, 'dt của mỗi module = elapsed thật; PWM có thể giữ / bỏ lỡ lệnh.', 23)
f.text(35, 745, 'Nav dùng q/rates history tại sample time; age gồm cả reorder lag.', 23)
f.save('06_timeline.svg')

f = Figure('Hình 7.1 — Cảm biến tới trạng thái: thời gian và chất lượng', 970)
f.box(35, 95, 285, ['IMU: burst + timestamp', 'a_S / gyro_S / IDs', 'bias, scale → R_BS'], '#fff0f0')
f.box(355, 95, 290, ['MTF: bytes Micolink', 'sum8, seq, sensor time', 'range + flow cùng frame'], '#edf7ed')
f.box(680, 95, 285, ['BMP3xx: Pa / °C', 'chipID, conversion time', 'new sample + health'], '#edf3ff')
f.line(178, 219, 178, 280)
f.line(500, 219, 500, 280)
f.line(820, 219, 820, 280)
f.box(35, 285, 285, ['omega_corrected chung', 'q_EB ngay + history', 'ARM: q_E → q_W'], '#fff0f0')
f.box(355, 285, 610, ['Nav reorder / stream dedup / acquisition age', 'Nội suy q/rates tại t_sample, gate mẫu mới', 'Range good và flow good là hai cờ riêng'], '#f8f5eb')
f.line(178, 409, 178, 475)
f.line(660, 409, 660, 475)
f.box(35, 480, 285, ['q_WB, omega_B', 'SO(3), units SI', 'IMU age / clip'], '#fff0f0')
f.box(355, 480, 610, ['Range → z_CG / vz_CG observer', 'Flow: quay → h_sensor → lever arm → v_W', 'Baro align z_CG; fallback có điều kiện'], '#edf7ed')
f.line(178, 604, 178, 650)
f.line(660, 604, 660, 650)
f.line(178, 650, 500, 650, arrow=False)
f.line(660, 650, 500, 650, arrow=False)
f.line(500, 650, 500, 690)
f.box(120, 695, 760, ['Snapshot nhất quán: q, z_CG, vz_CG, h_bottom, p_W, v_W', 't_h / t_xy riêng, ages, uncertainty, source, WHY', 'data_ok ≠ control_eligible; không cached-sample integration'], '#edf3ff')
f.text(35, 874, 'x trước: đỏ      y trái: xanh lá      z lên: xanh dương', 23)
f.text(35, 919, 'Parser tốt ≠ mẫu tốt ≠ trạng thái đủ tin cậy để bật controller.', 23)
f.save('07_sensor_dataflow.svg')

f = Figure('Hình 8.1 — Mốc CG, sensor và đáy trên sàn ngang', 710)
f.line(80, 580, 920, 580, arrow=False)
f.text(740, 617, 'Sàn ngang', 24)
f.box(385, 115, 260, ['Thân minh họa', 'Origin B = CG'], '#edf3ff')
f.parts.append('<circle cx="500" cy="270" r="9" fill="#172033"/><circle cx="500" cy="320" r="8" fill="#2563eb"/><circle cx="500" cy="400" r="8" fill="#15803d"/>')
f.text(525, 275, 'CG: z_CG', 24)
f.text(525, 325, 'Optical origin', 24)
f.text(525, 407, 'Điểm chuẩn đáy', 24)
f.line(500, 270, 500, 320)
f.text(100, 307, 'r_sensor_B từ CG', 23)
f.line(480, 270, 480, 400)
f.text(100, 366, 'r_bottom_B từ CG', 23)
f.line(500, 330, 500, 578, color='#2563eb', dash=True)
f.text(525, 490, 'Beam xuống: range', 23, '#2563eb')
f.line(770, 570, 770, 405, color='#15803d')
f.text(785, 460, 'h_bottom', 23, '#15803d')
f.line(850, 570, 850, 270, color='#2563eb')
f.text(864, 355, 'z_CG', 23, '#2563eb')
f.text(35, 660, 'Khi nghiêng: chiếu bằng R_WB; v_bottom thêm R(omega × r_bottom).', 23)
f.save('08_height_geometry.svg')

f = Figure('Hình 9.1 — Vòng nối tầng và phản hồi từ lệnh cuối', 1050)
boxes = [(['h_bottom_sp / p_W_sp', 'Position P → velocity setpoint'], '#edf7ed'),
         (['vz_CG / v_W feedback; velocity PI 50 Hz', 'a_z / a_xy requests [m/s²]'], '#edf7ed'),
         (['Thrust model + acceleration → angles', 'Accepted tilt / slew → angle P → rates'], '#edf3ff'),
         (['Rate PID 250 Hz, omega_B chung [rad/s]', 'Requests c / r / p / y [µs]'], '#fff0f0'),
         (['Allocator RP → yaw → collective', 'Round / clamp / blend / slew → 4 outputs'], '#f8f5eb'),
         (['Inverse FINAL motors → c_eff / r_eff / p_eff / y_eff', 'z proxy + A_eff / XY proxy; residual logs'], '#edf3ff')]
for i, (lines, color) in enumerate(boxes):
    y = 95+i*140
    f.box(150, y, 800, lines, color)
    if i < 5:
        f.line(550, y+93, 550, y+133)
f.line(120, 842, 120, 300, dash=True)
f.line(150, 842, 120, 842, arrow=False, dash=True)
f.line(120, 300, 145, 300, dash=True)
f.line(120, 560, 145, 560, dash=True)
f.text(35, 958, 'AW rate: dt_rate; AW velocity: residual × dt_rate tích lũy,', 23)
f.text(35, 996, 'consume một lần / dt_outer; authority loss chặn Ki error.', 23)
f.save('09_cascade.svg')

f = Figure('Hình 9.3 — Mixer FLU, nhìn từ trên; mũi ở trên', 885)
f.line(500, 415, 500, 255, color='#dc2626')
f.text(515, 270, '+x trước', 24, '#dc2626')
f.line(500, 415, 350, 415, color='#15803d')
f.text(350, 445, '+y trái', 24, '#15803d')
f.text(475, 480, '+z lên ⊙', 24, '#2563eb')
f.line(235, 175, 765, 655, arrow=False)
f.line(765, 175, 235, 655, arrow=False)
f.box(35, 90, 345, ['M1 FL / CW / GPIO26', 'c + r − p + y'], '#edf7ed')
f.box(620, 90, 345, ['M2 FR / CCW / GPIO13', 'c − r − p − y'], '#fff0f0')
f.box(620, 570, 345, ['M3 BR / CW / GPIO14', 'c − r + p + y'], '#fff0f0')
f.box(35, 570, 345, ['M4 BL / CCW / GPIO27', 'c + r + p − y'], '#edf7ed')
f.text(35, 730, 'Roll+ → bên trái tăng; pitch+ mũi xuống → phía sau tăng.', 23)
f.text(35, 775, 'Rotor CW → phản lực yaw CCW trên thân; kiểm giá thử thật.', 23)
f.text(35, 820, 'Inverse lấy lệnh cuối sau mọi giới hạn; µs là proxy lệnh.', 23)
f.save('09_mixer.svg')

f = Figure('Hình 9.4 — Chế độ: các chuyển chính và đường stop', 1200)
rows = [('BOOT → DISARMED', 'Lệnh stop; phiên mới; không tự ARM'),
        ('PREARM → ARMED_IDLE', 'Kiểm / xác nhận; lưu W và origin một lần'),
        ('TAKEOFF_GROUND', 'I = 0; ramp giới hạn; flow tốt không báo mất giả'),
        ('TAKEOFF_TRANSFER', 'Giữ q / z / vz; preload PI; tăng dần quyền điều khiển'),
        ('ALT_HOLD → LOCAL_HOLD', 'XY eligible + bounds; origin cố định từ ARM'),
        ('LAND', 'Lệnh lặp giữ nguyên phase / timestamp / I'),
        ('TOUCHDOWN → DISARMED', 'Latch; mỗi motor chỉ giảm tới pulse_stop')]
for i, (state, note) in enumerate(rows):
    y = 85+i*130
    f.box(45, y, 910, [state, note], '#edf3ff' if i < 5 else '#f8f5eb')
    if i < 6:
        f.line(500, y+93, 500, y+123)
f.box(45, 1020, 910, ['KILL / fatal IMU / nonfinite → FAULT_LATCH', 'Callback KILL slot riêng; rate tick tiếp STOP bỏ qua slew'], '#fff0f0')
f.text(45, 1155, 'Link / flow / range faults → policy LAND khi còn control; WHY rõ.', 23)
f.save('09_mode_state.svg')
