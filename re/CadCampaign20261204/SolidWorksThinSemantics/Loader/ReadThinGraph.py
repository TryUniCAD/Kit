from functools import partial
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
from convert.adapters.solidworks.Archive.Counts.ReadCount import ReadCount
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Archive.Reading.ReadGraphNode import ReadNodeMut
from convert.adapters.solidworks.Archive.Maps.ArchiveMaps import ArchiveMaps
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from ThinLayouts import ExtendContextMut


def ReadThinGraph(archive):
 header=ReadHeaderGraph(archive.require('Contents/Config-0-ModelHeader'),19000)
 cfg=ReadConfigMut(archive.require('Contents/Config-0'),19000,header);cmgr=ReadCmgrMut(archive.require('Contents/CMgr'),19000)
 for v in (cfg,cmgr):
  if not v.ReportValue['completed'] or v.ReportValue['missing_schemas'] or v.ReportValue['provisional_schemas']:raise ValueError('Inherited native graph is incomplete')
 context=MakeLinkContext(cfg,cmgr);ctx=MakeResolvedCtx(19000,cfg.MapValue,context,None,ReadSource=True);ExtendContextMut(ctx)
 cursor=BinaryReader(archive.require('Contents/Config-0-ResolvedFeatures'));base=cursor.ReadUnsigned(4)
 if base!=cfg.MapValue.CounterValue:raise ValueError('Inherited map differs')
 count,cursor.OffsetValue=ReadCount(cursor.BytesValue,cursor.OffsetValue);count=NormalizeCount(count,'');reader=GraphReader(cursor,ArchiveMaps(base,cfg.MapValue),partial(ReadBodyMut,ctx))
 roots=tuple(ReadNodeMut(reader) for _ in range(count));fields=ReadMbsMut(ctx,reader,FindModelRoot(cfg.MapValue))
 if cursor.GetRemaining():raise ValueError('Resolved graph has trailing bytes')
 ctx.UsageValue.IsComplete=True
 graph=ResolvedGraph(roots,fields,reader.MapValue.Snapshot(),base,19000,dict(context),GetBodyReport(ctx.UsageValue))
 return NativeLink(cfg,graph,'Contents/Config-0','Contents/Config-0-ResolvedFeatures',True)
