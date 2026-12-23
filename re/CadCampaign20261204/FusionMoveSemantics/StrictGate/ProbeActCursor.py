import argparse,dataclasses,hashlib,json
from pathlib import Path

from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.EntityCodec.EncodeEntities import EncodeEntities
from convert.Formats.Fusion.EntityCodec.Schema.BindProfile import BindProfile
from convert.Formats.Fusion.EntityCodec.Records.BindRecords import BindRecords
from convert.Formats.Fusion.EntityCodec.Records.RecordGroups import RecordGroups
from convert.Formats.Fusion.EntityCodec.Frame.ReadFrameMut import ReadFrameMut
from convert.Formats.Fusion.EntityCodec.Values.ReadGroupsMut import ReadGroupsMut
from convert.Formats.Fusion.EntityCodec.Values.ReadValueMut import ReadValueMut
from convert.Formats.Fusion.SegmentCodec.Bulk.BulkRecord import BulkRecord
from convert.Formats.Fusion.MetaCursor import MetaCursor

ROOT=Path(__file__).resolve().parents[4]
INPUTS=ROOT/'re/CadCampaign20261204/FusionNative/Inputs'


def digest(value):return hashlib.sha256(value).hexdigest()


def view(v):
 if dataclasses.is_dataclass(v):return {'type':type(v).__name__,**{f.name:view(getattr(v,f.name))for f in dataclasses.fields(v)}}
 if isinstance(v,tuple):return [view(x)for x in v]
 if isinstance(v,bytes):return {'size_bytes':len(v),'sha256':digest(v)}
 return v


def inspect(path):
 raw=path.read_bytes();model=ReadDocument(raw);container,indexes=ReadIndexed(raw)
 index=next(i for i,s in enumerate(model.Segments)if s.Metadata.Header.SegmentId==1)
 segment=model.Segments[index];stream=container.Streams[index];spans=indexes[index].Spans
 records=tuple(BulkRecord(s.TypeCode,s.ObjectId,s.IsPrimary,stream.BulkData[s.PayloadOffset:s.EndOffset])for s in spans)
 catalog=BindProfile(segment.Profile,segment.Metadata.Classes);scope=BindRecords(records,segment.Metadata.Classes);last=records[-1]
 cursor=MetaCursor(last.Payload);frame=ReadFrameMut(cursor,last.IsPrimary,catalog);frame_end=cursor.Offset
 lineage=RecordGroups(last.ObjectId,last.TypeCode,scope,catalog)
 groups=ReadGroupsMut(cursor,lineage,catalog,0,ReadValueMut)
 encoded=EncodeEntities(segment.Records,segment.Metadata.Classes,segment.Profile)[-1].Payload
 emitted=EmitDocSegment(segment)
 assert last.Payload==encoded+segment.BulkSlack and cursor.Offset==len(encoded)
 assert emitted.BulkData==stream.BulkData and emitted.Metadata==stream.Metadata
 row={'path':str(path.relative_to(ROOT)),'sha256':digest(raw),'segment_id':1,'last_object_id':last.ObjectId,'last_type_code':last.TypeCode,'is_primary':last.IsPrimary,'indexed_payload_offset':spans[-1].PayloadOffset,'indexed_end_offset':spans[-1].EndOffset,'indexed_payload_size':len(last.Payload),'frame_cursor_end':frame_end,'typed_cursor_end':cursor.Offset,'absolute_typed_end':spans[-1].PayloadOffset+cursor.Offset,'original_payload_sha256':digest(last.Payload),'typed_prefix_sha256':digest(encoded),'slack_size_bytes':len(segment.BulkSlack),'slack_sha256':digest(segment.BulkSlack),'frame':view(frame),'lineage':[{'class_guid':s.ClassGuid,'base_guid':s.BaseGuid,'version':s.SchemaVersion,'saved_members':[view(f)for f in s.Members if f.IsSaved]}for s in lineage],'decoded_groups':view(groups),'exact_record_prefix':True,'exact_full_segment_bulk':True,'exact_full_segment_metadata':True,'conclusion':'declared typed groups exhaust their own frame/count/value grammar; remaining bytes remain uninterpreted stream slack, not an admitted field or discarded padding'}
 return row


def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():p.error('output must be unused')
 paths=[INPUTS/'MoveBodyBaseline.f3d',INPUTS/'MoveBodyEditDxMm.f3d']
 paths+=[v for v in INPUTS.glob('Chamfer*.f3d')if digest(v.read_bytes())=='b930f38b8b70a3b9d87a133f4343c3a1aaaa05fd679e8406f7c8247236c46877']
 results=[inspect(v)for v in paths]
 known={'act_slack_rule':'Documentation/Gotchas/Conversion/Fusion/Records/FusionActBulkSlack.md','prior_case':'Documentation/Gotchas/Conversion/Fusion/Records/FusionIndexedPayloadIncludesStreamSlack.md'}
 a.output.parent.mkdir(exist_ok=True,parents=True);a.output.write_text(json.dumps({'schema':1,'results':results,'known_research':known,'strict_edit_qualified':False,'native_calls':0},indent=2,sort_keys=True)+'\n');print(json.dumps({'cases':len(results),'slack_counts':[v['slack_size_bytes']for v in results],'edit_qualified':False}))


if __name__=='__main__':main()
