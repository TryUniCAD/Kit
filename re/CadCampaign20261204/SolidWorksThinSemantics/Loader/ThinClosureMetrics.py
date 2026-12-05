from dataclasses import fields,is_dataclass
from hashlib import sha256
import json
from math import hypot,isfinite
from convert.Geometry.Extrude.Polygon.PolygonExtrude import BuildPrism
from convert.Geometry.Parasolid import DecodeBrepModel,DecodePartData,NativeId
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Partition.ReadActiveNodes import ReadActiveNodes
from convert.adapters.solidworks.Archive.Partition.CheckXmtGraph import CheckXmtGraph
from convert.adapters.solidworks.Archive.Partition.CheckXmtAttrs import CheckXmtAttrs
from convert.adapters.solidworks.Archive.Partition.ReadHistMarks import ReadHistMarks
from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass,ReadMassRings
from convert.adapters.solidworks.Core.Partition.PartTopology import LinearPartBox
from convert.adapters.solidworks.Core.TypedResolved.Geometry.CheckSavedPrism import IsSameRing
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ReadPrismFrame import ReadPrismFrame
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadSavedBlindBody import ReadWorldBody
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadBodyAttrs import ReadBodyAttrs
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadBodyScalar import ReadBodyScalar
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.CheckBodyTags import CheckBodyTags
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadMgrAtom import ReadMgrAtom
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadOutputAtom import ReadOutputAtom
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadBodyFaces import ReadBodyFaces
from convert.adapters.solidworks.Core.TypedResolved.ReadDepthOwner import ReadDepthOwner
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from ThinProfileProof import ProfileProof
from interchange.Features.DistanceSpan import GetDistSpan
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.VectorSpace import SpaceVector


def reference(value):
 if isinstance(value,ArchiveNode):return {'class':value.ClassValue.NameValue,'object':value.IndexValue}
 if isinstance(value,dict):return {k:reference(v) for k,v in sorted(value.items())}
 if isinstance(value,(tuple,list)):return [reference(v) for v in value]
 if isinstance(value,bytes):return {'bytes':len(value),'sha256':sha256(value).hexdigest()}
 if is_dataclass(value):return {f.name:reference(getattr(value,f.name)) for f in fields(value)}
 if type(value) is float and not isfinite(value):return str(value)
 return value


def graph_digest(link):
 entries=[]
 for e in link.ResolvedValue.MapValue.EntriesValue:
  n=e.EntryValue
  entries.append({'value':reference(n),'fields':reference(n.FieldsValue) if isinstance(n,ArchiveNode) else None,'start':getattr(n,'StartOffset',None),'end':getattr(n,'EndOffset',None)})
 return sha256(json.dumps(entries,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def vec(value):return [value.x,value.y,value.z]


def driver(display,active=True):
 if display.ClassValue.NameValue!='moDisplayDistanceDim_c':raise ValueError('Wall driver has another display class')
 handles=display.FieldsValue['f850']
 if len(handles)!=1:raise ValueError('Wall display has ambiguous handles')
 handle=handles[0]['o']
 if handle.ClassValue.NameValue!='moFeatureDimHandle_c' or handle.FieldsValue.get('fe8') is not None or handle.FieldsValue.get('f100') is not None:raise ValueError('Wall driver is not local')
 dimension=handle.FieldsValue['ff0'];parameter=dimension.FieldsValue['f28']
 if dimension.ClassValue.NameValue!='ParallelPlaneDistanceDim_c' or parameter.ClassValue.NameValue!='moLengthParameter_c' or parameter.FieldsValue['f68']!=0:raise ValueError('Wall live scalar owner differs')
 value=parameter.FieldsValue['f58']
 if not isfinite(value) or value<0 or not isfinite(display.FieldsValue['fad0']) or (active and display.FieldsValue['fad0']!=value):raise ValueError('Wall cache differs from live scalar: '+str((ReadNativeName(parameter),value,display.FieldsValue['fad0'])))
 return {'parameter_name':ReadNativeName(parameter),'metres':value,'cached_metres':display.FieldsValue['fad0'],'probe_requires_cache_equality':active,'cache_agrees_live_parameter':display.FieldsValue['fad0']==value,'display':reference(display),'handle':reference(handle),'dimension':reference(dimension),'parameter':reference(parameter),'parameter_start':parameter.StartOffset,'parameter_end':parameter.EndOffset,'dimension_native_id':dimension.FieldsValue['f50']}


def measure_thin(archive,link):
 roots=link.ResolvedValue.RootsValue;bosses=[n for n in roots if n is not None and n.ClassValue.NameValue=='moExtruThin_c']
 if len(bosses)!=1:raise ValueError('Thin owner is ambiguous')
 boss=bosses[0];parents=ReadParents(boss);profiles=[v for v in parents if v.ClassValue.NameValue=='moProfileFeature_c']
 if len(profiles)!=1 or profiles[0] not in roots:raise ValueError('Thin profile does not alias actual root')
 profile=profiles[0];sketch=profile.FieldsValue['pd_f80'];thin=boss.FieldsValue['f868'];end=boss.FieldsValue['f818'];ef=end.FieldsValue
 if thin.ClassValue.NameValue!='moThinSpec_c' or sketch.ClassValue.NameValue!='sgSketch':raise ValueError('Thin or profile class differs')
 if any(ef[k]!=v for k,v in [('f08',1),('f88',0),('f0c',0),('f10',0)]) or ef['f8c'] not in (0,1) or ef['f140'].FieldsValue['t']!=0:raise ValueError('Thin axial extent is unsupported')
 depth=ReadDepthOwner(link,ef['f18']);wall=driver(thin.FieldsValue['f08']);second=driver(thin.FieldsValue['f10'],active=False)
 if depth.Parameter.IndexValue==wall['parameter']['object'] or wall['dimension']==second['dimension']:raise ValueError('Wall and depth controls alias')
 tf=thin.FieldsValue;mode=tf['f28']
 if mode not in (0,1,2) or wall['metres']<=0 :raise ValueError('Thin wall domain is unsupported')
 if any(tf[k]!=v for k,v in [('f2c',0),('f50',0)]) or boss.FieldsValue['n860']!=0:raise ValueError('Thin ancillary mode differs from measured domain')
 atom=ReadMgrAtom(link)
 if ReadOutputAtom(boss) is not atom:raise ValueError('Thin output is a different configured atom')
 feature_id=boss.FieldsValue['f08'];partname=link.ConfigName+'-Partition';payloads=DecodePartData(archive.require(partname),partname)
 if tuple(v.kind for v in payloads)!=('partition','deltas'):raise ValueError('Thin body history envelope differs')
 nodes=ReadActiveNodes(payloads[0].data);CheckXmtGraph(nodes);marks=ReadHistMarks(payloads[1].data,nodes);body=ReadWorldBody(nodes);CheckXmtAttrs(nodes,body);attrs=ReadBodyAttrs(nodes,body);CheckBodyTags(atom,feature_id,nodes,attrs)
 faces=ReadBodyFaces(nodes,body,6)
 if set(faces)!={v.IndexValue for v in nodes.values() if v.KindValue==14}:raise ValueError('Thin body does not own every face')
 saved=DecodeBrepModel(payloads[0].data)
 if saved is None or {v.id for v in saved.faces}!={NativeId('face',i+1) for i in faces}:raise ValueError('Thin source face roster differs')
 features={n.FieldsValue['f08']:n for n in roots if n is not None and type(n.FieldsValue.get('f08')) is int and n.FieldsValue['f08']>0}
 frame=ReadPrismFrame(profile,link.ConfigValue.RootValue,features,FrontOnly=False)
 profile_proof=ProfileProof(link,profile,features)
 sf=sketch.FieldsValue
 if sf['nlines']!=1 or sf['npoints']!=3 or sf['narcs'] or sf['nsplines']:raise ValueError('Thin profile is not one straight segment')
 line=sf['lines'][0]['line'];indices=(line['fc8_s'],line['fcc_s'])
 if any(not 0<=i<len(sf['points']) for i in indices) or indices[0]==indices[1]:raise ValueError('Thin endpoint slots are invalid')
 points=[sf['points'][i]['point']['pos'] for i in indices];a,b=tuple((p['x']*1000,p['y']*1000) for p in points);dx,dy=b[0]-a[0],b[1]-a[1];length=hypot(dx,dy)
 if length<=0:raise ValueError('Thin seed has zero length')
 normal=(-dy/length,dx/length);width=wall['metres']*1000;side=(0,width) if mode==1 else (-width,0) if mode==0 else (-width/2,width/2)
 corners=tuple((p[0]+normal[0]*t,p[1]+normal[1]*t) for p,t in [(a,side[0]),(b,side[0]),(b,side[1]),(a,side[1])]);ring=tuple(LineGeometry(SpaceVector(*corners[i],0),SpaceVector(*corners[(i+1)%4],0)) for i in range(4))
 depth_mm=depth.DepthValue.value_mm
 lower,upper=GetDistSpan(-depth_mm if ef['f8c'] else depth_mm,None,0,'one_sided');derived,volume,area,box=BuildPrism('thin-research-body',frame,ring,lower,upper)
 if derived.validate(frozenset({'thin-research-body'})):raise ValueError('Rebuilt thin wall is invalid')
 mass=ReadPartMass(derived,box)
 if mass is None:raise ValueError('Rebuilt thin wall lacks exact moments')
 actual_rings=ReadMassRings(saved);expected_rings=ReadMassRings(derived);matches=[[i for i,v in enumerate(expected_rings) if IsSameRing(actual,v)] for actual in actual_rings]
 if len(matches)!=6 or any(len(v)!=1 for v in matches) or len({v[0] for v in matches})!=6:raise ValueError('Thin intent face rings differ from actual body')
 return {'feature':reference(boss),'native_feature_id':feature_id,'profile':reference(profile),'profile_native_id':profile.FieldsValue['f08'],'profile_name':ReadNativeName(profile),'profile_span':[profile.StartOffset,profile.EndOffset],'sketch':reference(sketch),'sketch_span':[sketch.StartOffset,sketch.EndOffset],'sketch_state_words':{k:sf[k] for k in ('f12c','f128','f130','f134')},'thin':reference(thin),'thin_span':[thin.StartOffset,thin.EndOffset],'depth':{'parameter_name':depth.DepthValue.name,'metres':depth.Parameter.FieldsValue['f58'],'parameter':reference(depth.Parameter),'display':reference(depth.DisplayValue)},'first_thickness':wall,'second_thickness':second,'thin_mode':mode,'native_reverse':bool(ef['f8c']),'end_conditions':[ef['f0c'],ef['f10']],'single_end':ef['f08'],'start_type':ef['f140'].FieldsValue['t'],'raw_ancillary_fields':{k:tf[k] for k in ('f2c','f30','f38','f40','f50','f54')},'configured_atom':reference(atom),'atom_span':[atom.StartOffset,atom.EndOffset],'atom_fields':{k:atom.FieldsValue[k] for k in ('f140','f12c','f130','f180','f1b0')},'kernel_body':body.IndexValue,'kernel_tracking':{n:ReadBodyScalar(nodes,attrs,n,0 if n=='BODY_MATCH' else 1) for n in ('BODY_MATCH','ATOM_ID_2001','LAST_BODY_MODIFYING_FEATURE_ID')},'body_face_ids':list(faces),'source_owner_checks':True,'raw_profile_line':{k:line[k] for k in ('f08','f0c','f54','fc8_s','fcc_s')},'support_frame':{k:vec(getattr(frame,k)) for k in ('origin','x_axis','y_axis','z_axis')},'profile_constraint_proof':profile_proof,'profile_length_mm':length,'axial_interval_mm':[lower,upper],'wall_interval_mm':list(side),'derived_geometry':{'volume_mm3':volume,'integrated_volume_mm3':mass.Volume,'center_of_mass_mm':list(mass.Centroid),'bounds_mm':vec(box.minimum)+vec(box.maximum),'surface_area_mm2':area,'all_directed_face_rings_match':True,'face_count':len(derived.faces),'edge_count':len(derived.edges),'vertex_count':len(derived.vertices)},'fully_decoded_feature':False,'native_output_acceptance':'not_established'}
