"""Independent DESIGN parity + scenario checks; no changes to manual sources."""
import importlib.util
import json
import math
from pathlib import Path
import random
import subprocess
import sys

LAB = Path(__file__).resolve().parents[1]
REFERENCE = LAB.parent / 'examples' / 'reference_core.py'
spec = importlib.util.spec_from_file_location('manual_reference', REFERENCE)
ref = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = ref
spec.loader.exec_module(ref)
rng = random.Random(731042)
cases = []
for _ in range(250):
    inputs = [rng.uniform(850, 2100), *[rng.uniform(-500, 500) for _ in range(3)], 1080, 1850]
    expected = ref.allocate(*inputs)
    cases.append({'kind': 'allocation', 'input': inputs, 'expected': expected})
for _ in range(120):
    phi, theta, psi = [rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(-math.pi, math.pi)]
    q = ref.qeuler(phi, theta, psi)
    sensor, bottom, omega = (.02, -.01, -.07), (0., 0., -.15), (.2, -.3, .1)
    cases.append({'kind': 'matrix', 'q': q, 'expected': ref.qmatrix(q)})
    cases.append({'kind': 'geometry', 'input': [1.05, q, sensor, bottom, omega], 'expected': ref.height_geometry(1.05, q, sensor, bottom, omega)})
    raw, bias = (2.3, -1.8), (.1, -.2)
    s, k = ((0., 1.1), (-.9, 0.)), ((0., .42, 0.), (.38, 0., 0.))
    cases.append({'kind': 'flow', 'input': [raw, bias, s, k, omega, sensor, .97, psi], 'expected': ref.flow_velocity(raw, bias, s, k, omega, sensor, .97, psi)})
    af, al, az = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-2, 2)
    cases.append({'kind': 'angles', 'input': [af, al, az], 'expected': ref.accel_to_angles(af, al, az)})
    inputs = [1450., 39., az, math.cos(phi) * math.cos(theta)]
    cases.append({'kind': 'collective', 'input': inputs, 'expected': ref.collective_request(*inputs)})
    corrected, accel = (.3, -.2, .15), (.12, -.21, 9.78)
    inputs = [q, corrected, accel, .001, .6, .9]
    cases.append({'kind': 'attitude', 'input': inputs, 'expected': ref.attitude_step(*inputs)})
proc = subprocess.run(['node', str(LAB / 'tools' / 'check_sim.cjs')], input=json.dumps(cases), text=True, encoding='utf-8', capture_output=True, check=False)
if proc.returncode:
    print(proc.stdout)
    print(proc.stderr)
    raise SystemExit(proc.returncode)
payload = json.loads(proc.stdout)
payload['reference'] = 'examples/reference_core.py frozen DESIGN 1.0; independently generated fixtures'
target = LAB / 'artifacts' / 'checks.json'
target.parent.mkdir(exist_ok=True)
target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(payload, ensure_ascii=False, indent=2))
