# SPDX-License-Identifier: MIT
"""Score the unchanged principal-plane direction rule once on the bound SOLIDWORKS captures."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[2])]

import RunPrincipalBossDirection as earlier
from RunPrincipalBossDirection import METHODS, READER_REV, ROOT, SPLIT, checked, digest, loaded, named, unit

HOME = ROOT / 're/automation/Acceptance/PrincipalBossDirectionCapture'
RECORDED = ROOT / 're/automation/Acceptance/PrincipalBossDirection/Run/Knowledge.json'
TAGS = ('Source', 'EditedControl')
ERRORS = (ValueError, KeyError, TypeError, IndexError, AttributeError)


def write(path, value):
    # The earlier runner writes CRLF on Windows, which Git would change after the hash is pinned.
    with path.open('x', encoding='utf-8', newline='\n') as out:
        out.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def bound(folder, recorded):
    """The saves of the binding, with every returned file still as it was bound. Nothing is parsed as a part."""
    binding, split = json.loads((HOME / 'Binding.json').read_bytes()), (HOME / 'Split.json').read_bytes()
    if (binding['status'] != 'bound' or binding['synthetic'] is not False or binding['split']['sha256'] != digest(split)
            or any(binding[k] != recorded[k] for k in ('rule_id', 'rule_sha256', 'reader_revision'))):
        raise ValueError('binding does not cover this split, rule and reader')
    cases = {}
    for save in binding['saves']:
        if digest((folder / save['record_file']).read_bytes()) != save['record_sha256'] or digest((folder / save['source_file']).read_bytes()) != save['source_sha256']:
            raise ValueError('returned file changed since binding: ' + save['save'])
        cases.setdefault(save['case_id'], {})[save['save'].removeprefix('D' + save['case_id'][:10])] = save
    if len(cases) != 6 or any(set(c) != set(TAGS) for c in cases.values()):
        raise ValueError('binding is not six cases of two saves')
    return cases


def measured_direction(records):
    """More depth moves the centre of mass along the extrusion. The plane, the reversal and the request are not read."""
    first, second = records
    sign = 1 if second['volume_mm3'] > first['volume_mm3'] else -1
    return unit([sign * (b - a) for a, b in zip(first['centre_of_mass_mm'], second['centre_of_mass_mm'], strict=True)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reader', type=Path, required=True)
    parser.add_argument('--returned', type=Path, default=HOME / 'Returned', help='the 12 bound parts and records')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stop-before-validation', action='store_true', help='check the harness on earlier evidence without reading a captured part')
    args = parser.parse_args()
    reader = args.reader.resolve(strict=True)
    git = lambda *a: subprocess.check_output(['git', '-C', str(reader), *a], text=True).strip()
    if git('rev-parse', 'HEAD') != READER_REV or git('status', '--porcelain', '--untracked-files=no'):
        raise ValueError('reader revision or working tree changed')
    sys.path.insert(0, str(reader / 'src'))
    from PrincipalBossDirection import observe
    split, recorded = json.loads(SPLIT.read_bytes()), json.loads(RECORDED.read_bytes())
    observe((ROOT / split['training'][0]['sources'][0]['path']).read_bytes())
    harness = named(Path(__file__).resolve())
    implementation = [p for p in loaded() if p['path'] != harness]
    if implementation != recorded['implementation']:
        raise ValueError('rule implementation differs from its recorded run')
    from RuleGate import agrees
    cases = bound(args.returned.resolve(strict=True), recorded)

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    common = {k: recorded[k] for k in ('schema_version', 'rule_id', 'family', 'implementation', 'rule_sha256', 'reader_revision', 'publication', 'native_acceptance')}
    references, totals = [], {}

    def emit(name, role, lineage, rows, extra=()):
        known = {p['path'] for p in implementation}
        inputs = [Path(earlier.__file__).resolve(), SPLIT, *extra]
        pins = [p for p in loaded() if p['path'] not in known] + [dict(path=named(p), sha256=digest(p.read_bytes())) for p in inputs]
        value = dict(common, role=role, lineage=lineage, rows=rows, roster=list(dict.fromkeys(r['source_sha256'] for r in rows)), harness_and_dependencies=pins)
        if role == 'validation':
            value['validation_evidence'] = 'disclosed_disjoint'
        path = output / (name + '.json')
        write(path, value)
        references.append(dict(path=named(path), sha256=digest(path.read_bytes()), role=role))
        totals[name] = {str(k): sum(r['matched'] is k for r in rows) for k in (True, False, None)}

    def score(base, raw):
        try:
            predicted = observe(raw)['direction']
        except ERRORS as error:
            return dict(base, field='direction', predicted=None, matched=None, reason='rule held: ' + str(error))
        return dict(base, field='direction', predicted=predicted, matched=agrees('direction', predicted, base['measured'], 'unitless'))

    def compare(role):
        rows, wrong = [], []
        for case in split[role]:
            truth = json.loads(checked(case['measurement']))
            for source in case['sources']:
                base = dict(source_sha256=source['sha256'], source_path=source['path'], measurement_sha256=case['measurement']['sha256'],
                            measurement_path=case['measurement']['path'], measured=METHODS[case['method']](truth, source['path'].rsplit('/', 1)[1]), reason=None)
                rows.append(score(base, checked(source)))
                predicted = rows[-1]['predicted']
                for field, value in () if predicted is None else (('wrong-reverse', [-v + 0.0 for v in predicted]), ('wrong-axis', predicted[1:] + predicted[:1])):
                    wrong.append(dict(base, field=field, predicted=value, matched=not agrees(field, value, base['measured'], 'unitless')))
        return rows, wrong

    rows, wrong = compare('training')
    emit('Training', 'training', split['lineage']['training'], rows)
    emit('Negative', 'negative', split['lineage']['training'], wrong)
    if any(r['matched'] is not True for r in rows + wrong):
        raise SystemExit('training did not support the rule; the captures were not read: ' + json.dumps(totals))
    rows, _ = compare('regression')
    emit('Regression', 'regression', split['lineage']['regression'], rows)
    if any(r['matched'] is not True for r in rows):
        raise SystemExit('regression did not support the rule; the captures were not read: ' + json.dumps(totals))
    if args.stop_before_validation:
        print(json.dumps(totals, sort_keys=True))
        return
    rows = []
    for _, case in sorted(cases.items()):
        paths = [args.returned.resolve() / case[t]['record_file'] for t in TAGS]
        direction = measured_direction([json.loads(p.read_bytes()) for p in paths])
        for tag, record in zip(TAGS, paths):
            source = args.returned.resolve() / case[tag]['source_file']
            rows.append(score(dict(source_sha256=case[tag]['source_sha256'], source_path=named(source), measurement_sha256=case[tag]['record_sha256'],
                                   measurement_path=named(record), measured=direction, reason=None), source.read_bytes()))
    emit('Validation', 'validation', 'SOLIDWORKS saves made for the frozen PrincipalBossDirectionCapture split', rows,
         [HOME / 'Split.json', HOME / 'Binding.json', *(args.returned.resolve() / s['record_file'] for c in cases.values() for s in c.values())])
    write(output / 'Knowledge.json', dict(common, status='candidate', write_rule=False, evaluations=references, counterexamples=[],
          statement=recorded['statement'], fields=recorded['fields'], conditions=recorded['conditions'],
          uncertainty=['this is the fifth validation set of an unchanged formula; attempts 1, 2 and 4 were held and attempt 3 could not tell the rule from a constant answer',
                       'the rule refused all ten thin walls of attempt 4; they are outside its scope and are not in these evaluations',
                       'the captures are six simple profiles made by one script in one SOLIDWORKS 2026 session, one boss on an otherwise empty part',
                       'the captures are called disclosed_disjoint, not blind: the same agent made and scored them',
                       'both saves of a case share one measured direction, so there are six independent directions, not twelve',
                       'negatives are wrong answers on training parts; refusal of parts outside the scope is not measured by them',
                       'the axis comes from the sketch record, which belongs to another feature', 'no native acceptance or write rule']))
    print(json.dumps(totals, sort_keys=True))
    if totals['Validation']['True'] != len(rows):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
