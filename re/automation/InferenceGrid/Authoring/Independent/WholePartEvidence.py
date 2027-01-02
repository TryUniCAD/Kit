# SPDX-License-Identifier: MIT
"""Reconcile independently pinned whole-part evidence without starting an oracle."""
from hashlib import sha256
import json
import math
from pathlib import Path
import re

from GapRanking import Compare
from NativeAcceptance.CompareDocument import SemanticEqual, UnorderedEqual
from NativeAcceptance.NeutralSemantics import Expression
from NativeAcceptance.SolidWorksProjection import NativeRows
from NativeAcceptance.VerifyBatch import CheckMeasurement, DesktopLoadClean, HealthyControl, SameValues

CONTROL = 'db1390476325f5817e6f80fb4067a3c6df5cc063315604c133ccbeaafdeac357'
AUDITS = {
    'C1': 'donor_free', 'C2': 'clean_runtime', 'C3': 'lossless_transfer',
    'C9': 'complete_implementation', 'C10': 'blind_generalization', 'C11': 'field_provenance',
    'regression': 'original_replay_and_regression',
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result), 'duplicate evidence key')
    return result


def finite(text):
    number = float(text)
    require(math.isfinite(number), 'nonfinite measurement')
    return number


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_float=finite, parse_constant=lambda value: require(False, value))


def digest(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None


def geometry_changed(before, after):
    left, right = before['bodies'], after['bodies']
    return len(left) == len(right) and any(
        not SemanticEqual(a[k], b[k]) for a, b in zip(left, right, strict=True)
        for k in ('geometry', 'volume_mm3', 'center_mm'))


def verify_semantics(state, fields):
    semantics = state['semantics']
    require(semantics['schema'] == 1 and semantics['gaps'] == [], 'unresolved native semantics')
    require(state['configuration'] and fields['active_configuration'] == state['configuration'],
            'wrong active configuration')
    for group in ('features', 'sketches', 'parameters'):
        for row in semantics[group]:
            name = row['name']
            if group == 'parameters':
                row = dict(row, expression=Expression(row.get('expression'), row.get('dependencies', [])))
            if group == 'sketches':
                entities = row['entities']
                require(entities and UnorderedEqual(entities, entities, unique=True)
                        and all(fields[f'{side}:sketch:{name}:entity_identity'] is True for side in ('decoded', 'native')),
                        'missing or ambiguous sketch entities')
            require(SemanticEqual(fields[f'semantic_{group}:{name}'], row), 'semantic content differs: ' + name)
    require(sorted(s['name'] for s in state['sketches']) == fields['semantic_sketches_inventory'],
            'measured sketch inventory differs')
    for parameter in state['parameters']:
        unit = parameter.get('value_unit', parameter['unit'])
        require(type(parameter['value']) in (int, float) and unit in ('m', 'rad')
                and SameValues(fields['parameter:' + parameter['name']], parameter['value'] * (1000 if unit == 'm' else 1)),
                'parameter value differs from measurement')
    require(state['bodies'] and fields['body_count'] == len(state['bodies'])
            and SameValues(fields['volume_mm3'], sum(body['volume_mm3'] for body in state['bodies'])),
            'body count or total volume differs')
    for index, body in enumerate(state['bodies']):
        prefix = '' if len(state['bodies']) == 1 else f'body:{index}:'
        try:
            verify_body(body, {k[len(prefix):]: v for k, v in fields.items() if k.startswith(prefix)})
        except (ValueError, KeyError) as error:
            raise ValueError(f'body {index}: {error}') from error


def verify_body(body, fields):
    require(SameValues(fields['volume_mm3'], body['volume_mm3'])
            and SameValues(fields['center_mm'], body['center_mm'])
            and body['geometry'] and SemanticEqual(fields['body_geometry'], body['geometry']),
            'volume, center or boundary differs')
    require(fields['body_topology'] == {key: body[key] for key in ('faces', 'edges', 'vertices')},
            'body topology differs from measurement')
    require(all(type(body[k]) is int and body[k] > 0 and body[k] == len(body['geometry'][field])
                for k, field in (('faces', 'faces'), ('edges', 'edges'), ('vertices', 'vertices_mm'))),
            'geometry inventory differs from measured topology')
    for key in ('vertices_mm', 'edges'):
        values = body['geometry'][key]
        require(values and UnorderedEqual(values, values, unique=True)
                and all(fields[f'{side}:brep:{key}:identity'] is True for side in ('decoded', 'native')),
                'missing or ambiguous boundary geometry')


class Evidence:
    def __init__(self, path):
        self.home = path.resolve(strict=True).parent
        self.files = {}
        self.sessions = []
        self.build = None

    def read(self, ref, parent=None, binary=False):
        name, pin = ref['path'], ref['sha256']
        require(isinstance(name, str) and digest(pin) and not Path(name).anchor, 'invalid evidence reference')
        path = ((parent or self.home) / name).resolve(strict=True)
        require(path.is_relative_to(self.home) and path.is_file(), 'evidence outside bundle')
        raw = path.read_bytes()
        require(raw and sha256(raw).hexdigest() == pin, 'empty or changed evidence: ' + name)
        key = path.relative_to(self.home).as_posix()
        require(self.files.setdefault(key, pin) == pin, 'conflicting file pins')
        return pin if binary else decode(raw)

    def verify_files(self):
        for name, pin in self.files.items():
            self.read(dict(path=name, sha256=pin), binary=True)

    def measure(self, ref, expected, parent):
        item = self.read(ref, parent)
        require(item['source_sha256'] == expected and item['application'] == 'solidworks'
                and item['load_errors'] == [] and type(item['documents_after']) is int and DesktopLoadClean(item)
                and CheckMeasurement(item), 'invalid native measurement')
        require(type(item['pid']) is int and item['pid'] > 1 and isinstance(item['nonce'], str)
                and item['nonce'] and isinstance(item['build'], str) and item['build'].strip()
                and self.build in (None, item['build']), 'invalid process or application build')
        self.build = item['build']
        require(all(item['pid'] != s['pid'] and item['nonce'] != s['nonce'] for s in self.sessions),
                'reused native process or session')
        self.sessions.append({k: item[k] for k in ('pid', 'nonce', 'source_sha256')})
        return item

    def batch(self, ref, original, output, revision):
        report = self.read(ref)
        parent = (self.home / ref['path']).resolve().parent
        require(report['schema'] == 2 and report['scope'] == 'native_source_reader_verification'
                and report['application'] == 'solidworks' and report['source_revision'] == revision
                and report['semantic_gaps'] == [] and 'error' not in report
                and all(report[key] is True for key in ('controls_healthy', 'sources_unchanged', 'live_batch_verified')),
                'stale or unverified SOLIDWORKS batch')
        passed(report)
        before = self.measure(report['controls']['before'], CONTROL, parent)
        require(HealthyControl(before), 'unhealthy opening control')
        require([row['source_sha256'] for row in report['cases']] == [original, output],
                'expected exactly the original and generated part in order')
        results = []
        for row in report['cases']:
            passed(row)
            detail = self.read(row['evidence'], parent)
            require(all(detail[key] == value for key, value in row.items() if key != 'evidence')
                    and detail['semantic_gap_count'] == 0 and not detail.get('reason')
                    and self.read(detail['semantic_gaps'], parent) == [], 'case summary differs or has gaps')
            passed(detail)
            observed = self.measure(detail['measurement'], row['source_sha256'], parent)
            rebuilt = observed['rebuilt']
            require(rebuilt['semantics']['gaps'] == [] and detail['edits'], 'missing edit or unresolved semantics')
            require(rebuilt['sketches'] and rebuilt['semantics']['schema'] == 1
                    and all(rebuilt['semantics'][k] for k in ('features', 'sketches', 'parameters')),
                    'incomplete semantic inventory')
            driving = {p['name'] for p in rebuilt['semantics']['parameters'] if p['role'] == 'driving'}
            expected = [p['name'] for p in rebuilt['parameters'] if p['driving'] is True]
            require(set(expected) == driving and len(expected) == len(driving), 'driving inventories disagree')
            require(expected == [edit['parameter'] for edit in detail['edits']], 'incomplete driving edit roster')
            for record, state in zip([detail, *detail['edits']], [rebuilt, *(r['measured'] for r in observed['edits'])], strict=True):
                checks = self.read(record['checks'], parent)
                required = {'body_count', 'volume_mm3', 'feature_tree', 'parameter_names',
                            'semantic_features_inventory', 'semantic_sketches_inventory',
                            'semantic_parameters_inventory'}
                require(required <= {c['field'] for c in checks} and all(
                    c['status'] == 'passed' and c['expected'] is not None and SemanticEqual(c['expected'], c['actual'])
                    for c in checks), 'missing or failed semantic checks')
                by_field = {c['field']: c['actual'] for c in checks}
                require(len(by_field) == len(checks), 'duplicate comparison field')
                verify_semantics(state, by_field)
                native = NativeRows(state)
                require(native and by_field['feature_tree'] == [[p['name'], p['suppressed']] for p in native]
                        and by_field['feature_types'] == [p['type'] for p in native], 'feature tree differs from measurement')
                for group in ('features', 'sketches', 'parameters'):
                    names = [item['name'] for item in state['semantics'][group]]
                    require(names and len(set(names)) == len(names)
                            and by_field['semantic_' + group + '_inventory'] == (names if group == 'features' else sorted(names)),
                            'semantic inventory differs from measurement: ' + group)
                parameters = [p['name'] for p in state['parameters']]
                require(sorted(parameters) == by_field['semantic_parameters_inventory'] and all(type(p['driving']) is bool for p in state['parameters'])
                        and {p['name'] for p in state['parameters'] if p['driving']} == driving
                        and {p['name'] for p in state['semantics']['parameters'] if p['role'] == 'driving'} == driving,
                        'parameter measurements disagree')
                require(by_field['parameter_names'] == sorted(p['name'] for p in state['parameters']),
                        'checks do not describe the measured part')
            edits = []
            for edit, raw in zip(detail['edits'], observed['edits'], strict=True):
                passed(edit)
                require(edit['restored'] is True and edit['geometry_changed'] is True
                        and edit['parameter'] == raw['parameter'] and digest(edit['saved_sha256'])
                        and edit['saved_sha256'] not in (original, output, CONTROL)
                        and all(any(p['name'] == raw['parameter'] and p['unit'] == raw['unit']
                                    and SameValues(p['value'], raw[key]) for p in state['parameters'])
                                for state, key in ((rebuilt, 'original_value'), (raw['measured'], 'edited_value')))
                        and not SameValues(raw['original_value'], raw['edited_value'])
                        and SameValues(raw['restored'], rebuilt)
                        and geometry_changed(rebuilt, raw['measured']), 'invalid driving edit')
                fresh = self.measure(edit['reopened'], edit['saved_sha256'], parent)
                require(SameValues(raw['measured'], fresh['rebuilt']), 'saved edit failed fresh reopen')
                edits.append({key: raw[key] for key in ('parameter', 'original_value', 'edited_value', 'unit', 'measured')})
            results.append(dict(rebuilt=rebuilt, edits=edits))
        after = self.measure(report['controls']['after'], CONTROL, parent)
        require(HealthyControl(after) and SameValues(before['rebuilt'], after['rebuilt']), 'closing control changed')
        for index, (left, right) in enumerate(zip(*(row['rebuilt']['bodies'] for row in results), strict=True)):
            require(SameValues(left, right), f'body {index} differs between original and output')
        require(SameValues(*results), 'original and output differ in geometry, history, parameters or edits')
        return results


def passed(row):
    require(row['status'] == row['measurement_status'] == 'passed' and row['full_semantics_verified'] is True,
            'native assessment incomplete')


def audit(bundle, ref, key, identity, roster=None):
    receipt = bundle.read(ref)
    require(receipt['scope'] == identity and receipt['audit'] == AUDITS[key] and receipt['status'] == 'passed'
            and receipt['failures'] == [] and isinstance(receipt['owner'], str) and receipt['owner'].strip()
            and isinstance(receipt['evidence'], list) and receipt['evidence'], 'missing or mismatched independent audit')
    for item in receipt['evidence']:
        bundle.read(item, binary=True)
    if key == 'C3':
        require(receipt['dropped'] == [] and receipt['missing'] == [] and receipt['unresolved'] == []
                and {'features', 'sketches', 'parameters', 'constraints', 'planes', 'origin', 'bodies', 'geometry'}
                <= receipt['capabilities'].keys() and all(v == 'passed' for v in receipt['capabilities'].values()),
                'incomplete capability transfer')
    if key == 'C2':
        require(receipt['clean_output_sha256'] == identity['output_sha256'], 'clean conversion output differs')
    if key == 'C10':
        blind, training = receipt['blind'], receipt['training']
        require(isinstance(blind, list) and blind and isinstance(training, list) and training
                and all(map(digest, blind + training)) and set(blind).isdisjoint(training)
                and len(set(blind)) == len(blind) and set(blind).isdisjoint(
                    (identity['source_sha256'], identity['output_sha256'], CONTROL))
                and receipt['unvalidated_rules'] == [], 'missing or exposed blind cases')
    if key == 'C11':
        require(receipt['unmapped_fields'] == [] and isinstance(receipt['findings'], list) and receipt['findings']
                and all(name.startswith('re/') and Path(name).as_posix() == name and '..' not in Path(name).parts
                        and name in {item['path'] for item in receipt['evidence']} for name in receipt['findings']),
                'missing field provenance')
    if key == 'regression':
        before, after = (bundle.read(receipt[k]) for k in ('before', 'after'))
        source = identity['source_sha256']
        require(after['reader_revision'] == identity['revision'] and set(after['parts']) == (roster or {source})
                and not after['ranked'] and digest(after['rule_sha256'])
                and after['parts'][source]['strict'] is True
                and all(r['parts'][source]['roster'] and r['parts'][source]['coverage'] for r in (before, after))
                and set().union(*(p['gaps'] for p in before['parts'].values())) == {row['gap'] for row in before['ranked']}
                and all(r['parts'][source]['split'] not in ('holdout', 'quarantine') for r in (before, after)),
                'original replay requires the same unrestricted source and a strict final read')
        comparison = Compare(before, after)
        row = comparison['parts'][source]
        require((row['closed'] or roster and not before['parts'][source]['gaps']) and not any(row[k] for k in ('remaining', 'added', 'moved', 'refused'))
                and receipt['regressions'] == [], 'original gap or regression outstanding')
        closures = closure_roster(before, comparison)
        return dict(receipt, comparison=comparison, replay_candidates=closures)
    return receipt


ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError, OverflowError)


def assess(path, owner_pin, revision, roster=None):
    checks = {key: 'unverified' for key in [*(f'C{i}' for i in range(1, 12)), 'regression']}
    failures, records = {}, {}
    result = dict(complete=False, owner_sha256=owner_pin, checks=checks, blockers=failures, audits=records,
                  scope='one SOLIDWORKS part', vendor_loadable=False, application_usable=False)
    try:
        bundle = Evidence(path)
        result.update(files=bundle.files, sessions=bundle.sessions)
        manifest = bundle.read(dict(path=path.name, sha256=owner_pin))
        if roster is None and manifest['schema'] == 'kit.part-set.v1':
            return assess_set(bundle, manifest, owner_pin, revision)
        require(manifest['schema'] == 'kit.whole-part.v1' and re.fullmatch('[0-9a-f]{40}', revision)
                and manifest['revision'] == revision, 'wrong schema or revision')
        require(isinstance(manifest['options'], dict) and isinstance(manifest['reviewer'], str)
                and manifest['reviewer'].strip(), 'missing conversion options or reviewer')
        result.update(options=manifest['options'], reviewer=manifest['reviewer'], native=manifest['native'])
        require(all(Path(manifest[k]['path']).suffix.lower() == '.sldprt' for k in ('original', 'output')),
                'expected SOLIDWORKS part files')
        original, output = (bundle.read(manifest[k], binary=True) for k in ('original', 'output'))
        require(original != output and CONTROL not in (original, output), 'control or original reused as output')
        identity = dict(revision=revision, source_sha256=original, output_sha256=output)
        result['identity'] = identity
        require(manifest['vendor_loadable'] is True and manifest['application_usable'] is True, 'missing measured attestation')
        require(set(manifest['audits']) <= AUDITS.keys(), 'unknown audit')
        for key in AUDITS:
            try:
                records[key] = audit(bundle, manifest['audits'][key], key, identity, roster)
                checks[key] = 'passed'
            except ERRORS as error:
                failures[key] = str(error)
        observations = bundle.batch(manifest['native'], original, output, revision)
        result.update(measurements=observations, build=bundle.build, tolerances=dict(relative=1e-9, absolute=1e-6,
                      basis='NativeAcceptance.CompareDocument.SameValues, mm and cubic mm'))
        bundle.verify_files()
        for key in ('C4', 'C5', 'C6', 'C7', 'C8'):
            checks[key] = 'passed'
        result['controls'] = [bundle.sessions[0], bundle.sessions[-1]]
        result.update(complete=not failures, vendor_loadable=True, application_usable=True)
        if not failures and roster is None:
            result['verified_closures'] = records['regression']['replay_candidates']
    except ERRORS as error:
        failures['bundle'] = str(error)
    return result


def closure_roster(before, comparison):
    """Count causes once across jobs, and only after every affected original was repaired."""
    owners = {}
    for source, part in before['parts'].items():
        for gap in part['gaps']:
            owners.setdefault(gap, set()).add(source)
    ranked = {row['gap']: row for row in before['ranked']}
    require(len(ranked) == len(before['ranked']) and ranked.keys() == owners.keys(),
            'ambiguous or missing original gap identities')
    verified = {}
    for gap, sources in owners.items():
        row = ranked[gap]
        if 'sources' in row:
            require(set(row['sources']) == sources, 'original gap source roster differs')
        if all(gap in comparison['parts'][source]['closed'] and not comparison['parts'][source]['refused']
               for source in sources):
            verified[gap] = sorted(sources)
    return dict(original_gaps_closed=len(verified), by_gap=verified, original_gaps=len(owners))


def assess_set(bundle, manifest, pin, revision):
    parts, blockers = {}, {}
    result = dict(scope='SOLIDWORKS part set', owner_sha256=pin, parts=parts, blockers=blockers,
                  complete=False, vendor_loadable=False, application_usable=False)
    try:
        roster = manifest['parts']
        require(manifest['revision'] == revision and isinstance(roster, dict) and roster
                and all(map(digest, roster)), 'invalid part set or revision')
        before, after = (bundle.read(manifest[k]) for k in ('before', 'after'))
        for source in set(before['parts']) | set(after['parts']) | set(roster):
            absent = [name for name, entries in [('original', before['parts']), ('final', after['parts']), ('manifest', roster)]
                      if source not in entries]
            if absent:
                blockers[source] = 'missing from ' + ', '.join(absent)
        require(not blockers, 'part manifests differ from original or final ranking')
        comparison = Compare(before, after)
        result.update(comparison=comparison, ranking_sha256=manifest['after']['sha256'])
        outputs, sessions = set(), set()
        for source, ref in roster.items():
            try:
                bundle.read(ref)
                path = (bundle.home / ref['path']).resolve(strict=True)
                child = assess(path, ref['sha256'], revision, set(roster))
                parts[source] = child
                require(child['complete'], 'part evidence failed')
                identity = child['identity']
                output = identity['output_sha256']
                require(identity['source_sha256'] == source and output not in roster and output not in outputs,
                        'substituted source or reused output')
                outputs.add(output)
                nonces = {row['nonce'] for row in child['sessions']}
                require(sessions.isdisjoint(nonces), 'native session reused by another part')
                sessions.update(nonces)
                audit_row = child['audits']['regression']
                require(all(audit_row[k]['sha256'] == manifest[k]['sha256'] for k in ('before', 'after')),
                        'part was assessed against different rankings')
                for name, digest_value in child['files'].items():
                    relative = (path.parent / name).relative_to(bundle.home).as_posix()
                    bundle.read(dict(path=relative, sha256=digest_value), binary=True)
            except ERRORS as error:
                blockers[source] = str(error)
        bundle.verify_files()
        if not blockers:
            result['verified_closures'] = closure_roster(before, comparison)
            result.update(complete=True, vendor_loadable=True, application_usable=True)
    except ERRORS as error:
        blockers['bundle'] = str(error)
    return result
