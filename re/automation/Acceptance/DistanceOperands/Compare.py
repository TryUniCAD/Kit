import pathlib,json,collections,sys,math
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
  es={e['id']:e for e in tup(s['entities'])}
  for c,z in zip(tup(s['constraints']),tup(t['constraints']),strict=True):
   refs=tup(c['references'])
   tokens=tup(c['attributes'].get('native_references',{'$tuple':[]}))
   if c['kind']!='distance' or len(refs)!=2 or len(tokens)!=2:continue
   pair=[es[x['entity_id']]['geometry'] for x in refs]
   if any(e['$type']!='PointGeometry' for e in pair):continue
   p,q=[e['point'] for e in pair]
   x,y=[abs(p[h]-q[h]) for h in 'xy']
   value=c['attributes']['native_value']
   match=any(math.isclose(a,value,rel_tol=1e-10,abs_tol=1e-8) for a in [x,y,math.hypot(x,y)])
   same=tokens[0].split(':')[1]==tokens[1].split(':')[1]
   if same and match and tokens[0]!=tokens[1]:
    stats['retained']+=1
    continue
   reason='conflicting_class' if not same else 'geometry'
   stats[reason]+=1
   changes.append([k,c['id'],reason])
   c['references']={'$tuple':[]}
   assert c==z,(ascii(k),c['id'],z['references'])
 if changes and changes[-1][0]==k:
  assert before['metadata'].pop('solidworks_source_semantic_sha256')!=after['metadata'].pop('solidworks_source_semantic_sha256')
 assert before==after,ascii(k)
 stats['parts']+=1
print(stats)
assert stats['parts']==len(prior)==len(cur)==58
assert stats==dict(parts=58,retained=295,conflicting_class=123,geometry=45)
with pathlib.Path(sys.argv[3]).open("xb") as output:
 output.write(json.dumps(dict(counts=stats,changes=changes),indent=2).encode())
