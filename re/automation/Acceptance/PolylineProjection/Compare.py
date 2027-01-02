import pathlib,json,collections,sys,math
import subprocess,struct
sys.path.insert(0,str(pathlib.Path("src").resolve()))
from convert.adapters.solidworks import SldprtArchive
def read(p):return json.loads(p.read_bytes())
def tup(x):return x["$tuple"]
def doc(root,row):return read(root/("Part-"+row["token"])/"First"/"document.json")
old,new=map(pathlib.Path,sys.argv[1:3])
prior=read(old/"Parts.json")["entries"]
cur=read(new/"Parts.json")["entries"]
stats=collections.Counter()
changes=[]
for k,v in cur.items():
 if 'result' not in v:continue
 assert v['result']['document']
 before=doc(old,prior[k])
 after=doc(new,v)
 data=None
 params={p['id']:p for p in tup(after['parameters'])}
 for s,t in zip(tup(before['sketches']),tup(after['sketches']),strict=True):
  prior_entities={e['id']:e for e in tup(s['entities'])}
  entities={e['id']:e for e in tup(t['entities'])}
  assert len(entities)==len(tup(t['entities']))
  assert all(entities[h]==e for h,e in prior_entities.items())
  added=set(entities)-set(prior_entities)
  if not added:
   assert s==t
   continue
  assert len(added)==12
  receipt=read(new/("Part-"+v['token'])/"First"/"receipt.json")
  raw=subprocess.check_output(['git','cat-file','blob',receipt['source']['git_blob']])
  data=SldprtArchive.from_bytes(raw).streams['Contents/Config-0-ResolvedFeatures']
  points={}
  for key in added:
   e=entities[key]
   if e['geometry']['$type']!='PointGeometry':continue
   slot=e['attributes']['point_slot']
   span,=tup(e['provenance']['spans'])
   pos=span['offset']+10
   assert struct.unpack_from('<i',data,pos-4)[0]==e['attributes']['local_id']
   coord=struct.unpack_from('<dd',data,pos+66)
   point=e['geometry']['point']
   assert all(abs(point[h]-a*1000)<1e-9 for h,a in zip('xy',coord))
   points[slot]=point
  assert len(points)==6
  loop,=[tup(group) for group in tup(t['closed_profile_entity_ids']) if set(tup(group))<=added]
  assert len(set(loop))==len(loop)==6
  for i,key in enumerate(loop):
   e=entities[key]
   span,=tup(e['provenance']['spans'])
   pos=span['offset']+10
   indices=struct.unpack_from('<HH',data,pos+64)
   assert list(indices)==tup(e['attributes']['endpoint_indices'])
   start,end=indices[::-1] if e['attributes']['native_reversed'] else indices
   assert e['geometry']['start']==points[start]
   assert e['geometry']['end']==points[end]==entities[loop[(i+1)%6]]['geometry']['start']
   stats['reversed']+=int(e['attributes']['native_reversed'])
  changes.append([k,s['id'],loop])
  stats['loops']+=1
  t['entities']['$tuple']=[e for e in tup(t['entities']) if e['id'] not in added]
  t['closed_profile_entity_ids']['$tuple']=[g for g in tup(t['closed_profile_entity_ids']) if tup(g)!=loop]
  for c,z in zip(tup(s['constraints']),tup(t['constraints']),strict=True):
   if c==z:continue
   print(c['id'],c['kind'],z['kind'],len(tup(c['references'])),len(tup(z['references'])))
   assert c['kind']=='distance' and not tup(c['references'])
   assert z['kind']=='distance_x' and z['attributes']['native_distance_class']=='sgPntPntHorDist'
   refs=tup(z['references'])
   assert len(refs)==2 and all(ref['entity_id'] in added for ref in refs)
   operands=tup(params[z['parameter_id']]['attributes']['native_operands'])
   for ref,op in zip(refs,operands,strict=True):
    e=entities[ref['entity_id']]
    assert struct.unpack_from('<HH',data,op['offset'])==(op['kind_code'],e['attributes']['point_slot'])
    assert op['kind_code']!=e['attributes']['line_handle_code']
   a,b=[entities[r['entity_id']]['geometry']['point'] for r in refs]
   assert abs(a['x']-b['x'])==z['attributes']['native_value']==6.5
   changes.append([k,c['id'],z['kind'],tup(z['references'])])
   stats['bindings']+=1
   c['references']=z['references']
   c['kind']=z['kind']
   assert c==z
 if changes and changes[-1][0]==k:
  assert before['metadata'].pop('solidworks_source_semantic_sha256')!=after['metadata'].pop('solidworks_source_semantic_sha256')
 assert before==after,ascii(k)
 stats['parts']+=1
print(stats)
if len(sys.argv)>3:
 assert stats['parts']==len(prior)==len(cur)==58
 with pathlib.Path(sys.argv[3]).open("xb") as target:
  target.write(json.dumps(dict(counts=stats,changes=changes),indent=2).encode())
