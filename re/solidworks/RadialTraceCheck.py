import sys,pathlib,json,hashlib
r=pathlib.Path(__file__).resolve().parents[2]; sys.path[:0]=[str(r/'src'),str(r/'re/automation')]
from Corpus import open_blob_batch,read_pinned_blob
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Archive import ReadTag
trace_path=r/'re/data/segments/Streams/SegmentsVendorCojinete.json'
assert hashlib.sha256(trace_path.read_bytes()).hexdigest()=='762f746d61456152294b1a324166ba3967bfdc12ef1e27c5ce5db63f23829c4b'
trace=json.loads(trace_path.read_text(encoding='utf-8')); manifest=json.loads((r/'re/automation/Corpus.json').read_text(encoding='utf-8'))
asset=next(a for a in manifest['assets'] if a['path'].endswith('/COJINETE INFERIOR.SLDPRT'))
assert asset['sha256']=='c9834f264bec844a19b605246f907f44104c5b97773938b124a93cef6c65fb90'
with open_blob_batch(r) as batch:
 archive=SldprtArchive.FromBytes(read_pinned_blob(batch,asset)); data=archive.require('Contents/Config-0-ResolvedFeatures')
assert hashlib.sha256(data).hexdigest()=='4772e6efceed53404c3db8bdbb79b1e78419fcd92d38c07f1baf6a83192e3ae7'
classes={}; checked=0
for event in trace['segments']:
 tag=ReadTag(data,event['offset']); assert tag.token==event['tag'] and tag.kind==event['kind']
 if tag.kind=='definition':
  assert tag.class_name==event['class_name'] and event['class_index']==event['map_index'] and event['object_index']==event['map_index']+1
  assert event['class_index'] not in classes
  classes[event['class_index']]=tag.class_name
 elif tag.kind=='classref' and tag.index in classes:
  assert tag.index==event['class_index'] and classes[tag.index]==event['class_name'] and event['object_index']==event['map_index']
  checked+=1
assert {name:trace['class_index'][name] for name in ('sgArcHandle','sgCircleDim','sgEntHandle')}=={'sgArcHandle':199,'sgCircleDim':207,'sgEntHandle':213}
for offset,name,index in ((8381,'sgCircleDim',207),(8660,'sgArcHandle',199),(8672,'sgEntHandle',213),(8903-40,'sgCircleDim',207),(8946,'sgArcHandle',199),(8958,'sgEntHandle',213)):
 event=next(e for e in trace['segments'] if e['offset']==offset); assert event['class_name']==name and event['class_index']==index
print('trace events',len(trace['segments']),'typed class references',checked,'radial driving rows',2)
