from dataclasses import replace
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField as F


def ExtendContextMut(ctx):
 ctx.LayoutsValue=dict(ctx.LayoutsValue)|{
  'moThinSpec_c':(F('Node','f08'),F('Node','f10'),F('Scalar','f2c','i32'),F('Scalar','f30','f64'),F('Scalar','f38','f64'),F('Scalar','f28','i32'),F('Scalar','f40','i32'),F('Node','f48'),F('Scalar','f50','i32'),F('Scalar','f54','i32')),
  'moExtruThin_c':(F('Base','moExtrusion_c'),F('Node','f868','moThinSpec_c'),F('Array','f860','u16',BodyValue=(F('Scalar','f00','u32'),F('Scalar','f04','u32'),F('Scalar','f08','u32')),CountValue='n860')),
  'moThinOffsetSurfIdRep_c':ctx.LayoutsValue['moSimpleSurfIdRep_c'],
  'moThinClosingSurfIdRep_c':ctx.LayoutsValue['moEndFaceSurfIdRep_c'],
  'sgPntPntDist':(F('Base','sk.sgDim.FUN_4c5868d0'),F('Scalar','fa0','u16'),F('Branch','fa0',BodyValue=(F('Fail','unsupported distance transform'),),ModeValue='NotEquals'),F('Node','h1','sgPointHandle'),F('Node','h2','sgPointHandle'),F('Scalar','f180','u16'),F('Scalar','f184','u16'),F('Scalar','f1b8','u16'),F('Scalar','f1bc','u16'),F('Node','plane','sg3DPlaneHandle'),F('Embed','dir','mgVector_c.restore')),
  'moSkDimHandleValG2_c':ctx.LayoutsValue['moSkDimHandleRadial_c'],
  'ThreeDRadiusDim_c':ctx.LayoutsValue['ParallelPlaneDistanceDim_c']}
 ctx.LayoutsValue['sk.sgSketch.FUN_4c5a0f00']=tuple(replace(rule,BodyValue=(F('Node','d','sgValG2Dim'),)) if rule.NameValue=='val_g2' else rule for rule in ctx.LayoutsValue['sk.sgSketch.FUN_4c5a0f00'])
 ctx.SchemasValue=dict(ctx.SchemasValue)|{name:(1,) for name in ('moThinSpec_c','moExtruThin_c','moThinOffsetSurfIdRep_c','moThinClosingSurfIdRep_c','sgPntPntDist','moSkDimHandleValG2_c','ThreeDRadiusDim_c')}
 ctx.VirtualValue=dict(ctx.VirtualValue)|{('moExtruThin_c',slot):ctx.VirtualValue[('moExtrusion_c',slot)] for slot in (1000,1016,1208,1216)}
