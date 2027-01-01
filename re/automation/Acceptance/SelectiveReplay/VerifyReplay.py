import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / 're/automation'), str(ROOT / 'src')]

from CaptureTools.Catalogue.SolidWorks.ValidateSolid import ValidateSolid
from InferenceGrid.Authoring.DecodeCapture import DecodeCapture
from Ledger import Ledger
from Records import digest
from ReaderSources import research_sources


def run(args, cwd=ROOT, codes=(0,)):
    process = subprocess.run([str(x) for x in args], cwd=cwd, capture_output=True, text=True, timeout=150)
    if process.returncode not in codes:
        raise ValueError(process.stdout + process.stderr)
    return process


def git(root, *args):
    return run(['git', '-C', root, *args]).stdout.strip()


def commit(root, message):
    git(root, 'add', 'src', 're')
    git(root, '-c', 'user.name=Replay fixture', '-c', 'user.email=replay@example.invalid', 'commit', '-m', message)
    return git(root, 'rev-parse', 'HEAD')


def finish(ledger, job, records, artifacts=None, work=None):
    claim = ledger.claim('fixture:retained')
    assert claim['job']['id'] == job
    records = dict(records, execution={'fingerprint': claim['fingerprint']})
    result = dict(receipt={'job_id': job}, result=dict(outcome='completed', records=records))
    if artifacts is not None:
        result['result']['artifacts'] = artifacts
    target = work.parent / 'result.json' if work else ledger.objects.root / 'FixtureResult.json'
    target.write_text(json.dumps(result))
    ledger.finish(job, claim['lease_token'], 'completed', target, 'retained fixture process', output_root=work)
    return ledger.status(job)['jobs'][0]


def main(directory):
    sdk = directory / 'Sdk'
    sdk.mkdir()
    shutil.copytree(ROOT / 'src', sdk / 'src', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    tools = research_sources(ROOT, ('InferenceGrid/Authoring/ReplayRetained.py',))
    for name in tools:
        destination = sdk / 're/automation' / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / 're/automation' / name, destination)
    git(sdk, 'init', '-b', 'fixture/replay')
    revision = commit(sdk, 'Fixture reader sources')
    runroot = directory / 'Campaign'
    runroot.mkdir()
    case = ValidateSolid({'recipe': 'P01'})
    identity = 'solidworks:' + digest(case)[:16]
    sample = dict(application='solidworks', feature='family:sketchlines:corner-rectangle', case=dict(case, id=identity.split(':')[1]))
    plan = dict(samples={identity:sample}, inputs_sha256=digest(sample), source_revision=revision)
    plan_path = runroot / 'AuthoringPlan.json'
    plan_path.write_text(json.dumps(plan))
    native = next((ROOT / 're/automation/PairedCaptures/P01').glob('solidworks-*/P01-solidworks-baseline-a.SLDPRT'))
    content = native.read_bytes()
    receipt = json.loads(native.with_name('receipt.json').read_bytes())
    measurement_bytes = native.with_name('measurements.json').read_bytes()
    assert receipt['measurement_receipt_sha256'] == sha256(measurement_bytes).hexdigest()
    assert next(item for item in receipt['native_files'] if item['file']==native.name)['sha256'] == sha256(content).hexdigest()

    stream = BytesIO()
    with ZipFile(stream, 'w') as archive:
        archive.writestr(native.name, content)
    archives = {native.name:dict(sha256=sha256(content).hexdigest(), size_bytes=len(content))}
    work = directory / 'Output/work'
    work.mkdir(parents=True)
    (work / 'Bundle.zip').write_bytes(stream.getvalue())
    (work / 'Measurements.json').write_bytes(measurement_bytes)
    measurement_artifact = dict(path='Measurements.json',sha256=sha256(measurement_bytes).hexdigest(),size_bytes=len(measurement_bytes))
    artifact = dict(path='Bundle.zip', sha256=sha256(stream.getvalue()).hexdigest(), size_bytes=len(stream.getvalue()))
    common = dict(inputs={}, rule_version='fixture@1', tool_version=revision)
    cluster = '5b4cc349c79e8f54abb18f85c349208c2f4c59d4d02e2b77c8f20743692f020d'
    with Ledger(runroot / 'Store', create=True) as ledger:
        ledger.submit_many([dict(common,id='capture',kind='capture.catalogue.solidworks.batch')])
        capture = finish(ledger, 'capture', dict(application='solidworks', bundles={'bundle.0':archives},
                         cases={identity:dict(case=case,native_verified=True,verification_mode='fresh_process',bundle_artifact='bundle.0',archives=archives)}),
                         {'bundle.0':artifact,'report':measurement_artifact}, work)
        ledger.submit_many([dict(common,id='decode',kind='catalogue.decode',depends_on=['capture'])])
        report, _ = DecodeCapture(content, 'solidworks', native.name)
        report['failure_clusters'] = [cluster]
        decode = finish(ledger, 'decode', dict(samples=[report]))
    catalogue = dict(plan_sha256=plan['inputs_sha256'], samples={identity:dict(status='decode_unresolved',native_verified=True,jobs=[capture,decode])})
    (runroot / 'CatalogueResult.json').write_text(json.dumps(catalogue))
    snapshot = directory / 'Snapshot.json'
    snapshot.write_text(json.dumps(dict(cohorts=[dict(run=str(runroot),hashes={'AuthoringPlan.json':sha256(plan_path.read_bytes()).hexdigest()})])))
    command = [sys.executable,'-B',sdk/'re/automation/InferenceGrid/Authoring/ReplayRetained.py',snapshot,'--reader-root',sdk]
    first = directory / 'First.json'
    run([*command,'--output',first,'--failure-cluster',cluster],codes=(0,3))
    initial = json.loads(first.read_bytes())
    assert len(initial['cases']) == 1 and not initial['reused_cases']
    assert initial['cases'][0]['capture_report_sha256']==sha256(measurement_bytes).hexdigest()
    captures_before = (runroot/'Store/ledger.sqlite3').read_bytes()
    unrelated = sdk / 'src/convert/adapters/Fusion/UnrelatedWriter.py'
    unrelated.write_text('KUnrelatedWriter = True\n')
    commit(sdk, 'Fixture unrelated writer')
    repeated = directory / 'Repeated.json'
    run([*command,'--output',repeated,'--previous',first,'--previous',first],codes=(0,3))
    cached = json.loads(repeated.read_bytes())
    assert len(cached['cases']) == len(cached['reused_cases']) == 1
    assert cached['cases'] == initial['cases']
    assert cached['reader_revision'] != initial['reader_revision']
    previous = repeated
    for label, relative in (
        ('Research', 're/automation/UnrelatedResearch.py'),
        ('Writer', 'src/convert/adapters/solidworks/Core/Writing/UnrelatedWriter.py'),
    ):
        unrelated = sdk / relative
        unrelated.parent.mkdir(parents=True, exist_ok=True)
        unrelated.write_text('KUnrelatedChange = True\n')
        commit(sdk, 'Fixture unrelated ' + label)
        target = directory / (label + '.json')
        run([*command,'--output',target,'--previous',previous],codes=(0,3))
        cached = json.loads(target.read_bytes())
        assert len(cached['reused_cases']) == 1 and cached['cases'] == initial['cases']
        previous = target
    relevant = sdk / 'src/convert/adapters/solidworks/Config/RootLayout.json'
    relevant.write_bytes(relevant.read_bytes()+b'\n')
    commit(sdk, 'Fixture relevant resource')
    changed = directory / 'Changed.json'
    run([*command,'--output',changed,'--previous',previous],codes=(0,3))
    fresh = json.loads(changed.read_bytes())
    assert len(fresh['cases']) == 1 and not fresh['reused_cases']
    assert fresh['cases'][0]['files'] == initial['cases'][0]['files']
    assert fresh['implementation_sha256'] != initial['implementation_sha256']
    for label, relative in (
        ('Shared', 'src/interchange/document/Models/DocumentModel.py'),
        ('Comparison', 're/automation/ReaderEvidence.py'),
    ):
        relevant = sdk / relative
        relevant.write_bytes(relevant.read_bytes()+b'\n')
        commit(sdk, 'Fixture relevant ' + label)
        target = directory / (label + '.json')
        run([*command,'--output',target,'--previous',changed],codes=(0,3))
        fresh = json.loads(target.read_bytes())
        assert len(fresh['cases']) == 1 and not fresh['reused_cases']
        assert fresh['cases'][0]['files'] == initial['cases'][0]['files']
        changed = target
    relevant = sdk / 'src/convert/adapters/solidworks/Config/RootLayout.json'
    original = relevant.read_bytes()
    relevant.write_bytes(original+b'\n')
    refused = directory/'Drift.json'
    run([*command,'--output',refused,'--previous',changed],codes=(1,))
    assert not refused.exists()
    relevant.write_bytes(original)
    assert captures_before == (runroot/'Store/ledger.sqlite3').read_bytes()
    assert fresh['cases'][0]['bundle'] == initial['cases'][0]['bundle']
    print(json.dumps(dict(cases=1,cache_hits=3,relevant_invalidations=3,native_recaptures=0,duplicate_previous_reports=2,timings=dict(first=initial["timings"],reused=cached["timings"],changed=fresh["timings"]))))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
