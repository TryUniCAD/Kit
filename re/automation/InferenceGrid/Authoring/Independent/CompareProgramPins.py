# SPDX-License-Identifier: MIT

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
from types import FunctionType

import GapIntake

REFERENCE_REVISION = '74a0559fe8f8aad11126822c93d4fa8f27b0b695'
AUTOMATION = PurePosixPath('re/automation')
INDEPENDENT = AUTOMATION / 'InferenceGrid/Authoring/Independent'
CAPTURE = AUTOMATION / 'CaptureTools'
API = PurePosixPath('re/solidworks/PlannerCatalog/Sources/ApiSnapshot.json')
ENTRY = INDEPENDENT / 'DecisionWorker.py'
REPORT_TOOLS = frozenset({API, *(INDEPENDENT / name for name in (
    'DecisionWorker.py', 'RecordClasses.py', 'ManagerPairReplay.py', 'ManagerAppearance.py',
    'ConfigLengthReplay.py', 'CutListBoundary.py', 'ClassIdentity.py', 'FolderRecords.py',
))})
DECISIONS = {'design_decision', 'identify_class', 'incomplete_controls', 'missing_primitive', 'read_folder_record'}
STATIC_JSON = frozenset({API, AUTOMATION / 'FeatureRecipeSpecs.json', AUTOMATION / 'PairSpecs.json'})
PROGRAM_DIRS = {CAPTURE / 'Catalogue/Recipes', CAPTURE / 'Catalogue/SolidWorks/Programs'}
EVIDENCE_NAMES = re.compile(r'archive|corpus|evidence|fixture|held[-_ ]?out|hold[-_ ]?out|intake|live[-_ ]?data|measurement|quarantine|retained|roster', re.I)
SHA256 = re.compile(r'[0-9a-f]{64}')
GIT_ID = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})')
METADATA_LIMIT = 4 * 1024 * 1024
EVIDENCE = ('retained and returned saves', 'archive and corpus inputs', 'reader and rule behavior')


def source_path(path):
    if path in STATIC_JSON:
        return True
    if path.parent == INDEPENDENT:
        return path.suffix == '.py'
    if not path.is_relative_to(CAPTURE):
        return False
    if any(EVIDENCE_NAMES.search(parent) for parent in path.relative_to(CAPTURE).parts[:-1]):
        return False
    if path.suffix in {'.py', '.cs'}:
        return True
    return path.parent in PROGRAM_DIRS and path.suffix == '.json' and not EVIDENCE_NAMES.search(path.name)


class Candidate:
    def __init__(self, checkout, revision):
        self.checkout = checkout.resolve(strict=True)
        self.revision = revision
        self.env = {key: value for key, value in os.environ.items() if not key.upper().startswith('GIT_')}
        self.env.update(GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1',
                        GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='')
        if not GIT_ID.fullmatch(revision):
            raise ValueError('candidate revision must be a full lowercase commit ID')
        top = Path(os.fsdecode(self.git('rev-parse', '--show-toplevel').rstrip(b'\r\n')))
        if self.checkout != top.resolve() or self.git('rev-parse', '--verify', 'HEAD^{commit}').strip().decode() != revision:
            raise ValueError('candidate checkout root and HEAD must match the supplied commit')
        listing = self.git('ls-tree', '-r', '-z', '--full-tree', revision, '--',
                           str(INDEPENDENT), str(CAPTURE), *sorted(map(str, STATIC_JSON)))
        self.source = {}
        self.nonregular = set()
        self.raw = {}
        for record in filter(None, listing.split(b'\0')):
            attributes, name = record.split(b'\t', 1)
            path = PurePosixPath(name.decode('utf-8'))
            if source_path(path):
                mode, kind, oid = attributes.decode('ascii').split()
                if kind == 'blob' and mode in {'100644', '100755'}:
                    self.source[path] = oid
                else:
                    self.nonregular.add(path)
        if ENTRY not in self.source:
            raise ValueError('candidate DecisionWorker.py must be a tracked regular source file')

    def git(self, *args, data=None):
        result = subprocess.run(['git', '--no-replace-objects', '-c', 'protocol.allow=never', '-C',
                                 str(self.checkout), *args], input=data, capture_output=True,
                                env=self.env, timeout=60, check=False)
        if result.returncode:
            raise ValueError(f'local git {args[0]} failed: {result.stderr.decode(errors="replace").strip()}')
        return result.stdout

    def warm_capture_sources(self):
        oids = sorted({oid for path, oid in self.source.items() if path.is_relative_to(CAPTURE)})
        if not oids:
            return
        batch = self.git('cat-file', '--batch', data=('\n'.join(oids) + '\n').encode())
        offset = 0
        for oid in oids:
            header_end = batch.index(b'\n', offset)
            header = batch[offset:header_end].decode().split()
            if len(header) != 3 or header[:2] != [oid, 'blob']:
                raise ValueError('candidate program blob unavailable')
            end = header_end + 1 + int(header[2])
            if batch[end:end + 1] != b'\n':
                raise ValueError('candidate program blob response is incomplete')
            self.raw[oid] = batch[header_end + 1:end]
            offset = end + 1

    def read(self, path):
        oid = self.source[path]
        if oid not in self.raw:
            self.raw[oid] = self.git('cat-file', 'blob', oid)
        return self.raw[oid]


def program_pins(candidate):
    class SourcePath(PurePosixPath):
        def resolve(self):
            return self

        def is_file(self):
            return self.is_relative_to(root) and self.relative_to(root) in candidate.source

        def read_bytes(self):
            return candidate.read(self.relative_to(root))

        def rglob(self, pattern):
            return self.glob('**/' + pattern)

        def glob(self, pattern):
            return (root / path for path in sorted(candidate.source)
                    if (root / path).is_relative_to(self) and (root / path).relative_to(self).full_match(pattern))

    def fail_retained(*_):
        raise ValueError('retained input access is outside this diagnostic')

    candidate.warm_capture_sources()
    root = SourcePath('/candidate')
    marker = 'excluded historical evidence'
    environment = vars(GapIntake).copy()
    environment.update(Path=SourcePath, ROOT=root, HERE=root / INDEPENDENT, retained=fail_retained, digest=list)
    for name in ('mentioned', 'named_files', 'dependencies'):
        environment[name] = FunctionType(environment[name].__code__, environment, name)
    rows = environment['dependencies']([str(root / ENTRY)], saves=marker)
    return {PurePosixPath(path): pin for path, pin in rows if path != 'retained saves'}


def unique_mapping(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f'duplicate JSON key: {key}')
        value[key] = item
    return value


def history(path):
    if path.suffix.lower() != '.json' or not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError('history must be an explicit regular JSON file')
    with path.open('rb') as stream:
        raw = stream.read(METADATA_LIMIT + 1)
    if len(raw) > METADATA_LIMIT:
        raise ValueError('history metadata exceeds 4 MiB')
    data = json.loads(raw, object_pairs_hook=unique_mapping)
    if not isinstance(data, dict) or any(not isinstance(data.get(key), str) or not data[key]
                                         for key in ('gap', 'decision', 'reader_revision')):
        raise ValueError('history requires gap, decision and reader_revision text')
    if data['decision'] not in DECISIONS:
        raise ValueError('history must describe a DecisionWorker decision')
    if 'tools' in data:
        if type(data.get('schema_version')) is not int or data['schema_version'] != 1 or not isinstance(data['tools'], dict):
            raise ValueError('expected schema version 1 Decision.json with a tools object')
        if any(not isinstance(pin, str) or not SHA256.fullmatch(pin) for pin in data['tools'].values()):
            raise ValueError('every historical tool pin must be a lowercase SHA-256 digest')
        return data, sha256(raw).hexdigest(), 'decision_report'
    if not {'phase', 'worker', 'sources', 'experiment', 'evidence'} <= data.keys() or data['phase'] is not None:
        raise ValueError('expected Decision.json or an offline DecisionWorker gap_items.identity JSON object')
    if data['worker'] is not None and (not isinstance(data['worker'], str) or not SHA256.fullmatch(data['worker'])):
        raise ValueError('historical worker pin must be null or a lowercase SHA-256 digest')
    return data, sha256(raw).hexdigest(), 'gap_identity'


def compare(data, history_sha, kind, candidate, proposed):
    checks = []
    unverified_pins = 0
    recorded = set()
    for name, old in sorted(data.get('tools', {}).items()):
        path = PurePosixPath(name)
        if path.as_posix() != name or path not in proposed.keys() | REPORT_TOOLS or path in candidate.nonregular:
            unverified_pins += 1
            continue
        recorded.add(path)
        current = proposed.get(path)
        if current is None and path in candidate.source:
            current = sha256(candidate.read(path)).hexdigest()
        status = 'unchanged' if old == current else 'changed' if current else 'absent_at_candidate'
        checks.append({'path': name, 'historical_sha256': old, 'candidate_sha256': current, 'status': status})
    return {
        'gap': data['gap'],
        'decision': data['decision'],
        'recorded_reader_revision': data['reader_revision'],
        'history_kind': kind,
        'history_sha256': history_sha,
        'tool_comparison': checks,
        'candidate_program_paths_without_historical_pins': sorted(str(path) for path in proposed.keys() - recorded),
        'unverifiable': {
            'evidence': EVIDENCE,
            'historical_worker_pin': ('aggregate only' if data.get('worker') else 'unavailable'),
            'historical_tool_pins_outside_comparison': unverified_pins,
        },
    }


def main():
    parser = argparse.ArgumentParser(description='Compare recorded decision tool pins with a pinned checkout.')
    parser.add_argument('--candidate-checkout', type=Path, required=True)
    parser.add_argument('--candidate-revision', required=True)
    parser.add_argument('--history', type=Path, action='append', required=True)
    args = parser.parse_args()
    try:
        records = [history(path) for path in args.history]
        candidate = Candidate(args.candidate_checkout, args.candidate_revision)
        proposed = program_pins(candidate)
        report = {'schema_version': 1, 'candidate_revision': candidate.revision,
                  'reference_revision': REFERENCE_REVISION,
                  'pin_logic_sha256': sha256(Path(GapIntake.__file__).read_bytes()).hexdigest(),
                  'histories': [compare(*record, candidate, proposed) for record in records]}
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f'error: {error}\n')


if __name__ == '__main__':
    main()
