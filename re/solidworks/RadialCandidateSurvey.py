import sys,pathlib,json,math,struct,collections,hashlib
sys.stdout.reconfigure(encoding='utf-8'); r=pathlib.Path(__file__).resolve().parents[2];sys.path[:0]=[str(r/'src'),str(r/'re/automation')]
from Corpus import open_blob_batch,read_pinned_blob
from convert.adapters.solidworks.Core.Adapter import NativePartModel,MarkerCircular
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Archive import ContainerMo
p=pathlib.Path(sys.argv[1]); scan=pathlib.Path(sys.argv[2]); assert hashlib.sha256((p/'Documents.json').read_bytes()).hexdigest()=='9040d38e610a0cddb7c89704f264bd05ce0cc50c8380823d70f2176a024a1e53'; assert hashlib.sha256(scan.read_bytes()).hexdigest()=='f8b189d6339cb136156e001d41855fb0a502e144403f0c0d8600f56abec4dec0'; docs=json.loads((p/'Documents.json').read_text(encoding='utf-8'))['documents']; assets={a['path']:a for a in json.loads((r/'re/automation/Corpus.json').read_text(encoding='utf-8'))['assets']}; rows=json.loads(scan.read_text(encoding='utf-8')); groups=collections.defaultdict(list)
for x in rows:
 if len(x['ops'])==1 and x['raw']:groups[x['name']].append(x)
counts=collections.Counter(); versions=collections.Counter(); examples=[]
with open_blob_batch(r) as b:
 for path in docs:
  raw=(p/docs[path]["directory"]/"document.json").read_bytes()
  assert hashlib.sha256(raw).hexdigest()==docs[path]["sha256"]["document.json"]
  items=groups.get(path.split('/')[-1]);
  if not items or path not in assets:continue
  ar=SldprtArchive.FromBytes(read_pinned_blob(b,assets[path])); versions[ContainerMo(ar.streams)]+=len(items); model=NativePartModel(ar,None)
  for x in items:
   sk=next((v for v in model.sketches if v.object_id==x['sk']),None)
   if not sk:continue
   d=next((v for v in sk.dimensions if v.native_offset==x['at']),None)
   if not d:continue
   assert d.kind in ('radius','diameter')
   data=ar.require(sk.native_stream); at=x['at']; header=b'\xff\xff\x01\x00\x0b\x00sgCircleDim'; j=data.rfind(header,max(sk.native_offset,at-300),at)
   m=sk.markers; n=struct.unpack_from('<i',data,m[0].offset-14)[0]
   if not (0<n<len(m)):counts['points fail']+=1;continue
   k=struct.unpack_from('<i',data,m[n].offset-14)[0]
   if not(0<=k<len(m)-n):counts['lines fail']+=1;continue
   arcs=m[n+k:];
   if not arcs or struct.unpack_from('<i',data,arcs[0].offset-14)[0]!=len(arcs):counts['arcs fail']+=1;continue
   slot=d.operands[0].entity_index
   if not 0<=slot<len(arcs):counts['slot fail']+=1;continue
   a=arcs[slot]; coords=tuple(x.coordinates_mm for x in m); shape=MarkerCircular(a,coords,'circle' if a.endpoint_indices and a.endpoint_indices[0]==a.endpoint_indices[1] else 'arc')
   if shape is None: counts['no geometry']+=1;continue
   radius=shape[1].radius; ratio=2 if d.kind=='diameter' else 1
   center=coords[struct.unpack_from('<H',a.data,84)[0]]; end=coords[a.endpoint_indices[1]]
   if center is None or end is None or not math.isclose(math.dist(center,end),radius,rel_tol=1e-9,abs_tol=1e-8): counts['endpoint mismatch']+=1; continue
   if d.value_mm is None or not math.isclose(radius*ratio,d.value_mm,rel_tol=1e-9,abs_tol=1e-8): counts['value mismatch']+=1;continue
   if len(a.data)<102 or a.data[86:102]!=bytes.fromhex('feffffff'*4): counts['arc framing mismatch']+=1; continue
   counts['candidate']+=1; examples.append((path.split('/')[-1],sk.object_id,d.name,d.kind,d.value_mm,slot,round(radius,6),at,a.offset))
assert sum(counts.values())==sum(len(v) for v in groups.values())==214
assert sum(versions.values())==214
print(counts);print('versions',versions);print('\n'.join(map(str,examples)))
