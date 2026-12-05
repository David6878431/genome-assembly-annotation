"""Record package provenance and reject known excluded software/credential files.

Package metadata is a provenance aid, not a replacement for individual licenses.
"""
from pathlib import Path
import hashlib
import json

blocked = {'genemark', 'genemark-es', 'genemark-et', 'ucsc-blat', 'pblat', 'maker'}
packages = []
for path in sorted(Path('/opt/conda/conda-meta').glob('*.json')):
    p = json.loads(path.read_text())
    assert p['name'].lower() not in blocked, f"Excluded package: {p['name']}"
    assert p.get('license'), f"Missing package license: {p['name']}"
    packages.append({key: p.get(key) for key in
                     ('name', 'version', 'build', 'license', 'url', 'sha256', 'md5', 'channel')})
for root in (Path('/root'), Path('/home'), Path('/opt')):
    for pattern in ('**/.gm_key', '**/gm_key_64', '**/id_rsa', '**/id_ed25519', '**/.bash_history'):
        matches = list(root.glob(pattern))
        assert not matches, f"Excluded credential/history paths found: {matches}"
print(json.dumps({'schema': 'gaa.open-environment/1', 'packages': packages,
                  'excluded': sorted(blocked),
                  'databases': 'External mounted resources; no inherited study databases',
                  'workflow_license_sha256': hashlib.sha256(Path('/opt/genome-assembly-annotation/LICENSE').read_bytes()).hexdigest()}, indent=2))
