"""Chuyen log sender (tools/serial_log.py) thanh CSV, moi dong telemetry 10 Hz mot hang.

Cach dung: python tools/parse_sender_log.py logs/<file>_sender.txt out.csv
Cot IMU vib/accW/aid lay tu dong chan doan gan nhat truoc do.
"""
import re, sys, csv

fn = sys.argv[1]
out = sys.argv[2]
pat = re.compile(
    r'^(\S+) \[t=(\d+)ms (\S+)\] z=([-+.\d]+)m sp=([-+.\d]+)m vz=([-+.\d]+)m/s src=(\S+) '
    r'corr=([-+\d]+)us I=([-+.\d]+)us vsp=([-+.\d]+) \| P=([-+.\d]+) R=([-+.\d]+) '
    r'Y=([-+.\d]+) Yr=([-+.\d]+) T=(\d+) H=(\d+) M=(\d+)/(\d+)/(\d+)/(\d+) \| '
    r'uPRY=([-+\d]+)/([-+\d]+)/([-+\d]+).*?str=(\d+).*?HOLD=(\S+) q=(\d+).*?'
    r'vFR=([-+.\d]+)/([-+.\d]+) posFR=([-+.\d]+)/([-+.\d]+).*?'
    r'tiltPR=([-+.\d]+)/([-+.\d]+) aidPR=([-+.\d]+)/([-+.\d]+)')
diag = re.compile(r'IMU vib=([.\d]+)/([.\d]+)/([.\d]+)g accW=([.\d]+) clip=(\d+) aid=(\S+)')
cols = ['clock', 'tms', 'state', 'z', 'sp', 'vz', 'src', 'corr', 'I', 'vsp', 'P', 'R', 'Y', 'Yr',
        'T', 'H', 'm1', 'm2', 'm3', 'm4', 'uP', 'uR', 'uY', 'str', 'hold', 'q', 'vF', 'vR',
        'posF', 'posR', 'tiltP', 'tiltR', 'aidP', 'aidR', 'vibX', 'vibY', 'vibZ', 'accW', 'aid']
rows = []
last_diag = ['', '', '', '', '']
for line in open(fn, encoding='utf-8', errors='replace'):
    d = diag.search(line)
    if d:
        last_diag = [d.group(1), d.group(2), d.group(3), d.group(4), d.group(6)]
        continue
    m = pat.search(line)
    if m:
        rows.append(list(m.groups()) + last_diag)
with open(out, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(cols)
    w.writerows(rows)
print(len(rows), 'rows')
