import sys,pathlib,json,hashlib
r=pathlib.Path(__file__).resolve().parents[2]; sys.path[:0]=[str(r/'src'),str(r/'re/automation')]
from Corpus import open_blob_batch,read_pinned_blob
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Archive import ReadTag
controls = [
 ('SegmentsVendorCojinete.json','762f746d61456152294b1a324166ba3967bfdc12ef1e27c5ce5db63f23829c4b','COJINETE INFERIOR.SLDPRT','c9834f264bec844a19b605246f907f44104c5b97773938b124a93cef6c65fb90','4772e6efceed53404c3db8bdbb79b1e78419fcd92d38c07f1baf6a83192e3ae7',(199,207,213),((8577,8660,8672),(8863,8946,8958))),
 ('SegmentsVendorRing.json','1fba317f904c439fea274f5352fea33a985d4ce37d6ecfdf7e33d3fbe9b82aff','Piston Ring KF.SLDPRT','9a8cf4bc4d41512785c2aa3f18eafcd8a51296683eaff75a6bd9f3c8dfe23128','273723a6e24c78bc4c52473adb5af800f4a2984930a1183ffca063b30469d1fd',(193,206,212),((7612,7695,7707),(7898,7981,7993))),
]
manifest=json.loads((r/'re/automation/Corpus.json').read_text(encoding='utf-8'))
with open_blob_batch(r) as batch:
 for filename,trace_hash,suffix,source_hash,stream_hash,indices,rows in controls:
  trace_path=r/'re/data/segments/Streams'/filename
  assert hashlib.sha256(trace_path.read_bytes()).hexdigest()==trace_hash
  trace=json.loads(trace_path.read_text(encoding='utf-8'))
  asset=next(a for a in manifest['assets'] if a['path'].endswith('/'+suffix)); assert asset['sha256']==source_hash
  archive=SldprtArchive.FromBytes(read_pinned_blob(batch,asset)); data=archive.require('Contents/Config-0-ResolvedFeatures')
  assert hashlib.sha256(data).hexdigest()==stream_hash
  classes={}; objects={}; counter=trace['base_map_index']; checked=0
  for event in trace['segments']:
   tag=ReadTag(data,event['offset']); assert tag.token==event['tag'] and tag.kind==event['kind']
   assert counter==event['map_index']==event['modelled_index']
   if tag.kind=='definition':
    assert tag.class_name==event['class_name'] and event['class_index']==event['map_index'] and event['object_index']==event['map_index']+1
    assert event['class_index'] not in classes
    classes[event['class_index']]=tag.class_name
    objects[counter+1]=tag.class_name; counter+=2
   elif tag.kind=='classref' and tag.index in classes:
    assert tag.index==event['class_index'] and classes[tag.index]==event['class_name'] and event['object_index']==event['map_index']
    objects[counter]=classes[tag.index]; counter+=1; checked+=1
   elif tag.kind=='classref':
    assert tag.index<trace['base_map_index'] and tag.index==event['class_index'] and event['object_index']==counter
    objects[counter]=event['class_name']; counter+=1
   elif tag.kind=='objectref':
    assert tag.index==event['object_index'] and (tag.index<trace['base_map_index'] or tag.index in objects)
    if tag.index in objects:
     assert event['class_name'] in (objects[tag.index], 'backref->'+str(tag.index))
   else:
    assert tag.kind=='null'
  names=('sgArcHandle','sgCircleDim','sgEntHandle')
  assert tuple(trace['class_index'][name] for name in names)==indices
  first=next(i for i,event in enumerate(trace['segments']) if event['class_name']=='sgCircleDim')
  anchor=trace['segments'][first]; parameter=trace['segments'][first+1]
  assert anchor['kind']=='definition' and anchor['class_index']==indices[1]
  assert parameter['kind']=='definition' and parameter['class_name']=='moLengthParameter_c' and parameter['class_index']==indices[1]+2
  second=next(event for event in trace['segments'][first+1:] if event['class_name']=='sgCircleDim')
  assert second['kind']=='classref' and second['class_index']==indices[1]
  for row in rows:
   for offset,name,index in zip(row,('sgCircleDim','sgArcHandle','sgEntHandle'),(indices[1],indices[0],indices[2])):
    event=next(e for e in trace['segments'] if e['offset']==offset); assert event['class_name']==name and event['class_index']==index
  print(suffix,'trace events',len(trace['segments']),'typed class references',checked,'radial driving rows',len(rows))
