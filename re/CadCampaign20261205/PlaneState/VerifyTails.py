import hashlib
import json
from pathlib import Path

from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.TSplineCodec.EmitTspline import EmitTspline
from convert.Formats.Fusion.TSplineCodec.ReadTspline import ReadTspline

root = Path('/private/tmp/KitCadScopeCompletion20261205')
out = Path('/private/tmp/KitPlaneStateDiagnosis20261205')
checks = []
for name in ('PlaneFirst', 'PlaneSecond', 'PlaneReopened'):
    source = root / 're/Fusion/LocalOracle/ActSlack/Saves' / (name + '.f3d')
    model = ReadDocument(source.read_bytes())
    payload = EmitTspline(model.Forms[0].Surface)
    assert ReadTspline(payload) == model.Forms[0].Surface
    modified = payload + b'unknown_tail 1\n'
    try:
        ReadTspline(modified)
    except ValueError as error:
        checks.append({'source': str(source), 'payload_sha256': hashlib.sha256(payload).hexdigest(), 'mutation': 'append unknown_tail 1 line after footer', 'error': type(error).__name__, 'message': str(error), 'refused': True})
    else:
        checks.append({'source': str(source), 'mutation': 'append unknown_tail 1 line after footer', 'refused': False})
assert all(check['refused'] for check in checks)
(out / 'TailRefusals.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks))
