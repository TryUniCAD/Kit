import sys,pathlib,json,struct,collections,hashlib
sys.stdout.reconfigure(encoding='utf-8'); r=pathlib.Path(__file__).resolve().parents[2];sys.path[:0]=[str(r/'src'),str(r/'re/automation')]
from Corpus import open_blob_batch,read_pinned_blob
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Archive import ReadTag,ArchiveError
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Sketch.CircularMembers import CircularCursor
from convert.adapters.solidworks.Sketch.Cursor import ReadDimFields
p=pathlib.Path(sys.argv[1]); scan=pathlib.Path(sys.argv[2]); assert hashlib.sha256((p/'Documents.json').read_bytes()).hexdigest()=='9040d38e610a0cdddb7c89704f264bd05ce0cc50c8380823d70f2176a024a1e53'; assert hashlib.sha256(scan.read_bytes()).hexdigest()=='f8b189d6339cb136156e001d41855fb0a502e144403f0c0d8600f56abec4dec0'; docs=json.loads((p/'Documents.json').read_text(encoding='utf-8'))['documents']; assets={a['path']:a for a in json.loads((r/'re/automation/Corpus.json').read_text(encoding='utf-8'))['assets']}; rows=json.loads(scan.read_text(encoding='utf-8')); groups=collections.defaultdict(list)
for x in rows:
 if len(x['ops'])==1 and x['raw']:groups[x['name']].append(x)
def legacy(c):
 c.ReadInts('<i'); value=c.ReadObject('moLengthParameter_c'); c.ReadObject(None); dim,*_=c.ReadInts('<4i'); c.ReadObject(None); state=c.ReadInts('<H')[0]; return dim,value,state
def replay(data,j):
 header=ReadTag(data,j); assert header.class_name=='sgCircleDim'; param_at=j+header.size+4; param=ReadTag(data,param_at); assert param.class_name=='moLengthParameter_c'; node_at=param_at+param.size; node=ReadTag(data,node_at); assert node.kind=='classref'; text=node_at+node.size; assert data[text:text+3]==b'\xff\xfe\xff'; at=text+4+2*data[text+3]+22
 arc=ReadTag(data,at+43); assert arc.kind=='classref'; placeholder=ReadTag(data,at+55); assert placeholder.class_name=='sgEntHandle'; nxt=at+55+placeholder.size+14+32; nexttag=ReadTag(data,nxt); assert nexttag.kind=='classref'; seed=nexttag.index
 assert node.index < seed and arc.index < seed and node.index != arc.index
 cursor=CircularCursor(ArchiveCursor(data,j,seed,{node.index:'moNodeName_c',arc.index:'sgArcHandle'},{}));cursor.PointerEvents=[]
 cursor.TakePointer(('sgCircleDim',)); _,scalar,state=legacy(cursor); typ,count,deleted,reserved,tail=cursor.ReadInts('<i4H'); assert state==0 and count==2 and deleted in (0,1) and reserved==0 and tail==0 and typ in (3,15)
 a=cursor.ReadObject('sgArcHandle'); b=cursor.ReadObject('sgEntHandle'); assert cursor.Handles[b]==(-2,-1,0); assert cursor.ReadInts('<2i')==(0,0) and cursor.ReadPoint(3)==(1,0,0); assert cursor.Offset==nxt
 cursor.TakePointer(('sgCircleDim',)); _,s2,state2=legacy(cursor); t2,c2,d2,r2,z2=cursor.ReadInts('<i4H'); a2=cursor.ReadObject('sgArcHandle'); b2=cursor.ReadObject('sgEntHandle'); assert cursor.ReadInts('<2i')==(0,0) and cursor.ReadPoint(3)==(1,0,0)
 assert (state2,t2,c2,r2,z2)==(state,typ,count,reserved,tail) and {deleted,d2}=={0,1} and cursor.Handles[b2]==(-2,-1,0) and cursor.Scalars[scalar][0]==cursor.Scalars[s2][0] and cursor.Handles[a]==cursor.Handles[a2]
 return seed,arc.index,cursor.PointerEvents
ct=collections.Counter(); examples=[]
with open_blob_batch(r) as b:
 for path in docs:
  raw=(p/docs[path]["directory"]/"document.json").read_bytes()
  assert hashlib.sha256(raw).hexdigest()==docs[path]["sha256"]["document.json"]
  items=groups.get(path.split('/')[-1]);
  if not items or path not in assets:continue
  ar=SldprtArchive.FromBytes(read_pinned_blob(b,assets[path])); model=NativePartModel(ar,None)
  for stream in {v.native_stream for v in model.sketches}:
   data=ar.require(stream); pat=b'\xff\xff\x01\x00\x0b\x00sgCircleDim'; j=data.find(pat)
   if j<0:ct['no-declaration']+=1; continue
   try: seed,arc,events=replay(data,j)
   except (AssertionError,ArchiveError,IndexError,struct.error,KeyError) as e:ct['replay-refused']+=1;continue
   matched=0
   for row in items:
    at=row['at']; name=row['id'].split(':dimension:')[-1].split(':')[0]; pos=at-22-4-len(name)*2
    if pos<10 or data[pos:pos+4]!=b'\xff\xfe\xff'+bytes([len(name)]):continue
    if data[pos+4:pos+4+len(name)*2]!=name.encode('utf-16le'):continue
    if struct.unpack_from('<H',data,pos-10)[0]!=(seed|0x8000):continue
    if row['ops'][0][0]!=(arc|0x8000):continue
    matched+=1
   ct['seeded-streams']+=1; ct['matching-candidates']+=matched;examples.append((path.split('/')[-1],stream,j,seed,arc,matched))
print(ct);print('\n'.join(map(str,examples)))
