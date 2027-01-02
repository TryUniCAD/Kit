# SPDX-License-Identifier: MIT
"""Exercise the status CLI against a disposable simulated batch and real controller ledger."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import PipelineStatus
from GapProgress import advance, GapIntake
from WholePartEvidence import AUDITS, CONTROL


def simulate(save, identity, original, output, before, after, *, offset=0, two_bodies=False, lose_body=False, move_body=False):
    revision, source = identity['revision'], original['sha256']
    audits = {}
    extras = dict(C2=dict(clean_output_sha256=output['sha256']),
                  C3=dict(dropped=[], missing=[], unresolved=[], capabilities=dict.fromkeys('features sketches parameters constraints planes origin bodies geometry'.split(), 'passed')),
                  C10=dict(training=['f' * 64], blind=['d' * 64], unvalidated_rules=[]),
                  C11=dict(unmapped_fields=[], findings=['re/Simulated.md']),
                  regression=dict(before=before, after=after, regressions=[]))
    for key, name in AUDITS.items():
        audits[key] = save(key + '.json', dict(scope=identity, audit=name, status='passed', failures=[],
                          owner='simulation', evidence=[save('re/Simulated.md' if key == 'C11' else key + '.log', name)], **extras.get(key, {})))

    def state(depth):
        result = dict(features=[dict(name='Boss', type='Boss', suppressed=False, health=0, message='')], sketches=[dict(name='Profile')], configuration='Default',
                    bodies=[dict(geometry=dict(faces=[dict(kind='plane')], vertices_mm=[[0, 0, depth]], edges=[dict(length=depth)]), faces=1, edges=1, vertices=1, volume_mm3=800 * depth, center_mm=[20, 10, depth / 2])],
                    parameters=[dict(name='Depth', unit='m', driving=True, value=depth / 1000)],
                    semantics=dict(schema=1, gaps=[], sketches=[dict(name='Profile', entities=[dict(kind='circle')])], features=[dict(name='Boss')],
                                   parameters=[dict(name='Depth', role='driving', expression=None)]))

        if multiple:
            first = result['bodies'][0]
            x = 65 if shifted else 60
            boundary = dict(first['geometry'], vertices_mm=[[x, 0, depth]])
            result['bodies'].append(dict(first, geometry=boundary, center_mm=[x + 20, 10, depth / 2]))
        return result

    def measure(name, pin, depth, edits, pid):
        return save(name + '.json', dict(application='solidworks', pid=pid + offset, nonce=str(offset) + name, build='simulation',
                    status='measured', source_sha256=pin, load_errors=[], load_warnings=[], documents_after=0,
                    opened=state(depth), rebuilt=state(depth), edits=edits))

    ok = dict(status='passed', measurement_status='passed', full_semantics_verified=True)
    def checks(depth):
        actual = dict(body_count=1, volume_mm3=800 * depth, center_mm=[20, 10, depth / 2],
                      body_geometry=dict(depth=depth), parameter_names=['Depth'], feature_tree=[['Boss', False]],
                      feature_types=['Boss'], semantic_features_inventory=['Boss'], semantic_sketches_inventory=['Profile'],
                      semantic_parameters_inventory=['Depth'])
        measured = state(depth)
        actual.update(active_configuration='Default', body_geometry=measured['bodies'][0]['geometry'],
                      body_topology=dict(faces=1, edges=1, vertices=1))
        actual['parameter:Depth'] = depth
        for group in ('features', 'sketches', 'parameters'):
            for row in measured['semantics'][group]:
                actual[f"semantic_{group}:{row['name']}"] = row
        for side in ('native', 'decoded'):
            for label in ('sketch:Profile:entity_identity', 'brep:vertices_mm:identity', 'brep:edges:identity'):
                actual[side + ':' + label] = True
        if multiple:
            bodies = measured['bodies']
            actual.update(body_count=len(bodies), volume_mm3=sum(body['volume_mm3'] for body in bodies))
            for key in ('body_geometry', 'center_mm', 'body_topology', *(k for k in actual if ':brep:' in k)):
                value = actual.pop(key)
                for index, body in enumerate(bodies):
                    fields = {'center_mm': body['center_mm'], 'body_geometry': body['geometry']}
                    actual[f'body:{index}:{key}'] = fields.get(key, value)
            for index, body in enumerate(bodies):
                actual[f'body:{index}:volume_mm3'] = body['volume_mm3']
        suffix = 'Shifted' if shifted else 'Pair' if multiple else ''
        return save(f'Checks{depth}{suffix}.json', [dict(field=k, status='passed', expected=actual[k],
                                                actual=actual[k]) for k in actual])
    multiple = shifted = False
    controls = dict(before=measure('First', CONTROL, 10, [], 10), after=measure('Last', CONTROL, 10, [], 15))
    cases = []
    for pin, name, pid in [(source, 'Original', 11), (output['sha256'], 'Generated', 13)]:
        multiple = two_bodies and (name == 'Original' or not lose_body)
        shifted = multiple and move_body and name == 'Generated'
        raw = dict(parameter='Depth', original_value=.012, edited_value=.013, unit='m', measured=state(13), restored=state(12))
        saved = sha256((str(offset) + name).encode()).hexdigest()
        edit = dict(ok, parameter='Depth', saved_sha256=saved, restored=True, geometry_changed=True, checks=checks(13),
                    reopened=measure(name + 'Reopen', saved, 13, [], pid + 1))
        row = dict(ok, semantic_gap_count=0, source_sha256=pin, semantic_gaps=save('Gaps.json', []))
        detail = dict(row, measurement=measure(name, pin, 12, [raw], pid), checks=checks(12), edits=[edit])
        cases.append(dict(row, evidence=save(name + 'Detail.json', detail)))
    batch = dict(ok, schema=2, application='solidworks', scope='native_source_reader_verification',
                 source_revision=revision, semantic_gaps=[], cases=cases, controls=controls, live_batch_verified=True,
                 controls_healthy=True, sources_unchanged=True)
    manifest = dict(schema='kit.whole-part.v1', revision=revision, original=original, output=output, audits=audits,
                    options={}, reviewer='simulation', vendor_loadable=True, application_usable=True, native=save('Batch.json', batch))

    return manifest, cases, batch, audits, controls, state


def exercise(home):
    def save(name, value):
        raw = json.dumps(value, sort_keys=True).encode()
        target = home / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        return dict(path=name, sha256=sha256(raw).hexdigest())

    original = save('Parts/Input.SLDPRT', 'simulated original')
    output = save('Output.SLDPRT', 'simulated output')
    revision = 'a' * 40
    source = original['sha256']
    identity = dict(source_sha256=source, output_sha256=output['sha256'], revision=revision)
    intake = dict(folder=str(home / 'Parts'), state=str(home / 'State'), revision=revision,
                  reader=dict(root=str(home), revision=revision))
    config = home / 'Controller.json'
    save(config.name, dict(intake=intake, store=str(home / 'Store'), workers={}, stop_marker=str(home / 'Stop')))
    now = GapIntake.survey(intake)
    save('State/Current.json', dict(now, batch=now['key']))
    folder = 'State/Batches/' + now['key'] + '/'
    part = dict(paths=['Input.SLDPRT'], roster=['Boss'], strict=True, coverage=dict(features=1), gaps=[], split='training')
    ranking = dict(schema_version=1, reader_revision=revision, rule_sha256='e' * 64, parts={source: part},
                   unavailable=[], ranked=[], capture_authorized=False)
    after = save(folder + 'Ranking.json', ranking)
    before = save('Before.json', dict(ranking, parts={source: dict(part, gaps=['depth'])},
                                      ranked=[dict(gap='depth', stage='feature', owner='Boss')]))
    save(folder + 'Selection.json', dict(schema_version=1, capture_authorized=False,
                                         ranking_sha256=after['sha256'], decisions=[]))
    advance(config)
    manifest, cases, batch, audits, controls, state = simulate(save, identity, original, output, before, after)

    def run(expected, data, *args):
        pin = save('Manifest.json', data)['sha256']
        cmd = [sys.executable, '-B', str(Path(PipelineStatus.__file__)), '--whole-part', str(home / 'Manifest.json'),
               '--owner-sha256', pin, '--revision', revision, '--json', *args]
        process = subprocess.run(cmd, capture_output=True, timeout=60)
        if process.returncode != expected:
            raise RuntimeError(process.stderr or process.stdout[:1400])
        result = json.loads(process.stdout)
        if result['complete'] is not (expected == 0):
            raise ValueError('inconsistent CLI verdict')
        return result

    live = ['--config', str(config)]
    run(0, manifest)
    result = run(0, manifest, *live)
    if result['investigations']['original_gaps_closed'] != 1 or len(result['whole_part']['sessions']) != 6:
        raise ValueError('missing closure or measurement evidence')
    run(3, dict(manifest, revision='b' * 40))
    run(3, dict(manifest, audits={}))
    run(3, dict(manifest, output=original))
    for field in ('controls_healthy', 'sources_unchanged', 'live_batch_verified'):
        run(3, dict(manifest, native=save('Failed.json', dict(batch, **{field: False}))))
    run(3, dict(manifest, native=save('Missing.json', dict(batch, cases=cases[:1]))))
    for key, changes in [('C10', dict(blind=['f' * 64])), ('C10', dict(blind=[source])),
                         ('C11', dict(findings=['re/Missing.md'])), ('C3', dict(dropped=['Boss'])),
                         ('regression', dict(regressions=['new failure'])), ('C11', dict(unmapped_fields=['depth']))]:
        changed = dict(json.loads((home / audits[key]['path']).read_bytes()), **changes)
        run(3, dict(manifest, audits=dict(audits, **{key: save('Refused.json', changed)})))
    run(3, dict(manifest, vendor_loadable=False))
    run(3, dict(manifest, native=save('WrongControl.json', dict(batch, controls=dict(controls, after=controls['before'])))))
    def substitute(detail):
        altered = dict(cases[0], evidence=save('AlteredDetail.json', detail))
        report = save('AlteredBatch.json', dict(batch, cases=[altered, cases[1]]))
        return run(3, dict(manifest, native=report))
    original_detail = json.loads((home / 'OriginalDetail.json').read_bytes())
    for field in ('feature_tree', 'semantic_features_inventory', 'semantic_sketches_inventory',
                  'semantic_parameters_inventory'):
        changed = json.loads((home / 'Checks12.json').read_bytes())
        next(c for c in changed if c['field'] == field).update(expected=['Other'], actual=['Other'])
        substitute(dict(original_detail, checks=save('WrongInventory.json', changed)))
    for field in ('semantic_sketches:Profile', 'parameter:Depth', 'active_configuration', 'body_topology'):
        altered = json.loads((home / 'Checks12.json').read_bytes())
        next(c for c in altered if c['field'] == field).update(expected='wrong', actual='wrong')
        substitute(dict(original_detail, checks=save('WrongDetail.json', altered)))
    rows = json.loads((home / 'Checks12.json').read_bytes())
    substitute(dict(original_detail, checks=save('Duplicate.json', rows + [rows[0]])))
    observation = json.loads((home / 'Original.json').read_bytes())
    for state_name in ('opened', 'rebuilt'):
        observation[state_name]['parameters'].append(dict(name='Width', driving=True, unit='m', value=.02))
    observation['edits'][0]['restored'] = observation['rebuilt']
    substitute(dict(original_detail, measurement=save('Unedited.json', observation)))
    renamed = json.loads((home / 'Original.json').read_bytes())
    renamed['edits'][0]['measured']['bodies'] = [dict(state(12)['bodies'][0], name='Renamed')]
    renamed_edit = dict(original_detail['edits'][0])
    edited_checks = json.loads((home / 'Checks12.json').read_bytes())
    next(c for c in edited_checks if c['field'] == 'parameter:Depth').update(expected=13, actual=13)
    renamed_edit['checks'] = save('RenamedChecks.json', edited_checks)
    denied = substitute(dict(original_detail, measurement=save('Renamed.json', renamed), edits=[renamed_edit]))
    if denied['blockers'].get('bundle') != 'invalid driving edit':
        raise ValueError('rename must fail the driving edit gate')
    save('Parts/Additional.SLDPRT', 'new input')
    run(3, manifest, *live)
    save('GeneratedReopen.json', 'changed after submission')
    run(3, manifest)
    print('Simulated process checks passed. No CAD acceptance established.')


if __name__ == '__main__':
    with TemporaryDirectory() as directory:
        exercise(Path(directory))
