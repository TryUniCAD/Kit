import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import json
from struct import pack
import sys

parser=argparse.ArgumentParser(description='Research-only API attribute candidate codec; no production promotion or native calls')
parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3])
parser.add_argument('--corpus',type=Path,required=True)
parser.add_argument('--native-report',type=Path)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
sys.path.insert(0,str(args.root/'src'))
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.MetaCursor import MetaCursor
from convert.Formats.Fusion.EntityCodec.Wire.ReadRefMut import ReadRefMut
from convert.Formats.Fusion.EntityCodec.EncodeEntities import EncodeEntities
from convert.Formats.Fusion.EntityCodec.Frame.EmitFrameMut import EmitFrameMut
from convert.Formats.Fusion.EntityCodec.Schema.BindProfile import BindProfile
from convert.Formats.Fusion.EntityCodec.Wire.EmitReference import EmitReference
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef

ROOT='8D1CF8AB-CC88-4CBA-957B-CE70ED893F1E'
COLLECTION='D77FB9D4-4981-418D-B38D-42D1EB0A804A'
ASSET_OWNER='10A0C147-A5CF-4EE0-98A4-CAB6DE438138'
ENTITY_OWNER='9B42FB65-459B-4A8C-B1C1-C1C824450C79'
ATTRIBUTE='D77FB9D2-4981-418D-B38D-42D1EB0A804A'
LOOKUP='D77FB9D5-4981-418D-B38D-42D1EB0A804A'
KINDS={ROOT:'APIAttributeAssetRoot',COLLECTION:'APIAttributes',ASSET_OWNER:'APIAssetAttributeOwner',ENTITY_OWNER:'APIEntityAttributeOwner',ATTRIBUTE:'APIAttribute',LOOKUP:'APIAttributeLookupTable'}
MAX_COUNT=100000
MAX_STRING=2097152

class CandidateCursor:
 def __init__(self,data):
  self.cursor=MetaCursor(data)
  self.fields=[]
 def take(self,name,kind,read,emit):
  start=self.cursor.Offset;value=read();end=self.cursor.Offset
  assert emit(value)==self.cursor.DataValue[start:end]
  self.fields.append({'name':name,'wire':kind,'start':start,'end':end})
  return value
 def count(self):return self.cursor.ReadCount(MAX_COUNT)
 def string(self,name,kind):
  encoding='utf-16le' if kind=='utf16' else ('utf-8' if kind=='utf8' else 'ascii')
  def read():
   n=self.cursor.ReadCount(MAX_STRING)
   return self.cursor.TakeBytes(n*(2 if kind=='utf16' else 1)).decode(encoding)
  return self.take(name,kind,read,lambda value:emit_string(value,kind))
 def reference(self,name):
  return self.take(name,'reference',lambda:reference_to_tree(ReadRefMut(self.cursor)),reference_from_tree)
 def refs(self,name):
  def read():return [reference_to_tree(ReadRefMut(self.cursor)) for _ in range(self.count())]
  return self.take(name,'sequence<reference>',read,lambda values:pack('<I',len(values))+b''.join(reference_from_tree(v) for v in values))
 def boolean(self,name):
  def read():
   n=self.cursor.TakeBytes(1)[0]
   if n not in [0,1]:raise ValueError('invalid candidate boolean')
   return bool(n)
  return self.take(name,'bool',read,lambda value:bytes([int(value)]))

def reference_to_tree(value):
 if value is None:return None
 if not isinstance(value,LocalRef):raise ValueError('candidate codec has not qualified nonlocal attribute references')
 return {'object_id':value.ObjectId}

def reference_from_tree(value):
 return EmitReference(None if value is None else LocalRef(value['object_id']))

def emit_string(value,kind):
 encoded=value.encode('utf-16le' if kind=='utf16' else ('utf-8' if kind=='utf8' else 'ascii'))
 if len(encoded)>MAX_STRING:raise ValueError('candidate string exceeds bound')
 return pack('<I',len(encoded)//2 if kind=='utf16' else len(encoded))+encoded

def decode_api(guid,data):
 c=CandidateCursor(data);tree={'class_guid':guid,'kind':KINDS[guid],'qualification':'candidate; discovery-derived; not production-qualified'}
 if guid==ROOT:tree['own']={}
 elif guid==COLLECTION:tree['own']={'owners':c.refs('owners'),'parent':c.reference('parent')}
 elif guid==ASSET_OWNER:
  tree['candidate_own']={'owningRootEntityName':c.string('owningRootEntityName','ascii')}
  tree['candidate_base_APIAttributeOwner']={'attributes':c.refs('attributes'),'parent':c.reference('parent')}
  tree['unresolved']=['formal own/base split and field option/type declarations await retained schema evidence']
 elif guid==ENTITY_OWNER:
  tree['candidate_own']={'owningObjectPath':c.reference('owningObjectPath'),'owningObjectType':c.string('owningObjectType','ascii')}
  tree['candidate_base_APIAttributeOwner']={'attributes':c.refs('attributes'),'parent':c.reference('parent')}
  tree['unresolved']=['formal own/base split and field option/type declarations await retained schema evidence','nonnull owningObjectPath requires complete tracking path semantics']
 elif guid==ATTRIBUTE:tree['own']={'group':c.string('group','utf16'),'isCopied':c.boolean('isCopied'),'name':c.string('name','utf16'),'owner':c.reference('owner'),'value':c.string('value','utf8')}
 elif guid==LOOKUP:
  n=c.take('groupEntryCount','u32',c.count,lambda v:pack('<I',v));groups=[]
  for i in range(n):
   group=c.string('groupEntries/'+str(i)+'/group','utf16')
   m=c.take('groupEntries/'+str(i)+'/entryCount','u32',c.count,lambda v:pack('<I',v));entries=[]
   for j in range(m):entries.append({'name':c.string(f'groupEntries/{i}/entries/{j}/name','utf16'),'attribute':c.reference(f'groupEntries/{i}/entries/{j}/attribute')})
   groups.append({'group':group,'entries':entries})
  tree['own']={'candidate_group_entries':groups}
  tree['unresolved']=['inner group entries list/multimap/map multiplicity and duplicate-name semantics require mixed owners','lookup inclusion differs document versus entity owners; full policy not yet qualified']
 if c.cursor.Offset!=len(data):raise ValueError(f'candidate leaves {len(data)-c.cursor.Offset} unexplained bytes')
 tree['fields']=c.fields
 return tree

def bounded_refs(values):
 if not isinstance(values,list) or len(values)>MAX_COUNT:raise ValueError('candidate reference count exceeds bound')
 if any(value is None for value in values):raise ValueError('candidate owned collection requires nonnull references')
 if len({v['object_id'] for v in values})!=len(values):raise ValueError('duplicate candidate owned reference')
 return pack('<I',len(values))+b''.join(reference_from_tree(v) for v in values)

def encode_api(tree):
 guid=tree['class_guid']
 if guid==ROOT:
  if tree['own']:raise ValueError('API root own members must be empty')
  return b''
 if guid==COLLECTION:
  own=tree['own']
  return bounded_refs(own['owners'])+reference_from_tree(own['parent'])
 if guid in [ASSET_OWNER,ENTITY_OWNER]:
  own=tree['candidate_own'];base=tree['candidate_base_APIAttributeOwner']
  prefix=emit_string(own['owningRootEntityName'],'ascii') if guid==ASSET_OWNER else reference_from_tree(own['owningObjectPath'])+emit_string(own['owningObjectType'],'ascii')
  return prefix+bounded_refs(base['attributes'])+reference_from_tree(base['parent'])
 if guid==ATTRIBUTE:
  own=tree['own']
  if type(own['isCopied']) is not bool:raise ValueError('isCopied requires boolean')
  return emit_string(own['group'],'utf16')+bytes([int(own['isCopied'])])+emit_string(own['name'],'utf16')+reference_from_tree(own['owner'])+emit_string(own['value'],'utf8')
 if guid==LOOKUP:
  groups=tree['own']['candidate_group_entries']
  if len(groups)>MAX_COUNT or len({v['group'] for v in groups})!=len(groups):raise ValueError('duplicate/bounded lookup group')
  result=[pack('<I',len(groups))]
  for group in groups:
   entries=group['entries']
   if len(entries)>MAX_COUNT:raise ValueError('lookup entry count exceeds bound')
   result.extend([emit_string(group['group'],'utf16'),pack('<I',len(entries))])
   for item in entries:result.extend([emit_string(item['name'],'utf16'),reference_from_tree(item['attribute'])])
  return b''.join(result)
 raise ValueError('unadmitted API class')

def normalize_native_ref(value,roots):
 if not value:return None
 if value.get('rootId'):return {'object_id':roots[value['rootId']]}
 if value.get('entityId',-1)<0:raise ValueError('unknown native root reference')
 return {'object_id':value['entityId']}

def check_native_properties(tree,native,roots):
 fields=tree.get('own',{})|tree.get('candidate_own',{})|tree.get('candidate_base_APIAttributeOwner',{})
 checks=[]
 for name,value in fields.items():
  if name=='candidate_group_entries':continue
  if name not in native:
   checks.append({'field':name,'result':'missing_native_property'})
   continue
  expected=native[name]
  if name in ['owner','parent','owningObjectPath']:expected=normalize_native_ref(expected,roots)
  elif name in ['owners','attributes']:expected=[normalize_native_ref(v,roots) for v in expected]
  checks.append({'field':name,'result':'equal' if value==expected else 'mismatch','expected':expected})
 return checks

if args.output.exists():raise ValueError('choose an unused output directory')
args.output.mkdir(parents=True)
report_path=args.native_report or args.corpus/'AttributeCorpusReport.json'
native_report=json.loads(report_path.read_text()) if report_path.exists() else None
cases={x['id']:x for x in native_report['cases']} if native_report else {}
results=[]
for path in sorted(args.corpus.glob('*.f3d')):
 payload=path.read_bytes();doc=ReadDocument(payload);container,indexes=ReadIndexed(payload)
 case=cases.get(path.stem);property_path=path.with_suffix('.EntityProperties.json');native_props={};native_errors=[]
 if property_path.exists():
  for row in json.loads(property_path.read_text()):
   if 'properties' in row:native_props[row['identity']['entityId']]=row['properties']
   elif 'error' in row:native_errors.append({'object_id':row['identity'].get('entityId'),'error_type':row['error'].splitlines()[-1].split(':')[0]})
 all_roots={rec.Frame.RootId:rec.ObjectId for rec in doc.Segments[0].Records if rec.IsPrimary and rec.Frame.RootId}
 all_ids={rec.ObjectId for rec in doc.Segments[0].Records};records=[];unresolved=[]
 for seg,stream,index in zip(doc.Segments,container.Streams,indexes,strict=True):
  for declaration in seg.Metadata.Classes:
   if declaration.ClassGuid not in KINDS:continue
   expected_version=1 if declaration.ClassGuid==ATTRIBUTE else 0
   expected_base='D77FB9D3-4981-418D-B38D-42D1EB0A804A' if declaration.ClassGuid in [ASSET_OWNER,ENTITY_OWNER] else '98542EB9-A4F2-4137-A808-DBB5B3CD6159'
   if declaration.SchemaVersion!=expected_version or declaration.BaseGuid.upper()!=expected_base or declaration.ClassSpace!='EntityTracking':raise ValueError('unadmitted exact API class/version/base/namespace')
  spans={(span.ObjectId,span.TypeCode):span for span in index.Spans}
  catalog=BindProfile(seg.Profile,seg.Metadata.Classes)
  encoded=EncodeEntities(seg.Records,seg.Metadata.Classes,seg.Profile)
  for record,wire in zip(seg.Records,encoded,strict=True):
   if record.Groups[0].ClassGuid in KINDS and all(group.Opaque is None for group in record.Groups):
    frame=EmitFrameMut(record.Frame,record.IsPrimary,catalog)
    raw=wire.Payload[len(frame):]
    span=spans[(record.ObjectId,record.TypeCode)]
    original=stream.BulkData[span.PayloadOffset:span.EndOffset]
    if original[:len(frame)]!=frame or original[len(frame):len(frame)+len(raw)]!=raw:raise ValueError('typed API serialization differs from original native record')
    remainder=original[len(frame)+len(raw):]
    if remainder and (span!=index.Spans[-1] or remainder!=seg.BulkSlack):raise ValueError('unexplained bytes after typed API record')
    group_payloads=[(record.Groups[0],raw,span.PayloadOffset+len(frame),'typed SDK groups independently serialized and checked against native bytes')]
   else:
    group_payloads=[(group,group.Opaque,spans[(record.ObjectId,record.TypeCode)].EndOffset-len(group.Opaque),'opaque SDK group independently decoded') for group in record.Groups if group.Opaque is not None]
   for group,raw,payload_start,sdk_representation in group_payloads:
    if group.ClassGuid not in KINDS:
     unresolved.append({'segment':seg.Metadata.Header.SegmentId,'object_id':record.ObjectId,'class_guid':group.ClassGuid,'unknown_payload_length':len(raw),'sha256':sha256(raw).hexdigest(),'unknown_payload_hex':raw.hex(),'reason':'outside API attribute candidate grammar; explicit unresolved tracking/other class'})
     continue
    candidate=decode_api(group.ClassGuid,raw)
    reconstructed=encode_api(json.loads(json.dumps(candidate,ensure_ascii=True)))
    if reconstructed!=raw:raise ValueError('candidate exact reemit failed')
    span=spans[(record.ObjectId,record.TypeCode)]
    entry={'segment':seg.Metadata.Header.SegmentId,'object_id':record.ObjectId,'frame':asdict(record.Frame),'physical_record_span':asdict(span),'payload_bulk_start':payload_start,'sdk_representation':sdk_representation,'payload_length':len(raw),'payload_sha256':sha256(raw).hexdigest(),'candidate':candidate,'exact_reemit':True,'typed_candidate_bytes':len(raw),'unexplained_payload_bytes':0}
    prop=native_props.get(record.ObjectId)
    entry['native_property_checks']=check_native_properties(candidate,prop,all_roots) if prop else []
    if prop:entry['native_interface_id']=prop.get('interfaceId')
    records.append(entry)
 attributes=[r['candidate']['own'] for r in records if r['candidate']['class_guid']==ATTRIBUTE]
 owner_records={r['object_id']:r['candidate'] for r in records if r['candidate']['class_guid'] in [ASSET_OWNER,ENTITY_OWNER]}
 decoded_public=[]
 for a in attributes:
  owner=owner_records[a['owner']['object_id']]
  parent_type='adsk::fusion::FusionDocument' if owner['class_guid']==ASSET_OWNER else owner['candidate_own']['owningObjectType']
  decoded_public.append((parent_type,a['group'],a['name'],a['value']))
 decoded_public.sort()
 for r in records:
  c=r['candidate'];guid=c['class_guid'];own=c.get('own',{})
  if guid==COLLECTION:
   for owner_ref in own['owners']:
    owner=owner_records[owner_ref['object_id']]
    if owner['candidate_base_APIAttributeOwner']['parent']!={'object_id':r['object_id']}:raise ValueError('owner does not reciprocate parent collection')
  if guid in [ASSET_OWNER,ENTITY_OWNER]:
   base=c['candidate_base_APIAttributeOwner'];seen=set()
   for ref in base['attributes']:
    target=next((x for x in records if x['object_id']==ref['object_id']),None)
    if target is None or target['candidate']['class_guid']!=ATTRIBUTE:raise ValueError('owned target is not an API attribute')
    attr=target['candidate']['own']
    if attr['owner']!={'object_id':r['object_id']}:raise ValueError('attribute does not reciprocate owner')
    key=(attr['group'],attr['name'])
    if key in seen:raise ValueError('duplicate group/name within owner')
    seen.add(key)
 native_check={}
 if case:
  if sha256(payload).hexdigest()!=case['archive']['sha256']:raise ValueError('native corpus archive hash mismatch')
  for label in ['attributes_authored','attributes_reopened']:
   native_attributes=list(case[label])
   extra=case.get('additional_owner_'+label,{})
   if isinstance(extra,dict):
    for items in extra.values():native_attributes.extend(items)
   elif isinstance(extra,list):native_attributes.extend(extra)
   expected=sorted((a['parent_object_type'],a['group'],a['name'],a['value']) for a in native_attributes)
   native_check[label]={'equal':decoded_public==expected,'expected_count':len(expected),'decoded_count':len(decoded_public)}
   if decoded_public!=expected:raise ValueError('native value equality failed')
  if case['status']!='completed':raise ValueError('native case unfinished')
 lookup_checks=[]
 for r in records:
  c=r['candidate']
  if c['class_guid']==LOOKUP:
   for group in c['own']['candidate_group_entries']:
    for item in group['entries']:
     target=next((x for x in records if x['object_id']==item['attribute']['object_id']),None)
     equal=target is not None and target['candidate']['class_guid']==ATTRIBUTE and target['candidate']['own']['group']==group['group'] and target['candidate']['own']['name']==item['name']
     lookup_checks.append(equal)
     if not equal:raise ValueError('candidate lookup does not resolve matching group and name')
 slack=[{'segment':s.Metadata.Header.SegmentId,'bytes':len(s.BulkSlack),'sha256':sha256(s.BulkSlack).hexdigest(),'hex':s.BulkSlack.hex(),'semantic_classification':'not established by this API attribute grammar'} for s in doc.Segments if s.BulkSlack]
 tree={'preserved_stream_slack':slack,'coverage_scope':'API record groups only; other opaque record groups, stream slack, geometry and other archive carriers are not qualified','archive':path.name,'sha256':sha256(payload).hexdigest(),'records':records,'unresolved_records':unresolved}
 tree_path=args.output/(path.stem+'.CandidateTree.json');tree_path.write_text(json.dumps(tree,indent=2,ensure_ascii=True)+'\n')
 failures=[{'object_id':r['object_id'],**v} for r in records for v in r['native_property_checks'] if v['result']!='equal']
 if failures:raise ValueError('native property mismatch: '+json.dumps(failures))
 results.append({'case':path.stem,'sha256':sha256(payload).hexdigest(),'candidate_tree':str(tree_path),'candidate_tree_sha256':sha256(tree_path.read_bytes()).hexdigest(),'api_records':len(records),'attributes':len(attributes),'typed_candidate_payload_bytes':sum(r['typed_candidate_bytes'] for r in records),'unexplained_api_payload_bytes':0,'unresolved_other_payload_bytes':sum(r['unknown_payload_length'] for r in unresolved),'unresolved_other_records':unresolved,'preserved_stream_slack':slack,'exact_candidate_reemission':all(r['exact_reemit'] for r in records),'native_public_value_checks':native_check,'native_property_equalities':sum(v['result']=='equal' for r in records for v in r['native_property_checks']),'native_property_parse_errors':native_errors,'lookup_targets_verified':len(lookup_checks),'strict_decode_qualified':False})
summary={'status':'research candidate only; discovery byte coverage and native value equality do not establish complete CAD decoding','candidate_grammar_versions':{'APIAttribute':1,'other_API_classes':0},'source_root':str(args.root),'candidate_script_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'native_report':str(report_path) if native_report else None,'native_report_sha256':sha256(report_path.read_bytes()).hexdigest() if native_report else None,'native_report_capture_revision':native_report.get('source_revision') if native_report else None,'application_build':native_report.get('application_build') if native_report else None,'cases':results,'unresolved_obligations':['formal initialized own member descriptors/version options and inherited boundaries','APIAttributes owners count>1 on same parent container','lookup duplicate group/name across different owners and group count>1','isCopied false domain and API copy behavior','Unicode/nonBMP group and name strings plus nonBMP attribute value','empty-after-final-delete owner/lookup lifecycle','complete owningObjectPath tracking classes for body attributes','reserved unrelated holdout parse prediction and native readback equivalence','hole/chamfer feature projection separate from attribute metadata'],'totals':{'files':len(results),'api_records':sum(r['api_records'] for r in results),'attributes':sum(r['attributes'] for r in results),'typed_candidate_api_payload_bytes':sum(r['typed_candidate_payload_bytes'] for r in results),'unexplained_api_payload_bytes':sum(r['unexplained_api_payload_bytes'] for r in results),'unresolved_other_payload_bytes':sum(r['unresolved_other_payload_bytes'] for r in results),'native_property_equalities':sum(r['native_property_equalities'] for r in results),'preserved_stream_slack_bytes':sum(s['bytes'] for r in results for s in r['preserved_stream_slack']),'strict_decoded_features':0,'holdout_files':sum(c.get('split')=='holdout' for c in cases.values())}}
summary_path=args.output/'CandidateReport.json';summary_path.write_text(json.dumps(summary,indent=2,ensure_ascii=True)+'\n')
print(json.dumps(summary['totals']))
