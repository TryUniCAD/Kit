import argparse
import dataclasses
import hashlib
import json
from itertools import chain
from types import MappingProxyType
from pathlib import Path

from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.Vocabulary.ReadVocabulary import ReadVocabulary
from convert.Formats.Fusion.DocumentCodec.Records.ReadDocSchemas import ReadDocSchemas
from convert.Formats.Fusion.DocumentCodec.Records.MakeSegProfile import MakeSegProfile
from convert.Formats.Fusion.DocumentCodec.Records.MakeTargets import MakeTargets
from convert.Formats.Fusion.DocumentCodec.Records.DecodeSegment import DecodeSegment
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.DocumentCodec.Records.DocumentCatalog import DocumentCatalog
from convert.Formats.Fusion.EntityCodec.Vocabulary.NativeCatalog import NativeCatalog
from convert.Formats.Fusion.EntityCodec.Vocabulary.SelectClasses import SelectClasses
from convert.Formats.Fusion.EntityCodec.Vocabulary.CloseCatalog import CloseCatalog
from convert.Formats.Fusion.EntityCodec.Schema.EntityProfile import EntityProfile
from convert.Formats.Fusion.EntityCodec.Vocabulary.NativeRoot import KNativeRoot
from convert.Formats.Fusion.EntityCodec.EncodeEntities import EncodeEntities
from convert.Formats.Fusion.DocumentRead import ReadFusionDoc
from convert.Formats.Fusion.BodyInputs.ScaleControls import ReadScaleData
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import LocalRef, ValueSeries

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
GUID='D45FD6C4-161B-4240-BFAC-83A7C2C97A0C'


def digest(value):
    return hashlib.sha256(value).hexdigest()


def view(value):
    if dataclasses.is_dataclass(value):
        return {'type':type(value).__name__,**{f.name:view(getattr(value,f.name))for f in dataclasses.fields(value)}}
    if isinstance(value,tuple):return [view(v)for v in value]
    if isinstance(value,bytes):return {'size_bytes':len(value),'sha256':digest(value)}
    return value


def verify(row,candidate):
    payload=(ROOT/row['path']).read_bytes()
    if digest(payload)!=row['sha256'] or len(payload)!=row['size_bytes']:
        raise ValueError('schema input identity differs')
    container,indexes=ReadIndexed(payload)
    source=tuple(s for s in ReadDocSchemas() if s.ClassGuid.upper()!=GUID)
    targets=tuple(MakeTargets(v.Metadata)for v in indexes)
    original_catalog=DocumentCatalog(source)
    if original_catalog.Classes.get(GUID)!=candidate:
        raise ValueError('frozen candidate disagrees with preexisting native catalog')
    overridden=dict(original_catalog.Classes)
    overridden[GUID]=candidate
    catalog=NativeCatalog(MappingProxyType(overridden),original_catalog.NamedTypes)
    before=[];after=[];segments=[]
    for i,(stream,index)in enumerate(zip(container.Streams,indexes,strict=True)):
        external=tuple(chain.from_iterable(targets[:i]+targets[i+1:]))
        old=DecodeSegment(stream.BulkData,index,MakeSegProfile(source,index.Metadata,external))
        selected=SelectClasses(index.Metadata.Classes,catalog,True)
        profile=EntityProfile(KNativeRoot,CloseCatalog(selected,catalog,external),external,catalog.NamedTypes)
        if any(c.ClassGuid.upper()==GUID for c in index.Metadata.Classes):
            if next(c for c in profile.Classes if c.ClassGuid.upper()==GUID) is not candidate[0]:
                raise ValueError('candidate schema instance was not selected')
        current=DecodeSegment(stream.BulkData,index,profile)
        emitted=EmitDocSegment(current)
        if emitted.BulkData!=stream.BulkData or emitted.Metadata!=stream.Metadata:
            raise ValueError('candidate does not reconstruct full segment bytes')
        by_id={s.ObjectId:s for s in index.Spans if s.IsPrimary}
        records=EncodeEntities(current.Records,current.Metadata.Classes,current.Profile)
        for record,raw in zip(current.Records,records,strict=True):
            own=next((g for g in record.Groups if g.ClassGuid.upper()==GUID),None)
            if own is None:continue
            original=next(r for r in old.Records if r.ObjectId==record.ObjectId and r.IsPrimary==record.IsPrimary)
            before.extend({'object_id':original.ObjectId,'class_guid':g.ClassGuid,'opaque':view(g.Opaque),'own_field_count':len(g.Fields)}for g in original.Groups if g.ClassGuid.upper()==GUID)
            if own.Opaque is not None or len(own.Fields)!=9 or any(g.Opaque is not None for g in record.Groups):
                raise ValueError('scale class or inherited groups retain opaque bytes')
            fields={v.FieldName:v.Value for v in own.Fields}
            span=by_id[record.ObjectId]
            if raw.Payload!=stream.BulkData[span.PayloadOffset:span.EndOffset]:
                raise ValueError('scale record payload reconstruction differs')
            legacy=ReadScaleData(stream.BulkData,by_id,record.ObjectId)
            uniform=len(legacy.FactorIds)==1
            expected={'cacheScaleFactor':legacy.CachedFactor,'refPoint':LocalRef(legacy.CenterId),'scaleFactor':LocalRef(legacy.FactorIds[0])if uniform else None,'scaled':True,'sketchTrackingRef':ValueSeries(()),'uniformScaling':uniform,'xScaleFactor':None if uniform else LocalRef(legacy.FactorIds[0]),'yScaleFactor':None if uniform else LocalRef(legacy.FactorIds[1]),'zScaleFactor':None if uniform else LocalRef(legacy.FactorIds[2])}
            if fields!=expected:
                raise ValueError('typed scale fields disagree with independent legacy parser')
            after.append({'object_id':record.ObjectId,'schema_version':next(c.SchemaVersion for c in index.Metadata.Classes if c.ClassGuid.upper()==GUID),'own_fields':{k:view(v)for k,v in fields.items()},'own_field_count':len(fields),'scale_group_opaque_bytes':0,'all_inherited_group_opaque_bytes':0,'record_payload_size_bytes':len(raw.Payload),'record_payload_sha256':digest(raw.Payload),'exact_record_payload':True})
        segments.append({'segment_id':stream.SegmentId,'bulk_size_bytes':len(stream.BulkData),'bulk_sha256':digest(stream.BulkData),'metadata_sha256':digest(stream.Metadata),'exact_metadata':True,'exact_bulk':True,'bulk_slack_bytes':len(current.BulkSlack),'other_opaque_bytes':sum(len(g.Opaque or b'')for r in current.Records for g in r.Groups)})
    if len(after)!=1:raise ValueError('expected exactly one native scale')
    doc=ReadFusionDoc(payload)
    result=doc.feature_timeline[-1]
    return {'path':row['path'],'sha256':row['sha256'],'before':before,'after':after,'segments':segments,'legacy_bound_scale':view(result.definition),'legacy_parameter_ids':list(result.parameter_ids),'legacy_selected_bodies':len(result.definition.BodySelectionIds),'legacy_body_count':len(doc.bodies),'legacy_body_volumes_mm3':[v.topology.volume for v in doc.bodies]}


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():parser.error('output must be unused')
    candidate_path=HERE/'SchemaCandidate.json';raw=candidate_path.read_bytes();freeze=json.loads((HERE/'SchemaFreeze.json').read_text())
    if digest(raw)!=freeze['candidate_sha256']:raise ValueError('frozen candidate changed')
    candidates=tuple(v.Value for v in ReadVocabulary(candidate_path))
    if len(candidates)!=1 or candidates[0].SchemaVersion!=3 or candidates[0].ClassGuid!=GUID:raise ValueError('candidate scope differs')
    scope=json.loads((HERE/'SchemaInputs.json').read_text())
    results=[verify(v,candidates)for v in scope['inputs']]
    if digest(candidate_path.read_bytes())!=freeze['candidate_sha256']:raise ValueError('candidate changed during verification')
    report={'schema_version':1,'candidate_sha256':freeze['candidate_sha256'],'cases':len(results),'scale_records':sum(len(v['after'])for v in results),'own_fields_decoded':sum(a['own_field_count']for v in results for a in v['after']),'all_scale_payloads_exact':True,'all_segment_bytes_exact':True,'scale_opaque_bytes':0,'preexisting_native_catalog_equal':True,'candidate_instance_forced_in_verification':True,'results':results,'scope':'typed scale3 and inherited fields; other native classes/slack remain explicit; no writer/native conversion qualification'}
    args.output.parent.mkdir(exist_ok=True,parents=True);args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key]for key in ('cases','scale_records','own_fields_decoded','all_scale_payloads_exact','scale_opaque_bytes')}))


if __name__=='__main__':main()
