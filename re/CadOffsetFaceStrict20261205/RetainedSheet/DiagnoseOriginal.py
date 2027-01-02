import json, hashlib, dataclasses, subprocess, sys
from pathlib import Path
root = Path('/private/tmp/KitOffsetFaceStrict20261205')
sys.path[:0] = [str(root/'src'), str(root/'Cli')]
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import LinkedNodes, ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems, NumberValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveSnap
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.adapters.Fusion.Native.Offsets.SelectOffset import SelectOffset
from convert.adapters.Fusion.Native.Offsets.ReadOffsetGraph import ReadOffsetGraph
from convert.adapters.Fusion.Native.Offsets.CheckOffsetSnap import CheckOffsetOwn, CheckOffsetRing, CheckOffsetTags
from convert.adapters.Fusion.Native.Offsets.OffsetSnapSlots import OffsetSnapSlots
from convert.adapters.Fusion.Native.Offsets.CheckOffsetBrep import CheckOffsetBrep
from convert.adapters.Fusion.Native.Offsets.CheckOffsetMass import CheckOffsetMass
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import ProjectBody
from convert.adapters.Fusion.Native.Projection.ReadMaterial import ReadMaterial
from convert.adapters.Fusion.Native.Cuts.PrismRings import PrismRings
from convert.adapters.Fusion.Native.Cuts.CheckCutSolid import CheckCutSolid
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
from convert.Formats.Fusion.BrepCodec.Journal.Writing.MakeEntityNode import MakeEntityNode

def normalized(snapshot, rootref):
    pending = [rootref]
    mapped = {rootref:0}
    for ref in pending:
        assert 0 <= ref < len(snapshot.Entities)
        record = MakeEntityNode(snapshot.Entities[ref])
        for tag, value in record.Tokens:
            if tag != 12 or value == -1: continue
            assert type(value) is int
            if value not in mapped:
                mapped[value] = len(pending)
                pending.append(value)
    return tuple((MakeEntityNode(snapshot.Entities[ref]).Name, tuple((tag, mapped[value] if tag == 12 and value != -1 else value) for tag,value in MakeEntityNode(snapshot.Entities[ref]).Tokens)) for ref in pending), tuple(pending)

results = []
for name in ('OffsetFaceBaseline', 'OffsetFaceEditDistanceMm'):
    p = root/'re/CadCampaign20261204/FusionNative/Inputs'/f'{name}.f3d'
    raw = p.read_bytes()
    original = ReadDocument(raw)
    isolated = dataclasses.replace(original, Segments=tuple(dataclasses.replace(segment, BulkSlack=b'') for segment in original.Segments))
    graph = BuildGraph(original)
    context, feature = SelectOffset(graph)
    rectangle, shape = ReadMoveSketch(graph, context)
    attrs, _ = ReadMoveAttrs(graph)
    proof = ReadOffsetGraph(isolated, graph, context, feature, rectangle, attrs)
    snapshot = ReadMoveSnap(original)
    slots = tuple(range(len(snapshot.Entities)))
    table = LiveTable(proof.Table.StateId, snapshot.Entities, slots, slots, slots)
    face = RequireLive(table, 1, FaceNode)
    shell = RequireLive(table, face.OwnerShell, ShellNode)
    lump = RequireLive(table, shell.OwnerLump, LumpNode)
    roots = (lump.OwnerBody, *range(2,snapshot.Header.RootCount))
    closures = [OffsetSnapSlots(table, ref) for ref in roots]
    assert not any(a.intersection(b) for i,a in enumerate(closures) for b in closures[i+1:])
    assert set().union({0}, *closures) == set(slots)
    serializer = graph.OneClass('BRepSerializer')
    CheckOffsetOwn(graph, proof, serializer)
    generator = ResolveField(graph, serializer, 'topEntityPIDGenerator', 'PassiveIdGenerator')
    order = tuple(IntegerValue(x) for x in SeriesItems(generator.Fields['scanOrderIndex']))
    assert len(order) == len(roots) == len(SeriesItems(generator.Fields['addressOfTopEntities']))
    owners = {}
    for node in graph.ByClass('ETCachedTopology'):
        passive = IntegerValue(node.Fields['cachedEntityId'])
        owners[passive] = [{'id':owner.ObjectId,'class':owner.ClassName,'field':field} for owner in graph.Nodes.values() if owner.SegmentId == 0 for field in ('caches','toolbodyCaches') if field in owner.Fields and node in LinkedNodes(graph, owner, field)]
    owners[IntegerValue(context.Sketch.Fields['bodyId'])] = [{'id':context.Sketch.ObjectId,'class':context.Sketch.ClassName,'field':'bodyId'}]
    depth = NumberValue(context.Along.Fields['value'])*10
    rings = PrismRings(tuple(line.start for line in shape.Lines),0.0,depth)
    CheckCutSolid(table, roots[1], rings)
    CheckOffsetTags(table, proof, roots[1])
    for role, ref in enumerate(roots[:4]):
        if role != 1: CheckOffsetRing(table, proof, ref, role, rings)
    material = ReadMaterial(graph, context, isolated)
    geometry, body = ProjectBody(context, shape, material.id, DepthSpan=(0.0, depth+proof.Distance))
    ordinal = CheckOffsetBrep(proof, shape, geometry)
    CheckOffsetMass(proof, shape)
    current, current_refs = normalized(snapshot, 4)
    extra = None
    if len(roots) == 5:
        retained, retained_refs = normalized(snapshot,5)
        assert current == retained
        assert set(current_refs) == closures[3] and set(retained_refs) == closures[4]
        extra = {'root':5,'passive_id':order[4],'current_sketch_root':4,'current_passive_id':order[3],'complete_normalized_graph_equal':True,'record_count':len(retained),'normalized_sha256':hashlib.sha256(repr(retained).encode()).hexdigest()}
    results.append({'input':name,'sha256':hashlib.sha256(raw).hexdigest(),'production_admission':False if any(s.BulkSlack for s in original.Segments) else 'baseline already admitted','research_only_unproven_assumption':{'BulkSlack lengths discarded in memory':[len(s.BulkSlack) for s in original.Segments]},'header':dataclasses.asdict(snapshot.Header),'entities':len(snapshot.Entities),'passive_order':order,'physical_root_closures':[{'root':ref,'passive_id':order[i],'records':len(closures[i]),'slots':sorted(closures[i]),'owners':owners.get(order[i],[])} for i,ref in enumerate(roots)],'all_records_consumed':True,'disjoint_roles':True,'current_geometry_and_mass_checks_pass':True,'current_body_volume_mm3':body.topology.volume,'distance_mm':proof.Distance,'start_history_state':proof.Table.StateId,'end_history_state':proof.History.Stream.CurrentStateId,'asm_body_ordinal':ordinal,'retained_duplicate':extra})
report={'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'purpose':'Read-only research diagnosis; production ACT tail admission remains refused; no emitted accepted document and no guard modification','results':results,'native_calls':0,'completed_features':0}
Path('/private/tmp/OffsetRetainedRoleDiagnostic20261205.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
