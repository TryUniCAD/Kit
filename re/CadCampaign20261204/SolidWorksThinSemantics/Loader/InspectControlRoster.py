import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import sys
import zipfile

B=argparse.ArgumentParser(add_help=False);B.add_argument('--reader-root',type=Path,required=True);A,_=B.parse_known_args();sys.path.insert(0,str(A.reader_root/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive
from ReadThinGraph import ReadThinGraph
from ThinClosureMetrics import reference,graph_digest


def inspect(job):
 link=ReadThinGraph(SldprtArchive.from_bytes(job.pop('data')));boss=next(v for v in link.ResolvedValue.RootsValue if v is not None and v.ClassValue.NameValue=='moExtruThin_c');thin=boss.FieldsValue['f868'];values=[]
 for name in ('f08','f10','f48'):
  display=thin.FieldsValue[name];h=display.FieldsValue['f850'][0]['o'];dim=h.FieldsValue['ff0'];param=dim.FieldsValue['f28']
  values.append({'slot':name,'display':reference(display),'dimension':reference(dim),'parameter':reference(param),'parameter_name':param.FieldsValue['f18'].FieldsValue['f08'],'parameter_metres':param.FieldsValue['f58'],'display_cache_metres':display.FieldsValue['fad0'],'dimension_refcount':dim.FieldsValue['refcount'],'display_n2b0':display.FieldsValue['n2b0']})
 return job|{'resolved_graph_complete':link.ResolvedValue.ReportValue['completed'],'graph_digest':graph_digest(link),'thin_scalar_fields':{k:v for k,v in thin.FieldsValue.items() if type(v) in (float,int)},'control_values':values,'feature_extra_rows':boss.FieldsValue['f860']}


def main():
 p=argparse.ArgumentParser(parents=[B]);p.add_argument('--evidence-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
 if args.output.exists():raise ValueError('Use unused output')
 here=Path(__file__).resolve().parent;truth=json.loads((here.parent.parent/'SolidWorksSemantics/NativeTruth.json').read_text());jobs=[]
 for case in truth['cases']:
  if case['recipe']!='extrude-thin':continue
  path=args.evidence_root/('Batch'+str(case['batch'])+'Bundles')/case['bundle_sha256'];raw=path.read_bytes()
  if sha256(raw).hexdigest()!=case['bundle_sha256']:raise ValueError('Native bundle differs')
  with zipfile.ZipFile(path) as z:
   for f in case['archives']:
    data=z.read(f['file'])
    if sha256(data).hexdigest()!=f['sha256']:raise ValueError('Native archive differs')
    native=next(v for v in case['native'][f['file']]['feature_tree'] if v['name']=='RecipeFeature')
    jobs.append({'file':f['file'],'sha256':f['sha256'],'configuration_sha256':case['configuration_sha256'],'native_operation':native['operation'],'native_feature_dimensions':native['dimensions'],'data':data})
 with ProcessPoolExecutor(max_workers=4,mp_context=get_context('spawn')) as executor:results=list(executor.map(inspect,jobs,chunksize=1))
 report={'schema_version':1,'archives':len(results),'research_only':True,'production_qualification':False,'results':results};args.output.write_text(json.dumps(report,indent=2)+'\n')
 differences=[v for v in results if v['control_values'][1]['parameter_metres']!=v['native_operation']['thickness2_m']]
 print(json.dumps({'archives':len(results),'secondary_parameter_differences':len(differences),'difference_examples':differences[:2],'scalar_roster':{k:sorted({v['thin_scalar_fields'][k] for v in results}) for k in results[0]['thin_scalar_fields']}}))


if __name__=='__main__':main()
