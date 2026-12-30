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
  es={e['id']:e for e in tup(s['entities'])}
  for c,z in zip(tup(s['constraints']),tup(t['constraints']),strict=True):
   if c==z:continue
   name=z['attributes'].get('native_distance_class')
   assert name in ('sgPntPntHorDist','sgPntPntVertDist'),(ascii(k),c['id'])
   axis='x' if name=='sgPntPntHorDist' else 'y'
   c['attributes']['native_distance_class']=name
   tokens=tup(c['attributes']['native_references'])
   if data is None:
    receipt=read(new/("Part-"+v['token'])/"First"/"receipt.json")
    raw=subprocess.check_output(['git','cat-file','blob',receipt['source']['git_blob']])
    data=SldprtArchive.from_bytes(raw).streams['Contents/Config-0-ResolvedFeatures']
   param=params[z['parameter_id']]
   operands=tup(param['attributes']['native_operands'])
   a,b=[o['offset'] for o in operands]
   assert b==a+12 and len(tokens)==2
   assert tokens==['native:%04x:%d'%struct.unpack_from('<HH',data,o) for o in (a,b)]
   header=struct.pack('<HHH',65535,1,len(name))+name.encode()
   end=a-77-len(param['name'].encode('utf-16le'))
   assert data[end-len(header):end]==header
   assert struct.unpack_from('<d',data,a-43)[0]==param['attributes']['native_value']
   refs=tup(z['references'])
   if refs:
    assert len(refs)==2 and tokens[0].split(':')[1]==tokens[1].split(':')[1]
    assert c['kind']=='distance'
    c['kind']='distance_'+axis
    points=[es[x['entity_id']]['geometry']['point'] for x in refs]
    delta=abs(points[0][axis]-points[1][axis])
    assert math.isclose(delta,c['attributes']['native_value'],rel_tol=1e-10,abs_tol=1e-8)
    stats[axis]+=1
   else:
    stats['withheld']+=1
    if tup(c['references']):stats['removed']+=1
    c['references']={'$tuple':[]}
   assert c==z,(ascii(k),c['id'])
   changes.append([k,c['id'],name,len(refs)])
 if changes and changes[-1][0]==k:
  assert before['metadata'].pop('solidworks_source_semantic_sha256')!=after['metadata'].pop('solidworks_source_semantic_sha256')
 assert before==after,ascii(k)
 stats['parts']+=1
print(stats)
if len(sys.argv)>3:
 assert stats['parts']==len(prior)==len(cur)==58
 with pathlib.Path(sys.argv[3]).open("xb") as target:
  target.write(json.dumps(dict(counts=stats,changes=changes),indent=2).encode())
