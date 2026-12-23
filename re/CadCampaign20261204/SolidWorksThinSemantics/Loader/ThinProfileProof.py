from math import hypot,isclose
from convert.adapters.solidworks.Core.TypedResolved.BindAnnCentre import LocalPointSlot,ReadOriginComp,ReadPointValue


def ProfileProof(link,profile,features):
 sketch=profile.FieldsValue['pd_f80'];sf=sketch.FieldsValue;dims=sf['dims'];rows=sf['points']
 if sf['npoints']!=len(rows) or sf['nlines']!=1 or len(sf['lines'])!=1 or sf['narcs'] or sf['nsplines']:raise ValueError('Thin profile geometry roster differs')
 if tuple(dims[k] for k in ('ng2','nlog1','nlog2'))!=(1,1,1) or len(dims['val_g2'])!=1 or len(dims['log_g1'])!=1 or len(dims['log_g2'])!=1:raise ValueError('Thin profile driving rule roster differs')
 line=sf['lines'][0]['line'];slots=[line['fc8_s'],line['fcc_s']]
 if len(set(slots))!=2 or any(not 0<=i<len(rows) for i in slots):raise ValueError('Thin line endpoints are outside their profile')
 axis=dims['log_g1'][0]['d'];coinc=dims['log_g2'][0]['d'];length=dims['val_g2'][0]['d']
 if axis['f80'] not in (4,5) or axis['f68']!=0 or axis['f94']!=0 or axis['h1'].ClassValue.NameValue!='sgLineHandle' or LocalPointSlot(axis['h1'])!=0:raise ValueError('Thin axis relation is not active on the actual line')
 if any(coinc[k]!=v for k,v in [('f80',9),('f68',0),('f90',2),('f94',0)]):raise ValueError('Thin coincidence is not active')
 peer_slots=[LocalPointSlot(coinc[k]) for k in ('h1','h2')]
 if any(not 0<=i<len(rows) for i in peer_slots) or len(set(peer_slots))!=2:raise ValueError('Thin coincidence operands are invalid')
 peers=[i for i in peer_slots if rows[i]['point'].get('ext') is not None]
 if len(peers)!=1 or set(peer_slots)!={peers[0],slots[0]}:raise ValueError('Thin origin coincidence does not constrain the actual first endpoint')
 peer=rows[peers[0]]['point'];component=ReadOriginComp(link,peer);cf=component.FieldsValue;origin=features[cf['ff0']['f00']]
 if origin.ClassValue.NameValue!='moOriginProfileFeature_c':raise ValueError('Thin origin reference reaches another feature')
 origin_rows=origin.FieldsValue['pd_f80'].FieldsValue['points'];origin_slot=LocalPointSlot(cf['f0f8'])
 if not 0<=origin_slot<len(origin_rows) or origin_rows[origin_slot]['point'].get('ext') is not None:raise ValueError('Thin origin reference reaches an external or absent point')
 centre=ReadPointValue(origin_rows[origin_slot]['point'])
 if ReadPointValue(peer)!=centre or ReadPointValue(rows[slots[0]]['point'])!=centre:raise ValueError('Thin start point differs from its owned origin')
 lf=length.FieldsValue
 if length.ClassValue.NameValue!='sgPntPntDist' or any(lf[k]!=v for k,v in [('f80',1),('f68',0),('f90',2),('f94',0),('fa0',0)]):raise ValueError('Thin length dimension is not the active local distance')
 operands=[LocalPointSlot(lf[k]) for k in ('h1','h2')]
 if operands!=slots:raise ValueError('Thin length dimension selects another point pair')
 parameter=lf['f28']
 if parameter.ClassValue.NameValue!='moLengthParameter_c' or parameter.FieldsValue['f68']!=0 or parameter.FieldsValue['f58']<=0:raise ValueError('Thin profile length has no positive live parameter')
 a,b=[rows[i]['point']['pos'] for i in slots];actual=hypot(b['x']-a['x'],b['y']-a['y'])
 if not isclose(actual,parameter.FieldsValue['f58'],rel_tol=1e-9,abs_tol=1e-12) or (axis['f80']==4 and a['y']!=b['y']) or (axis['f80']==5 and a['x']!=b['x']):raise ValueError('Thin profile geometry contradicts its live constraints')
 return {'axis_type':axis['f80'],'axis_raw_line_slot':LocalPointSlot(axis['h1']),'coincidence_point_slots':peer_slots,'origin_native_feature_id':origin.FieldsValue['f08'],'origin_point_slot':origin_slot,'length_point_slots':operands,'length_metres':parameter.FieldsValue['f58'],'length_parameter_object':parameter.IndexValue,'length_parameter_span':[parameter.StartOffset,parameter.EndOffset],'length_dimension_object':length.IndexValue,'native_constraint_type_roster':[9,axis['f80'],1],'constraints_preserved_without_inference':True}
