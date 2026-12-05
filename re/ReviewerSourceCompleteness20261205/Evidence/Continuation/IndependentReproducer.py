import json, os, subprocess, sys, tempfile
from pathlib import Path

root = Path('/private/tmp/KitReviewerSourceCompleteness20261205')
sys.path.insert(0, str(root))
from tests.Policy.ReviewRuntime.MakeSourceCase import MakeSourceCase

tmp = Path(tempfile.mkdtemp(prefix='KitReviewerContinuation-', dir='/private/tmp'))
context = MakeSourceCase(tmp, 'progress')
fixture = tmp / 'docker'
source = fixture.read_text()
needle = '    EmitScopedMut(Report, CaseName)\n'
replacement = '''    if not IsResume:
        Report["findings"] = [{"priority": "P2", "path": "SourceAA.py", "line": 1, "title": "Earlier blocking finding", "body": "This valid blocking finding must survive an interrupted continuation"}]
    EmitScopedMut(Report, CaseName)
    if IsResume:
        Destination = SysTools.argv[SysTools.argv.index("--output-last-message") + 1]
        (Path("ReviewOutput") / Path(Destination).name).write_text('{"complete":')
'''
assert source.count(needle) == 1
fixture.write_text(source.replace(needle, replacement))
env = {**os.environ, 'PATH': str(tmp) + os.pathsep + os.environ['PATH'], 'PYTHONPATH': str(root / '.github/scripts/Review') + os.pathsep + str(root), 'GITHUB_RUN_ID': '1', 'GITHUB_RUN_ATTEMPT': '1', 'REVIEW_BUDGET_CENTS': '120', 'KIT_SCOPED_CASE': 'progress'}
digest = context['bundle']['sha256']
subprocess.run(['node', str(root / '.github/scripts/Review/Bundle/Scoped/BuildScoped.cjs'), digest], cwd=tmp, env=env, check=True, capture_output=True)
prompt = (tmp / 'ReviewInput/Prompt.txt').read_text()
result = subprocess.run([sys.executable, '-P', '-c', 'import json,sys;from Runtime.RunProcess import RunProcess;RunProcess(json.loads(sys.argv[1]),sys.stdin.read(),30)', json.dumps({**context['review_runtime'], 'bundle_sha256': digest})], input=prompt, cwd=tmp, env=env, capture_output=True, text=True, timeout=45)
before = json.loads((tmp / 'ReviewOutput/Report-0.json').read_text())
after = json.loads((tmp / 'ReviewOutput/Report.json').read_text())
preview = subprocess.run([sys.executable, '-P', str(root / '.github/scripts/Review/Publication/BuildReview.py'), 'ReviewInput/Context.json', 'ReviewOutput/Report.json', 'Files.json'], cwd=tmp, env=env, capture_output=True, text=True, timeout=30)
out = {'tmp': str(tmp), 'runtime_returncode': result.returncode, 'first_report': before, 'continuation_report': (tmp / 'ReviewOutput/Report-1.json').read_text(), 'final_report': after, 'preview_returncode': preview.returncode, 'preview': json.loads(preview.stdout), 'transport_calls': [json.loads(x) for x in (tmp / 'TransportCalls.jsonl').read_text().splitlines()]}
Path('/private/tmp/ReviewerContinuationCounterexampleResult20261205.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out, indent=2))
