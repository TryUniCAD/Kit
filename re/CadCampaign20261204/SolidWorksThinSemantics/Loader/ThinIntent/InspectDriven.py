import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

B=argparse.ArgumentParser();B.add_argument('--reader-root',type=Path,required=True);B.add_argument('--evidence-root',type=Path,required=True);B.add_argument('--output',type=Path,required=True);A=B.parse_args();sys.path.insert(0,str(A.reader_root/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink


def inspect(job):
 link=ReadNativeLink(SldprtArchive.from_bytes(job.pop('content')),0,ReadSource=True);boss=next(v for v in link.ResolvedValue.RootsValue if v is not None and v.ClassValue.NameValue=='moExtruThin_c');thin=boss.FieldsValue['f868'];values=[]
 for name,display in [('D1',boss.FieldsValue['f818'].FieldsValue['f18']),('D5',thin.FieldsValue['f08']),('D6',thin.FieldsValue['f10'])]:
  handle=display.FieldsValue['f850'][0]['o'];dim=handle.FieldsValue['ff0'];param=dim.FieldsValue['f28'];values.append({'name':name,'display_object':display.IndexValue,'handle_object':handle.IndexValue,'dimension_class':dim.ClassValue.NameValue,'dimension_object':dim.IndexValue,'dimension_span':[dim.StartOffset,dim.EndOffset],'drive_state_u16':dim.FieldsValue['f68'],'parameter_object':param.IndexValue,'parameter_span':[param.StartOffset,param.EndOffset],'parameter_metres':param.FieldsValue['f58'],'parameter_f28_raw':param.FieldsValue.get('f28'),'display_cache_metres':display.FieldsValue['fad0']})
 return job|{'controls':values,'graph_complete':link.ResolvedValue.ReportValue['completed']}


def main():
 here=Path(__file__).resolve().parent;pins_path=here.parent/'Production/ReaderPins.json';pins=json.loads(pins_path.read_text());before={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}
 if before!=pins['files'] or A.output.exists():raise ValueError('Use frozen source and unused output')
 path=here.parent.parent.parent/'SolidWorksSemantics/NativeTruth.json';raw=path.read_bytes();closure=json.loads((here.parent/'Evidence/Closure.json').read_text())
 if sha256(raw).hexdigest()!=closure['native_truth_sha256']:raise ValueError('Native truth differs')
 jobs=[]
 for case in json.loads(raw)['cases']:
  if case['recipe']!='extrude-thin':continue
  bundle=A.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256']
  if sha256(bundle.read_bytes()).hexdigest()!=case['bundle_sha256']:raise ValueError('Native bundle differs')
  with zipfile.ZipFile(bundle) as z:
   for f in case['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256']:raise ValueError('Native archive differs')
    feature=next(v for v in case['native'][f['file']]['feature_tree'] if v['name']=='RecipeFeature');jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':case['configuration_sha256'],'native_dimension_states':feature['dimensions'],'native_wall_mode':feature['operation']['thin_type'],'content':data})
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(inspect,jobs,chunksize=1))
 if before!={n:sha256((A.reader_root/n).read_bytes()).hexdigest() for n in pins['files']}:raise ValueError('Source changed')
 native_states=[v for r in results for v in r['native_dimension_states']]
 if len(native_states)!=80 or any(v['name'] not in ('D1','D5') or v['driven_state']!=2 for v in native_states):raise ValueError('Independent native D1 D5 state roster differs')
 out={'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins_sha256':sha256(pins_path.read_bytes()).hexdigest(),'native_truth_sha256':sha256(raw).hexdigest(),'archives':len(results),'drive_state_roster':{n:sorted({v['drive_state_u16'] for r in results for v in r['controls'] if v['name']==n}) for n in ('D1','D5','D6')},'independent_native_d1_d5_driving_states':len(native_states),'native_d6_driven_state_captured':False,'saved_f68_to_postload_api_state_equivalence':False,'activity_qualification':False,'native_calls':0,'results':results};A.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='results'}))


if __name__=='__main__':main()
