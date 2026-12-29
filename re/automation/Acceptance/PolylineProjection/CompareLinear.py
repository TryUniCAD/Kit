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
 for s,t in zip(tup(before['sketches']),tup(after['sketches']),strict=True):
  loops=[g for g in tup(s['closed_profile_entity_ids']) if len(tup(g))==6]
  if loops:
   assert s==t
   stats['preserved_loops']+=len(loops)
 if before==after:continue
 stats['changed_parts']+=1
 changed={h for h in before if before[h]!=after[h]}
 assert changed<={'bodies','feature_timeline','metadata','parameters','sketches'}
 receipt=read(new/("Part-"+v['token'])/"First"/"receipt.json")
 raw=subprocess.check_output(['git','cat-file','blob',receipt['source']['git_blob']])
 data=SldprtArchive.from_bytes(raw).streams['Contents/Config-0-ResolvedFeatures']
 owners=set()
 for p,q in zip(tup(before['parameters']),tup(after['parameters']),strict=True):
  if p==q:continue
  assert p['id']==q['id']
  a=p['attributes']
  original=a['dimension_kind']
  assert original in ('radius','diameter')
  a['dimension_kind']='length'
  assert p==q,(ascii(k),p['id'])
  operands=tup(a['native_operands'])
  assert len(operands)==2
  first,second=[x['offset'] for x in operands]
  assert second==first+12
  assert struct.unpack_from('<i4H',data,first-12)==(1,2,0,0,0)
  assert struct.unpack_from('<5H',data,second+12)==(1,1,1,0,0)
  for op in operands:
   assert struct.unpack_from('<HHii',data,op['offset'])==(op['kind_code'],op['entity_index'],-1,0)
  stats[original]+=1
  owners.add(p['id'].split(':')[2])
  changes.append(dict(source=k,id=p['id'],previous=original,operands=operands))
 for s,t in zip(tup(before['sketches']),tup(after['sketches']),strict=True):
  if s==t:continue
  assert s['id']==t['id'] and s['id'].split(':')[2] in owners
  from collections import Counter
  sizes=Counter(len(tup(x)) for x in tup(s['closed_profile_entity_ids']))
  current=Counter(len(tup(x)) for x in tup(t['closed_profile_entity_ids']))
  assert not current-sizes, (ascii(k),s['id'],sizes,current)
  assert all(n==1 for n in sizes-current)
  stats['profiles_removed']+=len(tup(s['closed_profile_entity_ids']))-len(tup(t['closed_profile_entity_ids']))
 for x,y in zip(tup(before['bodies']),tup(after['bodies']),strict=True):
  if x==y:continue
  assert {h for h in x if x[h]!=y[h]}=={'topology'}
  stats['topology_changes']+=1
  changes.append(dict(source=k,previous_topology=x['topology'],current_topology=y['topology']))
print(len(cur),stats)
if len(sys.argv)>3:
 assert len(cur)==len(prior)==58 and all('result' in e for e in cur.values())
 with pathlib.Path(sys.argv[3]).open('xb') as f:f.write(json.dumps(dict(counts=stats,changes=changes),indent=2).encode())
