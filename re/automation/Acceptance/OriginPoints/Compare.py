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
  es={e['id']:e for e in tup(t['entities'])}
  origins={}
  for e,f in zip(tup(s['entities']),tup(t['entities']),strict=True):
   if e==f:continue
   assert e['id']==f['id'] and e['geometry']['$type']=='NativeGeometry',ascii(e['id'])
   assert f['geometry']['$type']=='PointGeometry'
   span,=tup(f['provenance']['spans'])
   receipt=read(new/("Part-"+v['token'])/"First"/"receipt.json")
   raw=subprocess.check_output(['git','cat-file','blob',receipt['source']['git_blob']])
   data=SldprtArchive.from_bytes(raw).streams['Contents/Config-0-ResolvedFeatures']
   pos=span['offset']+10
   assert span['length']==347 and str(pos)==e['id'].split(':')[-1]
   owner,stamp,handle,slot,parent,flags=struct.unpack_from('<IIHHii',data,pos+122)
   assert (owner,slot,parent,flags)==(f['attributes']['origin_feature_id'],0,-1,0)
   point=f['geometry']['point']
   assert struct.unpack_from('<dd',data,pos+271)==(point['x'],point['y'])==(0,0)
   origins[e['id']]=handle
   stats['points']+=1
   changes.append([k,e['id'],owner,pos,stamp])
   e.update(f)
  for c,z in zip(tup(s['constraints']),tup(t['constraints']),strict=True):
   if c==z:
    if any(x['entity_id'] in origins for x in tup(c['references'])):
     assert all(int(x.split(':')[1],16)==next(iter(origins.values())) for x in tup(c['attributes']['native_references']))
     stats['consistent_existing']+=1
    continue
   name=z['attributes'].get('native_distance_class')
   if name is None:
    operands=tup(params[z['parameter_id']]['attributes']['native_operands'])
    tokens=tup(c['attributes']['native_references'])
    assert tokens==['native:%04x:%d'%struct.unpack_from('<HH',data,o['offset']) for o in operands]
    refs=tup(c['references'])
    assert len(refs)==len(tokens)==2 and not tup(z['references'])
    assert any(x['entity_id'] in origins and (origins[x['entity_id']]!=operands[i]['kind_code'] or operands[0]['kind_code']!=operands[1]['kind_code']) for i,x in enumerate(refs))
    c['references']={'$tuple':[]}
    assert c==z
    stats['conflicts']+=1
    changes.append([k,c['id'],'conflicting_handles',tokens])
    continue
   assert name in ('sgPntPntHorDist','sgPntPntVertDist'),(ascii(k),c['id'])
   axis='x' if name=='sgPntPntHorDist' else 'y'
   assert c['attributes']['native_distance_class']==name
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
    assert not tup(c['references'])
    assert any(origins.get(x['entity_id'])==operands[0]['kind_code'] for x in refs)
    c['references']=z['references']
    assert len(refs)==2 and tokens[0].split(':')[1]==tokens[1].split(':')[1]
    assert c['kind']=='distance'
    c['kind']='distance_'+axis
    points=[es[x['entity_id']]['geometry']['point'] for x in refs]
    delta=abs(points[0][axis]-points[1][axis])
    assert math.isclose(delta,c['attributes']['native_value'],rel_tol=1e-10,abs_tol=1e-8)
    stats[axis]+=1
   else:
    raise AssertionError('unexpected removed pair')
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
