import argparse,hashlib,json,runpy,subprocess,sys
from pathlib import Path

from convert import open_document
from convert.adapters.Fusion.State.DecodeState import DecodeState
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from interchange.Features.FeatureBoundMove import BoundMove
from interchange.Features.MoveValues import GetMoveValues

ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent


def digest(value):return hashlib.sha256(value).hexdigest()


def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():p.error('output must be unused')
 source=ROOT/'re/CadCampaign20261204/FusionNative/Inputs/MoveBodyBaseline.f3d';raw=source.read_bytes();doc=open_document(source)
 feature=doc.feature_timeline[-1];definition=feature.definition
 if not isinstance(definition,BoundMove):raise ValueError('missing strict BoundMove')
 params={v.id:v for v in doc.parameters};picks={v.id:v for v in doc.selections};shift=GetMoveValues(feature,definition,params,picks);body=doc.bodies[0];bounds=body.topology.bounding_box
 if bounds is None or DecodeState(doc.metadata['fusion.native_state']['model'])!=ReadDocument(raw):raise ValueError('full native state differs')
 axes=[]
 for identity in definition.TranslationParameterIds:
  param=params[identity];expr=param.expression
  if expr is None or param.value.unit!='mm':raise ValueError('missing current length binding')
  axes.append({'name':param.name,'expression':expr.source,'value_internal':param.value.value/10,'unit':'mm','dependencies':[params[i].name for i in expr.parameter_ids]})
 actual={'body_count':len(doc.bodies),'volume_mm3':body.topology.volume,'surface_area_mm2':body.topology.surface_area,'body':{'name':body.name,'bounding_box_mm':[[bounds.minimum.x,bounds.minimum.y,bounds.minimum.z],[bounds.maximum.x,bounds.maximum.y,bounds.maximum.z]],'faces':body.topology.face_count,'edges':body.topology.edge_count,'vertices':body.topology.vertex_count},'recipe_definition':{'type':'MoveFeature','parametric':True,'definition_type':'MoveFeatureTranslateXYZDefinition','design_space':definition.CoordinateSpace=='design','parameters':{'dx_mm':axes[0]},'y_distance':axes[1],'z_distance':axes[2],'input_entities':[{'name':picks[definition.BodySelectionIds[0]].name,'type':'BRepBody'}]}}
 truthpath=HERE.parent/'Evidence/NativeTruth.json';truth=json.loads(truthpath.read_text());compare=runpy.run_path(str(HERE.parent/'VerifyMove.py'))['compare'];comparisons=[]
 for observed in truth['observations'][0]:
  expected={k:observed[k]for k in ('body_count','volume_mm3','surface_area_mm2','recipe_definition')};expected['body']={k:observed['bodies'][0][k]for k in ('name','bounding_box_mm','faces','edges','vertices')};comparisons+=compare(actual,expected)
 edit=ROOT/'re/CadCampaign20261204/FusionNative/Inputs/MoveBodyEditDxMm.f3d'
 try:open_document(edit)
 except ValueError as ex:
  if 'unqualified bulk stream slack'not in str(ex):raise
  refusal=str(ex)
 else:raise ValueError('edited archive was incorrectly qualified')
 text=doc.to_json()
 if type(doc).from_json(text)!=doc:raise ValueError('complete strict JSON roundtrip differs')
 a.output.mkdir(parents=True)
 (a.output/'MoveBodyBaseline.StrictDocument.json').write_text(text+'\n')
 report={'schema':1,'baseline_input_sha256':digest(raw),'native_truth_sha256':digest(truthpath.read_bytes()),'strict_archives_admitted':1,'native_comparisons':len(comparisons),'comparisons':comparisons,'live_translation_mm':[shift.x,shift.y,shift.z],'source_relations':len(doc.sketches[0].constraints),'complete_native_state_roundtrip':True,'complete_json_roundtrip':True,'read_only':doc.metadata['fusion.read_only'],'edited_archive_refused':True,'edit_refusal':refusal,'completed_features':0,'native_calls':0}
 (a.output/'StrictSemanticReport.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 pins={str(Path(m.__file__).resolve().relative_to(ROOT)):digest(Path(m.__file__).read_bytes())for m in list(sys.modules.values())if getattr(m,'__file__',None)and Path(m.__file__).resolve().is_relative_to(ROOT/'src')and Path(m.__file__).is_file()}
 (a.output/'SourcePins.json').write_text(json.dumps({'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'files':pins},indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:report[k]for k in ('strict_archives_admitted','native_comparisons','edited_archive_refused','completed_features')}))


if __name__=='__main__':main()
