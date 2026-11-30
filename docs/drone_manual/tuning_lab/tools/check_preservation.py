"""Hash-only integrity check: original firmware, reviewed manual and PDF."""
from hashlib import sha256
import json
from pathlib import Path
import re

LAB = Path(__file__).resolve().parents[1]
WORKSPACE = LAB.parents[2]
MANUAL = LAB.parent
manifest = json.loads((MANUAL / 'build/source_manifest.json').read_text(encoding='utf-8'))
review = (MANUAL / 'working/REVIEW_V1_1.md').read_text(encoding='utf-8')
reviewed = dict(re.findall(r'\| (docs/drone_manual/[^|]+?) \| ([0-9a-f]{64}) \|', review))
failures = []
for group, mapping in [('original', manifest), ('reviewed_v1_1', reviewed)]:
    for filename, expected in mapping.items():
        file = WORKSPACE / filename
        actual = sha256(file.read_bytes()).hexdigest()
        if actual.lower() != expected.lower():
            failures.append({'group': group, 'file': filename, 'expected': expected, 'actual': actual})
pdf_expected = '7468c4164288f68cd0fe2718c0d9e6e7a731def2ce8a0c298e4ac29c7b372108'
pdf_actual = sha256((MANUAL / 'DRONE_BUILD_MANUAL.pdf').read_bytes()).hexdigest()
if pdf_actual != pdf_expected:
    failures.append({'group': 'pdf_v1_1', 'actual': pdf_actual})
assert len(manifest) == 27
assert len(reviewed) == 42
payload = {'status': 'PASS' if not failures else 'FAIL', 'original_files': len(manifest), 'reviewed_manual_files': len(reviewed), 'pdf_sha256': pdf_actual, 'failures': failures}
(LAB / 'artifacts').mkdir(exist_ok=True)
(LAB / 'artifacts/preservation.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(payload, ensure_ascii=False, indent=2))
raise SystemExit(bool(failures))
