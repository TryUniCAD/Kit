import json,sys,runpy
from hashlib import sha256
from pathlib import Path
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'src'))
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
boundary=root/'re/CadCampaign20261204/FusionActTail/OwnerBoundary/VerifyOwners.py'
namespace=runpy.run_path(str(boundary));rows=[]
for name in ['08-body','10-mixed-owners','12-independent-unicode','13-independent-repeated-key']:
 source=root/'re/CadCampaign20261204/FusionAttributes/Corpus'/(name+'.f3d');raw=source.read_bytes();row={'file':str(source.relative_to(root)),'input_sha256':sha256(raw).hexdigest()}
 try:
  model=ReadDocument(raw);graph=BuildGraph(model);owner=namespace['resolve_owner'](model,graph)
  assert owner==namespace['resolve_owner'](ReadDocument(raw),BuildGraph(ReadDocument(raw)))
  row.update(typed_act_owner_closed=True,owner=owner,repeat_identical=True,contradiction_refusals=namespace['negatives'](model,graph,owner))
 except (ValueError,TypeError,KeyError) as error:row.update(typed_act_owner_closed=False,refusal=str(error))
 rows.append(row)
report={'rows':rows,'owner_verifier_sha256':sha256(boundary.read_bytes()).hexdigest(),'native_calls':0,'model_calls':0,'tail_value_semantics_proven':False,'completed_features':0}
with Path(sys.argv[2]).open('x') as stream:
 stream.write(json.dumps(report,indent=2)+'\n')
print(json.dumps({'closed':sum(x['typed_act_owner_closed'] for x in rows),'cases':len(rows),'refusals':[x.get('refusal') for x in rows if not x['typed_act_owner_closed']],'contradictions':sum(len(x.get('contradiction_refusals',[])) for x in rows)}))
