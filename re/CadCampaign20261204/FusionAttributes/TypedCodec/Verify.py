import sys,json,hashlib,subprocess,argparse
from pathlib import Path
parser=argparse.ArgumentParser(description='Verify typed API records in real native archives without claiming full semantic acceptance')
parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[4])
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
R=args.root.resolve()
if args.output.exists() or args.output.resolve().is_relative_to(R):raise ValueError('choose an unused external verification output directory')
sys.path.insert(0,str(R/'src'))
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.EntityCodec.EncodeEntities import EncodeEntities
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
ROOT='8D1CF8AB-CC88-4CBA-957B-CE70ED893F1E';COLLECTION='D77FB9D4-4981-418D-B38D-42D1EB0A804A';OWNER='D77FB9D3-4981-418D-B38D-42D1EB0A804A';ASSET='10A0C147-A5CF-4EE0-98A4-CAB6DE438138';ENTITY='9B42FB65-459B-4A8C-B1C1-C1C824450C79';ATTRIBUTE='D77FB9D2-4981-418D-B38D-42D1EB0A804A';LOOKUP='D77FB9D5-4981-418D-B38D-42D1EB0A804A';API={ROOT,COLLECTION,OWNER,ASSET,ENTITY,ATTRIBUTE,LOOKUP}
def ref(v):return None if v is None else {'object_id':v.ObjectId}
def fields(r):return {f.FieldName:f.Value for g in r.Groups for f in g.Fields}
def semantic(r):
 f=fields(r);guid=r.Groups[0].ClassGuid
 if guid==ROOT:return {}
 if guid==COLLECTION:return {'owners':[ref(v) for v in f['owners'].Items],'parent':ref(f['parent'])}
 if guid in [ASSET,ENTITY]:
  own={'owningRootEntityName':f['owningRootEntityName']} if guid==ASSET else {'owningObjectPath':ref(f['owningObjectPath']),'owningObjectType':f['owningObjectType']}
  return own|{'attributes':[ref(v) for v in f['attributes'].Items],'parent':ref(f['parent'])}
 if guid==ATTRIBUTE:return {k:ref(v) if k=='owner' else v for k,v in f.items()}
 if guid==LOOKUP:return {'candidate_group_entries':[{'group':outer.First,'entries':[{'name':inner.First,'attribute':ref(inner.Second)} for inner in outer.Second.Items]} for outer in f['attributes'].Items]}
rows=[]
scope_path=Path(__file__).with_name('InputScope.json')
scope=json.loads(scope_path.read_bytes())['files']
paths=[R/entry['file'] for entry in scope]
for p,entry in zip(paths,scope,strict=True):
 if not p.resolve().is_relative_to(R) or hashlib.sha256(p.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('input scope path or hash mismatch')
for p in paths:
 raw=p.read_bytes();doc=ReadDocument(raw);container,indexes=ReadIndexed(raw);api_count=0;attributes=[];api_bytes=0;all_exact=True;unknown=[];checks=0;mismatches=[]
 fixture=R/'re/CadCampaign20261204/FusionAttributes/DecodedAttributes'/(p.stem+'.CandidateTree.json');expected={r['object_id']:r['candidate'] for r in json.loads(fixture.read_bytes())['records']} if fixture.exists() else {}
 for seg,stream,index in zip(doc.Segments,container.Streams,indexes,strict=True):
  encoded=EncodeEntities(seg.Records,seg.Metadata.Classes,seg.Profile)
  rebuilt=EmitDocSegment(seg)
  if rebuilt.BulkData!=stream.BulkData or rebuilt.Metadata!=stream.Metadata:raise ValueError('full segment metadata or bulk mismatch '+p.name)
  if seg.BulkSlack and index.Spans[-1].ObjectId==seg.Records[-1].ObjectId:encoded=(*encoded[:-1],__import__('dataclasses').replace(encoded[-1],Payload=encoded[-1].Payload+seg.BulkSlack))
  for rec,wire,span in zip(seg.Records,encoded,index.Spans,strict=True):
   original=stream.BulkData[span.PayloadOffset:span.EndOffset]
   if wire.Payload!=original:
    mismatches.append({'segment':seg.Metadata.Header.SegmentId,'record_id':rec.ObjectId,'guid':rec.Groups[0].ClassGuid,'original_sha256':hashlib.sha256(original).hexdigest(),'emitted_sha256':hashlib.sha256(wire.Payload).hexdigest()})
    if rec.Groups[0].ClassGuid in API:raise ValueError('API record payload mismatch '+p.name+' '+str(rec.ObjectId))
   all_exact &= wire.Payload==original
   if rec.Groups[0].ClassGuid in API:
    api_count+=1;api_bytes+=len(wire.Payload)
    if any(g.Opaque is not None for g in rec.Groups):raise ValueError('API remained opaque')
    own=semantic(rec)
    if rec.Groups[0].ClassGuid==ATTRIBUTE:attributes.append(own)
    if expected:
     candidate=expected[rec.ObjectId];wanted=candidate.get('own',{})|candidate.get('candidate_own',{})|candidate.get('candidate_base_APIAttributeOwner',{})
     if own!=wanted:raise ValueError('native candidate semantic mismatch '+p.name+' '+str(rec.ObjectId))
     checks+=1
   for g in rec.Groups:
    if g.Opaque is not None:unknown.append({'guid':g.ClassGuid,'bytes':len(g.Opaque)})
 try: graph=BuildGraph(doc);graph_status='typed graph constructed; semantic qualification not attempted'
 except ValueError as e:graph_status='still refused: '+str(e)
 rows.append({'file':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'api_records':api_count,'attribute_values':len(attributes),'api_record_bytes':api_bytes,'all_record_payloads_with_preserved_stream_slack_exact':all_exact,'non_api_record_mismatches':mismatches,'semantic_equalities':checks,'unresolved_record_groups':unknown,'preserved_stream_slack':[{'segment':s.Metadata.Header.SegmentId,'bytes':len(s.BulkSlack),'sha256':hashlib.sha256(s.BulkSlack).hexdigest(),'hex':s.BulkSlack.hex(),'semantic_classification':'not established by this metadata codec'} for s in doc.Segments if s.BulkSlack],'graph_status':graph_status,'strict_decode_qualified':False})
 print(p.name,api_count,checks,sum(x['bytes'] for x in unknown),flush=True)
report={'schema':1,'input_scope_sha256':hashlib.sha256(scope_path.read_bytes()).hexdigest(),'stage':'typed attribute reader verification; not complete native semantic acceptance','verification_tool_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'source_pins':{p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ['src/convert/Formats/Fusion/EntityCodec/Wire/ReadUtfTextMut.py','src/convert/Formats/Fusion/EntityCodec/Wire/EmitUtfText.py','src/convert/Formats/Fusion/EntityCodec/Schema/WireType.py','src/convert/Formats/Fusion/EntityCodec/Schema/CheckWireType.py','src/convert/Formats/Fusion/EntityCodec/Values/ReadValueMut.py','src/convert/Formats/Fusion/EntityCodec/Values/EmitValueMut.py','src/convert/Formats/Fusion/DocumentCodec/Records/ReadDocSchemas.py','src/convert/adapters/Fusion/Native/Graph/ReadNames.py','src/convert/Formats/Fusion/DocumentCodec/Vocabulary/ApiAttributeClasses.json','src/convert/Formats/Fusion/DocumentCodec/Records/EmitDocSegment.py','src/convert/Formats/Fusion/DocumentCodec/Records/DecodeSegment.py']},'source_revision':subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip(),'cases':rows,'totals':{'files':len(rows),'api_records':sum(r['api_records'] for r in rows),'attributes':sum(r['attribute_values'] for r in rows),'native_semantic_equalities':sum(r['semantic_equalities'] for r in rows),'remaining_opaque_record_group_bytes':sum(x['bytes'] for r in rows for x in r['unresolved_record_groups']),'all_segments_metadata_and_bulk_exact':True,'all_record_payloads_with_preserved_stream_slack_exact':all(r['all_record_payloads_with_preserved_stream_slack_exact'] for r in rows),'preserved_stream_slack_bytes':sum(x['bytes'] for r in rows for x in r['preserved_stream_slack']),'strict_qualified_features':0}}
args.output.mkdir()
(args.output/'VerificationReport.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['totals']))
