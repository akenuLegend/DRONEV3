"""Nhan dang vong do cao tu CSV cua parse_sender_log.py (doan ALT_HOLD va ALTITUDE_CAPTURE).

Cach dung: python tools/alt_sysid.py out.csv
In: tre vz so voi dz/dt, he so ga -> gia toc k (m/s^2 moi us), hover that, tre tot nhat,
dinh/day va ga min/max. Dinh > 0.55 m, day < 0.45 m (muc tieu 0.50 m).
"""
import csv, sys
import numpy as np

rows = list(csv.DictReader(open(sys.argv[1])))
t0 = None
data = []
for x in rows:
    st = x['state']
    if not (st.startswith('ALT_HOLD') or st.startswith('TAKEOFF/ALTITUDE')):
        continue
    t = int(x['tms']) * 1e-3
    data.append((t, float(x['z']), float(x['vz']), float(x['T']), float(x['sp']), st))
t = np.array([d[0] for d in data]); z = np.array([d[1] for d in data])
vz = np.array([d[2] for d in data]); T = np.array([d[3] for d in data])
hold = np.array([d[5].startswith('ALT_HOLD') for d in data])
print('mau', len(t), 'dt trung binh %.3f' % np.mean(np.diff(t)))
# vz so voi dz/dt
dzdt = np.gradient(z, t)
for lag in range(0, 4):
    c = np.corrcoef(vz[hold][lag:], dzdt[hold][:len(dzdt[hold]) - lag])[0, 1]
    print('vz tre %d mau so voi dz/dt: r=%.3f' % (lag, c))
a = np.gradient(vz, t)
best = None
for dly in range(0, 7):
    idx = np.arange(dly, len(t))
    m = hold[idx]
    A = np.c_[T[idx - dly][m], np.ones(m.sum())]
    coef, res, _, _ = np.linalg.lstsq(A, a[idx][m], rcond=None)
    pred = A @ coef
    r2 = 1 - ((a[idx][m] - pred) ** 2).sum() / ((a[idx][m] - a[idx][m].mean()) ** 2).sum()
    k = coef[0]; H = -coef[1] / k
    print('tre %.1f s: k=%.4f m/s2/us  hover=%.0f us  r2=%.2f' % (dly * 0.1, k, H, r2))
    if best is None or r2 > best[0]:
        best = (r2, dly, k, H)
print('tot nhat', best)
# chu ky va bien do
zh = z[hold]; th = t[hold]
peaks = [i for i in range(1, len(zh) - 1) if zh[i] > zh[i - 1] and zh[i] >= zh[i + 1] and zh[i] > 0.55]
troughs = [i for i in range(1, len(zh) - 1) if zh[i] < zh[i - 1] and zh[i] <= zh[i + 1] and zh[i] < 0.45]
print('dinh', [(round(th[i], 1), zh[i]) for i in peaks])
print('day', [(round(th[i], 1), zh[i]) for i in troughs])
print('T min/max %.0f/%.0f, T trung binh %.0f' % (T[hold].min(), T[hold].max(), T[hold].mean()))
