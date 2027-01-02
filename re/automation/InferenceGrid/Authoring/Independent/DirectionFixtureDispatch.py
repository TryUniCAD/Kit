# SPDX-License-Identifier: MIT
"""Plan and run one owner-authorized principal direction cohort in two fresh processes."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import DirectionCaptureRequests as Capture
import TangentFixtureDispatch as Owned
from RuleContract import HEX, load, require, sha

SCHEMA = 'kit-direction-pairs/1'
PHASES = ('direction-author', 'direction-reopen')
REQUEST = 'DirectionPlan.json'
ADMISSION = 'DirectionAdmission.json'
REPORT = 'DirectionReport.json'
BUDGET = 12


def plan(split_path, split_hash, revision):
    path = Capture.checked_path(split_path)
    raw = path.read_bytes()
    require(sha(raw) == split_hash, 'direction split changed')
    Capture.check_frozen_pin(revision, raw)
    split = load(raw)
    require(split['kind'] == 'principal-boss-direction-capture-split' and split['schema_version'] == 1
            and split['status'] == 'frozen_before_capture' and split['capture_authorized'] is False
            and split['publication'] is False and split['native_acceptance'] == 'not_established',
            'unrecognized direction split')
    Capture.check_roster(split['cases'])
    require(split['roles'] == {'validation': sorted(c['case_id'] for c in split['cases'])}
            and all(c['role'] == 'validation' for c in split['cases']), 'expected validation-only pairs')
    require(all(split[k] == v for k, v in Capture.rule_state().items()), 'frozen rule changed')
    require(split['generator'] == dict(path=Path(Capture.__file__).relative_to(Capture.ROOT).as_posix(),
                                       sha256=Owned.Pin(Path(Capture.__file__))), 'request generator changed')
    prior_pins, prior = Capture.prior_values()
    require(prior_pins == split['prior_evidence'], 'prior evidence changed')
    requests = []
    for case in split['cases']:
        for entry in case['saves']:
            name = entry['save']
            require(Capture.SAVE.fullmatch(name) and entry['request'] == 'Requests/' + name + '.json',
                    'invalid frozen request name')
            data = Capture.checked_path(path.parent / entry['request']).read_bytes()
            require(sha(data) == entry['request_sha256'], 'frozen request changed')
            item = Capture.check_request(load(data))
            require(item['save'] == name and item['seed'] == split['seed'] and item['case_id'] == case['case_id'],
                    'wrong direction control')
            requests.append(item)
    require(Capture.plan_checks(requests, prior) == split['plan_checks'], 'direction discrimination changed')
    saves = [dict(save=row['save'], case_id=row['case_id'], **{key: row['part'][key]
             for key in ('sketch_plane', 'reverse_direction', 'depth_mm', 'profile_mm')}) for row in requests]
    return Owned.Record(dict(schema=SCHEMA, split_sha256=split_hash, saves=saves)), requests


def ValidateRequest(raw):
    obj = load(raw)
    require(obj['schema'] == SCHEMA and HEX.fullmatch(obj['split_sha256']) and len(obj['saves']) == BUDGET,
            'invalid direction request')


def CheckPlan(profile, raw):
    expected, requests = plan(profile['split'], profile['split_sha256'], profile['frozen_revision'])
    require(expected == raw and sha(raw) == profile['plan_sha256'], 'direction plan differs from frozen controls')
    return requests


def Ledger(claims):
    return claims / 'DirectionFixture.sqlite3'


def Scope(profile, snapshot):
    require(all(isinstance(pin, str) and HEX.fullmatch(pin) for pin in
                (profile['sha256'], profile['plan_sha256'], profile['split_sha256'], snapshot)),
            'missing config, plan, split or owner status digest')
    config = Owned.Canonical(profile['config'])
    settings = Owned.Read(config, profile['sha256'])
    require(type(profile['capture_budget']) is int and profile['capture_budget'] == BUDGET
            and settings['direction_fixture'] == {key: profile[key] for key in
                ('capture_budget', 'directory', 'split', 'split_sha256', 'frozen_revision', 'plan_sha256')}
            and type(settings['direction_fixture']['capture_budget']) is int, 'missing exact owner allowance')
    require(Owned.Canonical(settings['direction_python']) == Path(sys.executable)
            and Owned.Pin(Path(sys.executable)) == settings['direction_python_sha256'], 'wrong fixture interpreter')
    root = Owned.Canonical(settings['capture_root'])
    revision = settings['capture_revision']
    require(root == Capture.ROOT, 'direction capture root changed')
    Owned.Worktree(root, revision)
    claims = Owned.Canonical(config.parent / 'ProgressCapture')
    Owned.CheckFile(claims / 'Owner.sqlite3')
    output = Capture.checked_path(Owned.Canonical(profile['directory']))
    require(output.is_dir() and not output.is_relative_to(root) and not output.is_relative_to(config.parent),
            'direction output requires a separate private folder')
    require(isinstance(settings['host_sha256'], str) and HEX.fullmatch(settings['host_sha256']),
            'missing direction host digest')
    host = Owned.Canonical(settings['host'])
    native = Owned.Read(host, settings['host_sha256'])
    require(native['verification_mode'] == 'fresh_process' and not native.get('routine_queue')
            and type(native['desktop_workers']) is int and native['desktop_workers'] > 0,
            'direction phases require the fresh desktop owner')
    for key in ('executable', 'interop_assembly'):
        require(Owned.Canonical(native[key]).is_file(), 'missing native host input')
    scope = config, host, native, output, claims, revision
    Check(profile, snapshot, scope)
    return scope


def Check(profile, snapshot, scope):
    config, host, native, output, _, revision = scope
    settings = Owned.Read(config, profile['sha256'])
    require(settings['capture_revision'] == revision and Owned.Read(host, settings['host_sha256']) == native
            and Capture.checked_path(output) == output and not (output / 'Stop.json').exists()
            and Owned.Pin(Capture.checked_path(profile['split'])) == profile['split_sha256'],
            'direction inputs changed or stopped')
    for recipe in ('P03', Capture.RULE_ID):
        Owned.Guard(config, snapshot, 'family:extrude:boss-base-extrude', recipe)


def capacity():
    from CaptureTools.Catalogue.SolidWorks.DesktopCatalogue import InitialRequirements
    from EncoderRoundTrip.DesktopCapacity import memory_status
    rss, commit = InitialRequirements(BUDGET, BUDGET)
    memory = memory_status()
    require(memory['available_physical_bytes'] >= rss and memory['available_commit_bytes'] >= commit,
            'insufficient direction capture capacity')


def CheckCapacity(profile):
    capacity()
    require(not split_claim(profile).exists(), 'split already claimed by a capture owner')


def split_claim(profile):
    settings = Owned.Read(Owned.Canonical(profile['config']), profile['sha256'])
    directory = Owned.Canonical(settings['direction_claims'])
    require(directory.is_dir() and not directory.is_relative_to(Capture.ROOT)
            and not directory.is_relative_to(Path(profile['directory'])), 'invalid direction claims directory')
    return directory / (profile['split_sha256'] + '.claim')


def BeforeCharge(profile, raw):
    CheckPlan(profile, raw)
    capacity()


def BeforeLaunch(profile, raw, phase):
    BeforeCharge(profile, raw)
    claim = split_claim(profile)
    if phase == PHASES[0]:
        require(not claim.exists(), 'direction split already attempted')
        require(not (Path(profile['directory']) / 'Parts').exists(), 'occupied direction output')
        Owned.WriteNew(claim, Owned.Record(profile))
    else:
        Owned.CheckFile(claim)
        require(Owned.Read(claim) == profile, 'split claim changed')


def AuthorSeal(output, plan_hash):
    target = output / 'DirectionAuthor.json'
    Owned.CheckFile(target)
    digest = Owned.Pin(target)
    row = Owned.Read(target, digest)
    require(row['schema'] == SCHEMA and row['request_sha256'] == plan_hash
            and row['native_acceptance'] == 'not_established' and isinstance(row['build'], str) and row['build'],
            'invalid direction author')
    owner = Owned.NativePhase(output, PHASES[0], row['authoring_pid'])
    files = Owned.Read(output / REQUEST, plan_hash)['saves']
    require(len(files) == len(row['saves']) == len({s['sha256'] for s in row['saves']}) == BUDGET,
            'missing or repeated direction saves')
    for request, saved in zip(files, row['saves'], strict=True):
        name = request['save'] + '.SLDPRT'
        path = Capture.checked_path(output / 'Parts' / name)
        Owned.CheckFile(path)
        require(saved['file'] == name and 0 < saved['size_bytes'] == path.stat().st_size
                and saved['sha256'] == Owned.Pin(path) and saved['save_errors'] == saved['save_warnings'] == 0,
                'direction archive changed')
    return dict(receipt_sha256=digest, owner=owner, build=row['build'], saves=row['saves'])


def ReopenSeal(output, plan_hash, author):
    target = output / 'DirectionReopen.json'
    Owned.CheckFile(target)
    digest = Owned.Pin(target)
    row = Owned.Read(target, digest)
    owner = Owned.NativePhase(output, PHASES[1], row['reopen_pid'])
    require(row['schema'] == SCHEMA and row['request_sha256'] == plan_hash
            and row['author_sha256'] == author['receipt_sha256'] and row['build'] == author['build']
            and row['authoring_pid'] == author['owner']['pid'] != owner['pid']
            and author['owner']['created'] < owner['created'] and row['native_acceptance'] == 'not_established',
            'separate same-build direction reopen required')
    profile = Owned.Read(output / ADMISSION)['profile']
    claim = split_claim(profile)
    Owned.CheckFile(claim)
    require(Owned.Read(claim) == profile, 'split owner changed before completion')
    requests = CheckPlan(profile, (output / REQUEST).read_bytes())
    folder = Capture.checked_path(output / 'Parts')
    require({p.name for p in folder.iterdir()} == {name for r in requests for name in (r['file'], r['record']['file'])},
            'direction folder roster changed')
    pairs = {}
    for request, saved, observed in zip(requests, author['saves'], row['observations'], strict=True):
        path = folder / request['record']['file']
        Owned.CheckFile(path)
        raw = path.read_bytes()
        require(observed['file'] == saved['file'] == request['file'] and observed['sha256'] == saved['sha256']
                and sha(raw) == observed['measurement_sha256'], 'direction sidecar changed')
        measurement = load(raw)
        Capture.check_record(measurement, request, saved['sha256'])
        require(measurement['synthetic'] is False and measurement['solidworks_revision'] == row['build'],
                'wrong direction measurement origin')
        pairs.setdefault(request['case_id'], {})[request['save'][11:]] = request, measurement
    for pair in pairs.values():
        (first, a), (second, b) = (pair[key] for key in Capture.TAGS)
        Capture.check_pair(first, second, a, b)
    return dict(receipt_sha256=digest, owner=owner, status='measured', reason=None)


# Only the two charged files and the launcher's paired pre-mutex logs can precede a busy refusal.
def BusyFiles(output, admission, pin):
    Capture.checked_path(output)
    names = {path.name for path in output.iterdir()}
    charged = {REQUEST, ADMISSION}
    logs = {PHASES[0] + suffix for suffix in ('.log', '.stderr.log')}
    if names not in (charged, charged | logs):
        return {}
    files = {}
    for name in sorted(names):
        path = output / name
        Owned.CheckFile(path)
        files[name] = Owned.Pin(path)
    if files[REQUEST] != admission['request_sha256'] or files[ADMISSION] != pin:
        return {}
    return files


# Keep the charge until every verified file is privately archived and the output is vacant.
def ArchiveBusy(output, archive, files):
    archive.mkdir(mode=0o700)
    for name, digest in files.items():
        source = output / name
        target = archive / name
        Owned.CheckFile(source)
        require(Owned.Pin(source) == digest, 'direction output changed before archival')
        source.rename(target)
        Owned.CheckFile(target)
        require(Owned.Pin(target) == digest, 'direction output changed during archival')
    require(not any(output.iterdir()), 'unexpected direction output during archival')


def RefusedBeforeLaunch(db, error, profile, output, claims, admission):
    from CaptureTools.Catalogue.SolidWorks.SolidRecovery import ORACLE_BUSY, SolidRecovery
    if not isinstance(error, SolidRecovery) or error.status != ORACLE_BUSY:
        return
    pin = sha(Owned.Record(admission))
    files = BusyFiles(output, admission, pin)
    if not files or split_claim(profile).exists():
        return
    ledger = Ledger(claims)
    target = claims / ('BusyDirection-' + pin + '.sqlite3')
    require(not target.exists() and not target.is_symlink(), 'existing busy audit')
    with db:
        db.execute('BEGIN IMMEDIATE')
        require(db.execute('SELECT admission,report FROM fixture').fetchall() == [(pin, None)]
                and db.execute('SELECT * FROM phases').fetchall() == [(PHASES[0], 'charged', None)],
                'cannot release an uncertain direction reservation')
        ArchiveBusy(output, target.with_suffix(''), files)
        require(not split_claim(profile).exists(), 'direction claim appeared during archival')
        db.execute("UPDATE phases SET status='busy_before_launch'")
    db.close()
    ledger.rename(target)


def Dispatch(profile, request_path, request_sha256, snapshot, *, live=False):
    from CaptureTools.Catalogue.SolidWorks.SolidRecovery import SolidRecovery
    try:
        return Owned.Dispatch(profile, request_path, request_sha256, snapshot, live=live, fixture=sys.modules[__name__])
    except SolidRecovery as error:
        return dict(status='held', reason='native phase stopped', native_status=error.status,
                    capture_authorized=False, native_acceptance='not_established')


def main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument('--phase', choices=PHASES)
    parser.add_argument('--request', type=Path, required=True)
    for name in ('output', 'executable', 'interop', 'profile'):
        parser.add_argument('--' + name, type=Path)
    parser.add_argument('--snapshot')
    args = parser.parse_args()
    if args.phase:
        require(args.output and args.executable and args.interop, 'missing phase inputs')
        value = Owned.PhaseGate(args.phase, args.output, args.request, args.executable, args.interop,
                                fixture=sys.modules[__name__])
    else:
        require(args.profile and args.snapshot, 'require profile and snapshot')
        profile = Owned.Read(args.profile)
        if not args.request.exists():
            raw, _ = plan(profile['split'], profile['split_sha256'], profile['frozen_revision'])
            Owned.WriteNew(args.request, raw)
            value = dict(status='planned', plan_sha256=sha(raw), capture_authorized=False)
        else:
            result = Dispatch(profile, args.request, profile['plan_sha256'], args.snapshot)
            value = {k: result[k] for k in ('status', 'budget', 'replayed', 'report_sha256') if k in result}
    print(Owned.Record(value).decode(), end='')


if __name__ == '__main__':
    main()
