"""Verify that task outputs did not change any original project file."""
from pathlib import Path
import hashlib
import json

base = Path(__file__).resolve().parents[1]
workspace = base.parents[1]
manifest = json.loads((base / 'build/source_manifest.json').read_text(encoding='utf-8'))
changed = []
for relative, expected in manifest.items():
    path = workspace / relative
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        changed.append(relative)
report = {'original_files': len(manifest), 'changed_original_files': changed}
(base / 'build/source_integrity.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report))
raise SystemExit(bool(changed))
