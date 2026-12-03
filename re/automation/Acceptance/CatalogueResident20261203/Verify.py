import collections
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

root = pathlib.Path(sys.argv[1]).resolve()
run = pathlib.Path(sys.argv[2]).resolve()
output = pathlib.Path(sys.argv[3]).resolve()
sys.path[:0] = [str(root / 're/automation'), str(root / 'src')]
from CaptureTools.Catalogue.SolidWorks.VerifySolid import VerifySolid
from InferenceGrid.Authoring.ReadNative import ReadBundle
from InferenceGrid.Authoring.DecodeCapture import DecodeCapture
from InferenceSession import read_session
from Ledger import Ledger

def load(path):
    return json.loads(path.read_bytes())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

catalogue = load(run / 'CatalogueResult.json')
reader = load(run / 'SolidworksReaderSession.json')
assert catalogue['status'] == 'coverage_incomplete', catalogue['status']
assert catalogue['native_verified_samples'] == 8
assert not catalogue['supervisor_failures']
assert not any(v['status'] == 'failed' for v in catalogue['samples'].values())
assert reader['reader_initializations'] == 1 and reader['requests'] == 8
assert reader['returncode'] == 0 and not reader['failures'] and reader['memory_failure'] is None
assert reader['reader_peak_memory_bytes'] > 0
cases = []
face = None
for configuration in sorted((run / 'NativeAttempts').glob('**/ConfiguredCase.json')):
    case = load(configuration)
    measurements = configuration.parent / case['recipe'] / 'measurements.json'
    if not measurements.is_file():
        continue
    proof = VerifySolid(case, configuration.parent)
    assert proof['verification_mode'] == 'fresh_process'
    report = proof['measurements']
    files = [configuration, measurements, measurements.with_name('receipt.json')]
    files += [configuration.parent / (phase + suffix) for phase in ('first','second') for suffix in ('-owner.json','-native.json')]
    files += [pathlib.Path(item['path']) for item in proof['archives']]
    cases.append({'recipe':case['recipe'],'parameters':case['parameters'],
                  'authoring_pid':report['authoring_process_id'],'reopen_pid':report['reopen_process_id'],
                  'archives':len(proof['archives']),
                  'files':[{'path':str(path.relative_to(run)),'sha256':digest(path),'bytes':path.stat().st_size} for path in files]})
    if case['recipe'] == 'extrude-up-to':
        face = configuration.parent
assert len(cases) == 8
decodes = []
reasons = collections.Counter()
with Ledger(run / 'Store') as ledger:
    for row in ledger.db.execute('select id,definition,snapshot,result,state from jobs order by id'):
        definition = json.loads(row['definition'])
        if definition['kind'] != 'catalogue.decode':
            continue
        assert row['state'] == 'completed'
        result = load(ledger.objects.path(row['result']))['result']['records']
        identity = result['reader_session']
        assert identity['pid'] == reader['pid'] and identity['reader_initializations'] == 1
        inputs = json.loads(row['snapshot'])['inputs']
        accepted = load(ledger.objects.path(inputs['native.accepted']['sha256']))
        bundle = inputs['bundle']
        content = ledger.objects.path(bundle['sha256']).read_bytes()
        role = bundle['binding']['artifact']
        assert accepted['output_artifacts'][role] == {'sha256':hashlib.sha256(content).hexdigest(),'size_bytes':len(content)}
        sources = ReadBundle(content,accepted['result']['records']['bundles'][role])
        expected = [DecodeCapture(content,'solidworks',name)[0] for name,content in sorted(sources.items())]
        assert expected == result['samples'], row['id']
        for sample in expected:
            for issue in sample.get('unresolved',[]):
                reasons[issue['reason']] += 1
        decodes.append({'job':row['id'],'files':len(expected),'pid':identity['pid'],
                        'statuses':dict(collections.Counter(sample['status'] for sample in expected)),
                        'result_sha256':row['result']})
assert len(decodes) == 8
assert face is not None
negative = []
mutations = {
    'missing-contour':lambda profile:profile.pop('contours'),
    'extra-contour':lambda profile:profile['contours'].append(profile['contours'][0].copy()),
    'wrong-entity':lambda profile:profile['contours'][0]['segments'][0].update(id=[100,100]),
    'construction-entity':lambda profile:profile['contours'][0]['segments'][0].update(construction=True),
    'wrong-regions':lambda profile:profile.update(region_count=1),
    'wrong-area':lambda profile:profile.update(section_area_mm2=1),
}
for name, mutate in mutations.items():
    target = pathlib.Path(tempfile.mkdtemp(prefix='Negative-' + name + '-', dir=run.parent))
    shutil.copytree(face,target,dirs_exist_ok=True)
    measurement = target / 'extrude-up-to/measurements.json'
    value = load(measurement)
    profile = next(sketch for sketch in value['observations']['baseline']['sketches'] if sketch['name'] == 'RecipeProfile')
    mutate(profile)
    measurement.write_text(json.dumps(value),encoding='utf-8')
    receiptpath = measurement.with_name('receipt.json')
    receipt = load(receiptpath)
    receipt['measurement_receipt_sha256'] = digest(measurement)
    receiptpath.write_text(json.dumps(receipt),encoding='utf-8')
    try:
        VerifySolid(load(target / 'ConfiguredCase.json'), target)
    except ValueError as error:
        message = str(error)
        assert ('contour' in message if name not in ('wrong-regions','wrong-area') else 'region or area' in message),message
        negative.append({'mutation':name,'rejected':True,'reason':message})
    else:
        raise AssertionError(name)
summary = {'source_revision':reader['sdk_revision'],'run':str(run),'status':catalogue['status'],
           'features':catalogue['features'],'native_verified_samples':8,
           'reader':reader,'native_cases':cases,'decoder_jobs':decodes,
           'ordinary_sdk_parity':True,'unresolved_reasons':dict(reasons),
           'negative_native_evidence_checks':negative,
           'report_sha256':digest(run/'CatalogueResult.json'),
           'limitations':['discovery baseline, not a held-out qualification campaign',
                          'native authoring acceptance does not establish portable semantics or Kit writer acceptance',
                          '575 catalogue features have no executable authoring recipe']}
output.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'native_cases':len(cases),'decoder_jobs':len(decodes),
                  'native_archives':sum(case['archives'] for case in cases),
                  'ordinary_sdk_parity':True,'negative_checks':len(negative),
                  'status':catalogue['status'],'reader_pid':reader['pid']}))
