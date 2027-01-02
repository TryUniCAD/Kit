# SPDX-License-Identifier: MIT
"""Drive the whole-part CLI with a repaired part beside a two-body control."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from CheckWholePartEvidence import simulate

HERE = Path(__file__).resolve().parent


def store(home, name, value):
    data = json.dumps(value, sort_keys=True).encode()
    target = home / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return dict(path=name, sha256=sha256(data).hexdigest())


def scenario(home, *, lose_body=False, omit_repair=False, move_body=False):
    blocked = lose_body or omit_repair or move_body
    revision = 'a' * 40
    sources = {}
    for label in ('repair', 'control'):
        ref = store(home / label, 'Input.SLDPRT', 'simulated original ' + label)
        sources[label] = ref
    repair, control = (ref['sha256'] for ref in sources.values())
    parts = {ref['sha256']: dict(paths=[label + '/Input.SLDPRT'], roster=['Boss'], strict=True,
                                coverage=dict(features=1), gaps=[], split='training')
             for label, ref in sources.items()}
    after = dict(schema_version=1, reader_revision=revision, rule_sha256='e' * 64, parts=parts,
                 unavailable=[], ranked=[], capture_authorized=False)
    before = dict(after, parts={**parts, repair: dict(parts[repair], gaps=['depth'])},
                  ranked=[dict(gap='depth', stage='feature', owner='Boss')])
    roster = {}
    for index, (label, original) in enumerate(sources.items()):
        def save(name, value):
            return store(home / label, name, value)

        output = save('Output.SLDPRT', 'simulated output ' + label)
        identity = dict(source_sha256=original['sha256'], output_sha256=output['sha256'], revision=revision)
        child, *_ = simulate(save, identity, original, output, save('Before.json', before),
                             save('After.json', after), offset=index * 10,
                             two_bodies=label == 'control', lose_body=lose_body, move_body=move_body)
        roster[original['sha256']] = store(home, label + '/Manifest.json', child)
    if omit_repair:
        del roster[repair]
    manifest = dict(schema='kit.part-set.v1', revision=revision, parts=roster,
                    before=store(home, 'Before.json', before), after=store(home, 'After.json', after))
    ref = store(home, 'Set.json', manifest)
    result = subprocess.run([sys.executable, '-B', str(HERE / 'PipelineStatus.py'), '--json',
                             '--whole-part', str(home / ref['path']), '--owner-sha256', ref['sha256'],
                             '--revision', revision], capture_output=True, timeout=60)
    if result.returncode != (3 if blocked else 0):
        raise RuntimeError(result.stderr or result.stdout[:1500])
    report = json.loads(result.stdout)
    if (report['complete'] != (not blocked) or set(report['parts']) != set(roster)
            or (not omit_repair and not report['parts'][repair]['complete'])
            or report['comparison']['parts'][repair]['closed'] != ['depth']
            or report['parts'][control]['complete'] != (not (lose_body or move_body))):
        raise ValueError('inconsistent verdict or missing part')
    expected = {repair} if omit_repair else set()
    if omit_repair and report['blockers'].get(repair) != 'missing from manifest':
        raise ValueError(report['blockers'])
    if lose_body or move_body:
        loss = ('original count 2, output count 1' if lose_body else
                'original count 2, output count 2, changed paired indices [1]')
        if set(report['blockers']) != expected | {control} or loss not in report['blockers'][control]:
            raise ValueError(report['blockers'])
    elif len(report['parts'][control]['measurements'][1]['rebuilt']['bodies']) != 2:
        raise ValueError('missing second body')
    print(json.dumps(dict(simulated=True, manifest=ref['sha256'], report=sha256(result.stdout).hexdigest(),
                          complete=report['complete'], blockers=report['blockers'], repaired=repair)))


if __name__ == '__main__':
    with TemporaryDirectory() as root:
        scenario(Path(root) / 'intact')
        scenario(Path(root) / 'loss', lose_body=True)
        scenario(Path(root) / 'shift', move_body=True)
        scenario(Path(root) / 'incomplete', lose_body=True, omit_repair=True)
