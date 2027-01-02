# SPDX-License-Identifier: MIT
"""Replay one established two-direction mapping in a disposable reader. Never promotes a rule."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from RuleToReader import CODES, READER, ROOT, Sha, atomic, checkout, emit, outside, read, require
from SourceConditions import TYPED, mismatch, survey


def run(output, revision):
    output.mkdir(parents=True, exist_ok=False)
    fixtures = ROOT / 're/solidworks/Fixtures/ExtrusionPrimary'
    manifest = json.loads((fixtures / 'Manifest.json').read_bytes())
    sources = {row['source_sha256']: str(fixtures / row['fixture']) for row in manifest['sources']}
    target, = [pin for pin, path in sources.items() if Path(path).name == 'TwoDirection.SLDPRT']
    expected = {row['source_sha256'] for row in manifest['sources'] if row['case_recipe'] == 'extrude-two-direction'}
    require({Path(sources[pin]).name for pin in expected} == {'TwoDirection.SLDPRT', 'InchUnits.SLDPRT'}
            and {Path(sources[pin]).name for pin in sources.keys() - expected} == {'OffsetStart.SLDPRT', 'ThinWall.SLDPRT'},
            'unexpected control roster')
    base = checkout(ROOT, output / 'Base', revision)
    candidate = checkout(ROOT, output / 'Candidate', revision)
    spec = dict(target='end_condition', enum='ExtrusionEndCondition', values={'0': 'blind'})
    reference = read(base, sources, output / 'Reference.json', spec['target'])
    require(all('error' not in row for row in reference.values()), 'reference reader failed on a control')
    part, = survey(str(base), [[sources[target], target]])
    atomic(output / 'Scope.json', part)
    records = [r for r in part['records'] if r['scope']['kind'] == 'join'
               and r['scope']['termination_code'] == r['scope']['second_termination_code'] == 0]
    require(len(records) == 1, 'expected one two-direction blind operation')
    record, = records
    scope = record['scope']
    conditions = dict(container_version=part['container_version'], generation=part['generation'],
                      native_class=record['native_class'], schema=record['operation_schema'],
                      operation_kind='join', join_count=scope['source_joins'], second_termination_code=0,
                      restrictions=TYPED, code_field='termination_code')
    codes = {key: {scope[key]} for key in CODES}
    require(mismatch(conditions, part, record['object_id']) is None, 'fixture outside typed scope')
    for reader in (base, candidate):
        path = reader / READER / 'Core/Extrusion/ReadEndMode.py'
        original = path.read_bytes()
        line = b'        return ExtrudeEnd.BLIND'
        require(original.count(line) == 1, 'unexpected primary mapping')
        path.write_bytes(original.replace(line, b'        return f"native:{CodeValue}"'))
    before = read(base, sources, output / 'Before.json', spec['target'])
    require(all(reference[pin] != before[pin] for pin in sources), 'a control did not exercise the removed mapping')
    refused = []
    for change in (dict(unknown=True), dict(join_count=True), dict(code_field='unsupported'), dict(schema=[conditions['schema']])):
        try:
            emit(candidate, dict(conditions, **change), spec, codes)
        except ValueError as error:
            require('unenforced condition' in str(error), str(error))
            refused.append(next(iter(change)))
        else:
            raise ValueError('unsupported condition was accepted')
    guards, sites = emit(candidate, conditions, spec, codes)
    after = read(candidate, sources, output / 'After.json', spec['target'])
    changed = outside(before, after, spec, dict(conditions=conditions), base, sources, guards)
    require(changed == sorted(expected) and all(after[key] == reference[key] for key in expected),
            'the generated reader did not restore both two-direction saves')
    require(all(after[key] == before[key] for key in sources.keys() - expected), 'unrelated control changed')
    report = dict(reader_revision=revision, changed=changed, unchanged=sorted(set(sources) - set(changed)),
                  conditions=conditions, guards=guards, sites=sites, refused=refused,
                  evidence={file.name: sha256(file.read_bytes()).hexdigest() for file in output.glob('*.json')
                            if not file.name.endswith('.Request.json')},
                  native_acceptance='not_established', rule_promoted=False)
    atomic(output / 'Receipt.json', report)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--reader-revision', required=True, type=Sha)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.output.resolve(), args.reader_revision)
