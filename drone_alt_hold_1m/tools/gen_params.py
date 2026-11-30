#!/usr/bin/env python3
"""Sinh docs/PARAMETERS.md tu phan cau hinh cua drone_alt_hold_1m.ino.

    python tools/gen_params.py          # ghi lai docs/PARAMETERS.md
    python tools/gen_params.py --check  # bao ten hang so trong .md khong co trong code

Chay tu thu muc drone_alt_hold_1m. Khong sua PARAMETERS.md bang tay.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
INO = HERE / 'drone_alt_hold_1m.ino'
OUT = HERE / 'docs' / 'PARAMETERS.md'
DOC_GLOBS = ['README.md', 'docs/*.md']
EXTRA_DOCS = [HERE.parent / 'main' / 'PIN_MAPPING.md']

UNITS = [
    ('_US_PER_S', 'us/s'), ('_US_PER_MPS', 'us/(m/s)'), ('_US_PER_M', 'us/m'),
    ('_US_PER_DEG', 'us/deg'), ('_DEG_PER_S', 'deg/s'), ('_DEG_PER_MPS', 'deg/(m/s)'),
    ('_DEG_PER_M', 'deg/m'), ('_PER_S', '1/s'), ('_MPS2', 'm/s²'), ('_MPS', 'm/s'),
    ('_US', 'us'), ('_MM', 'mm'), ('_MS', 'ms'), ('_M', 'm'), ('_S', 's'),
    ('_DEG', 'deg'), ('_DPS', 'deg/s'), ('_HZ', 'Hz'), ('_PCT', 'tỉ lệ 0..1'), ('_G', 'g'),
]
TITLES = {
    'Chung': 'Tính năng',
    'Chan ESC (X-frame)': 'Chân ESC (X-frame)',
    'Cam bien cao do': 'Cảm biến độ cao, UART và task',
    'Telemetry nguoc': 'Telemetry về sender',
    'Nhip': 'Nhịp vòng lặp',
    'Ga': 'Ga và hover',
    'Arm / an toan': 'ARM và an toàn',
    'Tu dong cat canh / giu ALT_TARGET_M': 'Cất cánh, giữ độ cao, hạ cánh',
    'Hop nhat MTF01P + BMP388': 'Hợp nhất MTF01P và BMP388',
    'Giu vi tri ngang bang optical flow MTF01P': 'Giữ vị trí ngang bằng optical flow',
    'Bu quay cho optical flow (rotation compensation)': 'Bù quay cho optical flow',
    'Bu troi yaw': 'Bù trôi yaw',
    'Huong lap chip: 1 = +Y chip ve mui': 'Hướng lắp MPU6050 (1 = +Y chip về mũi)',
    'Dau mixer': 'Dấu mixer',
    'Can bang tai / trim': 'Bù trọng tâm và trim',
    'Loc': 'Bộ lọc',
    'Tin cay accel': 'Độ tin cậy accel',
    'Mixer: san tham quyen yaw (ArduPilot MOT_YAW_HEADROOM/1000)': 'Mixer: sàn thẩm quyền yaw',
    'Bu ga theo goc nghieng (angle boost)': 'Bù ga theo góc nghiêng',
    'Hieu chuan gyro theo hoi tu': 'Hiệu chuẩn gyro',
    'OTA (nap qua WiFi)': 'OTA, nạp firmware qua WiFi',
}
SKIP = re.compile(r'^(MPU_REG_|ESC_LEDC_|ESC_PARA_)')
SECTION = re.compile(r'^//\s*--\s*(.+?)\s*--')
CONST = re.compile(r'^static\s+const\s+(?:[\w:]+\s+)+?(\w+)\s*=\s*(.+?);\s*(?://\s*(.*))?$')
DEFINE = re.compile(r'^\s*#define\s+([A-Z][A-Z0-9_]+)\s+(.+?)\s*(?://\s*(.*))?$')


def unit_for(name):
    for suf, unit in UNITS:
        if name.endswith(suf):
            return unit
    return ''


def clean_value(v):
    v = v.strip()
    v = re.sub(r'(?<=\d)(?:\.?f|UL|U|L)\b', '', v)
    v = re.sub(r'(\d+\.\d*?)0+\b', r'\1', v)
    v = re.sub(r'(\d)\.(?!\d)', r'\1', v)  # "10." -> "10"
    return v.replace('|', '\\|')


def split_decls(name, rest):
    """'A = 1, B = 2' -> [(A,1),(B,2)] cho khai bao nhieu bien tren mot dong."""
    pairs = [(name, None)]
    parts = [p.strip() for p in rest.split(',')]
    if len(parts) > 1 and all(re.match(r'^\w+\s*=', p) for p in parts[1:]):
        pairs = [(name, parts[0])]
        for p in parts[1:]:
            n, v = p.split('=', 1)
            pairs.append((n.strip(), v.strip()))
        return pairs
    return [(name, rest)]


def parse():
    text = INO.read_text(encoding='utf-8')
    lines = text.splitlines()
    end = next(i for i, l in enumerate(lines) if re.match(r'^//\s*2\.\s*KIEU DU LIEU', l))
    sig = re.search(r'FLIGHT_CONFIG_SIGNATURE\s*=\s*(0x[0-9A-Fa-f]+)', text).group(1)
    sections, current = [], ['Chung', []]
    sections.append(current)
    for line in lines[:end]:
        s = line.strip()
        m = SECTION.match(s)
        if m:
            current = [m.group(1), []]
            sections.append(current)
            continue
        m = CONST.match(s)
        if m and '[' not in m.group(1) and '{' not in m.group(2):
            comment = (m.group(3) or '').strip()
            for n, v in split_decls(m.group(1), m.group(2)):
                current[1].append((n, clean_value(v), unit_for(n), comment))
            continue
        m = DEFINE.match(line)
        if m and not SKIP.match(m.group(1)):
            current[1].append((m.group(1), clean_value(m.group(2)), unit_for(m.group(1)),
                               (m.group(3) or '').strip()))
    return sig.upper().replace('0X', '0x'), [s for s in sections if s[1]]


def write():
    sig, sections = parse()
    out = [
        f'# Bảng tham số, cấu hình `{sig}`',
        '',
        'File này do `tools/gen_params.py` sinh từ phần cấu hình của',
        '`drone_alt_hold_1m.ino`. Không sửa bằng tay. Sau khi đổi hằng số trong code,',
        'chạy lại `python tools/gen_params.py` và đổi `FLIGHT_CONFIG_SIGNATURE`.',
        '',
        'Đơn vị suy ra từ hậu tố tên (`_US` là micro giây PWM, `_MPS` là m/s, `_S` là',
        'giây). Cột ghi chú chép nguyên comment trong code. Ý nghĩa và cách các tham số',
        'phối hợp nằm trong [ARCHITECTURE.md](ARCHITECTURE.md).',
        '',
    ]
    total = 0
    for title, rows in sections:
        out += [f'## {TITLES.get(title, title)}', '', '| Tên | Giá trị | Đơn vị | Ghi chú trong code |', '|---|---|---|---|']
        for n, v, u, c in rows:
            out.append(f'| `{n}` | `{v}` | {u} | {c.replace("|", "/")} |')
            total += 1
        out.append('')
    out.append(f'Tổng cộng {total} tham số.')
    OUT.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'Wrote {OUT} ({total} params, {sig})')


def check():
    code = INO.read_text(encoding='utf-8')
    sender = (HERE / 'sender_1m' / 'sender_1m.ino').read_text(encoding='utf-8')
    docs = [p for g in DOC_GLOBS for p in HERE.glob(g)] + [p for p in EXTRA_DOCS if p.exists()]
    bad = 0
    for doc in sorted(docs):
        for i, line in enumerate(doc.read_text(encoding='utf-8').splitlines(), 1):
            for name in re.findall(r'`([A-Z][A-Z0-9_]{3,})`', line):
                variants = [name, 'FS_' + name, 'PHASE_' + name, 'CMD_' + name, 'ALT_SOURCE_' + name]
                if not any(re.search(r'\b' + re.escape(v) + r'\b', code + sender) for v in variants):
                    print(f'{doc.relative_to(HERE.parent)}:{i}: `{name}` khong co trong code')
                    bad += 1
    print('OK: moi ten hang so trong tai lieu deu co trong code' if not bad else f'{bad} ten khong khop')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(check() if '--check' in sys.argv else write())
