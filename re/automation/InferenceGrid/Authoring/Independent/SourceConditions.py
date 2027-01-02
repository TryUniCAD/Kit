# SPDX-License-Identifier: MIT
"""List the format conditions that original part files really have, read from their own records."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
KEYS = ('container_version', 'generation', 'native_class', 'schema')
SEEN = {}
TYPED = 'typed operation'
PREDICATES = {'operation_kind': 'kind', 'join_count': 'source_joins',
              'direction_code': 'direction_code', 'termination_code': 'termination_code',
              'second_termination_code': 'second_termination_code', 'instance_count': 'instance_count',
              'selection_kind': 'selection_kind', 'axis_source_kind': 'axis_source_kind'}
TEXT_FIELDS = {'operation_kind', 'axis_source_kind', 'selection_kind'}


def operation_guards(claim):
    required = {*KEYS, 'restrictions', 'operation_kind', 'join_count', 'code_field'}
    allowed = required | PREDICATES.keys()
    if not required <= claim.keys() <= allowed or claim['restrictions'] != TYPED:
        raise ValueError('unenforced condition: incomplete or unknown typed operation restriction')
    if claim['code_field'] not in ('direction_code', 'termination_code', 'second_termination_code'):
        raise ValueError('unenforced condition: unsupported native code field')
    guards = {}
    for key in sorted(claim.keys() - {'restrictions', 'code_field'}):
        value = claim[key]
        if key in TEXT_FIELDS or key == 'native_class':
            valid = isinstance(value, str) and value.isidentifier() and len(value) <= 128
        else:
            valid = type(value) is int and 0 <= value <= 2147483647
        if not valid:
            raise ValueError('unenforced condition: expected a single typed value for ' + key)
        if key in PREDICATES:
            guards[PREDICATES[key]] = [value]
    return guards


def conditions(raw):
    from ClassIdentity import identify_class
    from convert.adapters.solidworks.Container.Archive import ContainerMo
    from convert.adapters.solidworks.Container.Container import SldprtArchive
    from convert.adapters.solidworks.Core.Adapter import NativePartModel
    archive = SldprtArchive.from_bytes(raw)
    model, records = NativePartModel(archive, None), []
    operations = {op.object_id: op for op in model.operations}
    joins = sum(op.kind == 'join' for op in model.operations)
    codes = {op.object_id: op.schema_code for op in model.operations}
    for feature in model.features:
        if feature.native_stream is None or feature.native_offset is None or feature.native_end is None:
            continue
        span = dict(stream=feature.native_stream, offset=feature.native_offset, length=feature.native_end - feature.native_offset)
        typed = identify_class(raw, feature.object_id, span)
        # A rule may name either the typed class schema or the operation schema code; both belong to this record.
        schemas = {typed['schema'], codes.get(feature.object_id)} - {None}
        op = operations.get(feature.object_id)
        scope = {name: getattr(op, name, None) for name in (*PREDICATES.values(), 'family_code', 'operation_code', 'schema_code')}
        scope['source_joins'] = joins
        records.append(dict(object_id=feature.object_id, native_class=typed['native_class'] or feature.class_name,
                            schemas=sorted(schemas), operation_schema=codes.get(feature.object_id),
                            reader_class=feature.class_name, scope=scope))
    return dict(container_version=archive.format_version, generation=ContainerMo(archive.streams), records=records)


def survey(reader, sources):
    """sources is [[path, sha256]]. A separate process keeps one reader per run."""
    wanted = [s for s in sources if (reader, s[1]) not in SEEN]
    if wanted:
        run = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve())], input=json.dumps(dict(reader=reader, sources=wanted)),
                             capture_output=True, text=True)
        if run.returncode:
            raise ValueError('source conditions unavailable: ' + run.stderr.strip()[-400:])
        SEEN.update({(reader, s[1]): row for s, row in zip(wanted, json.loads(run.stdout), strict=True)})
    return [SEEN[reader, s[1]] for s in sources]


def matches(claimed, actual):
    """A listed condition admits any of its values."""
    return str(actual) in {str(v) for v in (claimed if isinstance(claimed, list) else [claimed])}


def mismatch(rule_conditions, part, object_id=None):
    """Explain why no record of this part, or not the named one, has the claimed conditions."""
    if 'reason' in part:
        return part['reason']
    for key in ('container_version', 'generation'):
        if not matches(rule_conditions[key], part[key]):
            return f'{key} is {part[key]!r}, the rule claims {rule_conditions[key]!r}'
    records = [r for r in part['records'] if object_id is None or r['object_id'] == object_id]
    if rule_conditions.get('restrictions') == TYPED:
        guards = operation_guards(rule_conditions)
        records = [r for r in records if r['reader_class'] == rule_conditions['native_class']
                   and r['operation_schema'] == rule_conditions['schema']
                   and all(type(r['scope'][k]) is type(v[0]) and r['scope'][k] == v[0] for k, v in guards.items())]
    if not any(matches(rule_conditions['native_class'], r['native_class']) and any(matches(rule_conditions['schema'], s) for s in r['schemas']) for r in records):
        return f"no record has class {rule_conditions['native_class']!r} with schema {rule_conditions['schema']!r}"
    return None


def main():
    request = json.load(sys.stdin)
    reader = Path(request['reader']).resolve() / 'src'
    sys.path[:0] = [str(reader), str(HERE)]
    from RuleContract import pinned_bytes
    import convert
    if not Path(convert.__file__).resolve().is_relative_to(reader):
        raise ValueError('another reader was imported')
    result = []
    for path, pin in request['sources']:
        try:
            result.append(conditions(pinned_bytes(path, pin, ROOT)))
        except Exception as error:
            result.append(dict(reason='unreadable: ' + type(error).__name__ + ': ' + str(error)[:300]))
    json.dump(result, sys.stdout)


if __name__ == '__main__':
    main()
