from functools import partial
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Format import KitResolvedStream
from convert.adapters.solidworks.Archive.Cmgr.ReadCmgrMut import ReadCmgrMut
from convert.adapters.solidworks.Archive.Config.MakeLinkContext import MakeLinkContext
from convert.adapters.solidworks.Archive.Config.ReadConfigMut import ReadConfigMut
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Resolved.MakeResolvedCtx import MakeResolvedCtx
from convert.adapters.solidworks.Archive.Resolved.ReadMbsMut import ReadMbsMut
from convert.adapters.solidworks.Archive.Resolved.FindModelRoot import FindModelRoot
from convert.adapters.solidworks.Archive.Resolved.ResolvedGraph import ResolvedGraph
from convert.adapters.solidworks.Archive.Bodies.ReadBodyMut import ReadBodyMut
from convert.adapters.solidworks.Archive.Bodies.BodyReport import GetBodyReport
from convert.adapters.solidworks.Archive.Bodies.NormalizeCount import NormalizeCount
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField as F
from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedAnchor import KAnchorContext,KRefWrapperTailFields
from convert.adapters.solidworks.Archive.Counts.ReadCount import ReadCount
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Reading.ReadGraphNode import ReadNodeMut
from convert.adapters.solidworks.Archive.Maps.ArchiveMaps import ArchiveMaps
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink


def ReadOffsetGraph(archive):
 if ContainerMo(archive.streams)!=19000 or archive.format_version!=4 or KitResolvedStream in archive.streams:raise ValueError('Offset research requires original MO19000 native container')
 header=ReadHeaderGraph(archive.require('Contents/Config-0-ModelHeader'),19000)
 cfg=ReadConfigMut(archive.require('Contents/Config-0'),19000,header);cmgr=ReadCmgrMut(archive.require('Contents/CMgr'),19000)
 for v in (cfg,cmgr):
  if not v.ReportValue['completed'] or v.ReportValue['missing_schemas'] or v.ReportValue['provisional_schemas']:raise ValueError('Inherited native graph is incomplete')
 context=MakeLinkContext(cfg,cmgr);ctx=MakeResolvedCtx(19000,cfg.MapValue,context,None,ReadSource=True)
 ctx.LayoutsValue=dict(ctx.LayoutsValue)|{
  'offset.PlaneRef_w':(*KAnchorContext,F('Branch','constraint_hinge',BodyValue=(F('Fail','unsupported plane hinge reference'),),ModeValue='Context'),F('Branch','pattern_datum',BodyValue=(F('Fail','unsupported plane pattern reference'),),ModeValue='Context'),F('Node','f58','moCompRefPlane_c'),*KRefWrapperTailFields,F('Scalar','fb0','f64'),F('Scalar','fb8','f64'),F('Scalar','fc0','f64'),F('Scalar','fc8','f64'),F('Embed','fd0','mgPoint_c.restore'),F('Embed','fe8','mgVector_c.restore'),F('Embed','f100','mgXform_c.restore'),F('Embed','f188','mgPoint_c.restore')),
  'moFaceRefPlnData_c':(F('Base','moRefPlnData_c.serializePlaneData'),F('Embed','f90','offset.PlaneRef_w'),F('Node','f98','moDisplayDim_c'),F('Scalar','fa0','i32'),F('Scalar','fa4','i32'),F('Present','has_fa8','i32',BodyValue=(F('Fail','unqualified nonempty plane-data wrapper'),)),F('Scalar','fb4','i32'))}
 ctx.SchemasValue=dict(ctx.SchemasValue)|{'moFaceRefPlnData_c':(1,)}
 cursor=BinaryReader(archive.require('Contents/Config-0-ResolvedFeatures'));base=cursor.ReadUnsigned(4)
 if base!=cfg.MapValue.CounterValue:raise ValueError('Inherited map differs')
 count,cursor.OffsetValue=ReadCount(cursor.BytesValue,cursor.OffsetValue);count=NormalizeCount(count,'');reader=GraphReader(cursor,ArchiveMaps(base,cfg.MapValue),partial(ReadBodyMut,ctx))
 roots=tuple(ReadNodeMut(reader) for _ in range(count));fields=ReadMbsMut(ctx,reader,FindModelRoot(cfg.MapValue))
 if cursor.GetRemaining():raise ValueError('Resolved graph has trailing bytes')
 ctx.UsageValue.IsComplete=True
 graph=ResolvedGraph(roots,fields,reader.MapValue.Snapshot(),base,19000,dict(context),GetBodyReport(ctx.UsageValue))
 return NativeLink(cfg,graph,'Contents/Config-0','Contents/Config-0-ResolvedFeatures',True)
