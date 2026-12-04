import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import cos, dist, isclose, isfinite, pi, sin, sqrt
from pathlib import Path
import sys
import subprocess


def require(value, message):
    if not value:
        raise ValueError(message)


def near(actual, expected):
    if isinstance(actual, (list, tuple)):
        return len(actual) == len(expected) and all(near(a, b) for a, b in zip(actual, expected, strict=True))
    return type(actual) in (int, float) and isfinite(actual) and isclose(actual, expected, abs_tol=1e-6, rel_tol=1e-9)


def decode(history):
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.CoedgeNode import CoedgeNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ConeNode import ConeNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EdgeNode import EdgeNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.EllipseNode import EllipseNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LoopNode import LoopNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.LumpNode import LumpNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PointNode import PointNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ShellNode import ShellNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.StraightNode import StraightNode
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.VertexNode import VertexNode
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.CheckLineEdge import CheckLineEdge
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadVertexPoint import ReadVertexPoint
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef

    require(history.Stream.CurrentStateId == history.Stream.MaxStateId, "axial geometry requires the current terminal journal state")
    table = MakeLiveTable(history, history.Stream.CurrentStateId)
    roots = [ref for ref in table.LiveSlots if isinstance(table.Entities[ref], BodyNode)]
    require(len(roots) == 1, "bounded axial reader requires one live body")
    body = RequireLive(table, roots[0], BodyNode)
    require(body.TransformRef == -1, "placed axial body requires a separately qualified transform")
    lump = RequireLive(table, body.FirstLump, LumpNode)
    require(lump.NextLump == -1 and StableRef(table, lump.OwnerBody) == roots[0], "axial lump ownership differs")
    shell_ref = StableRef(table, lump.FirstShell)
    shell = RequireLive(table, shell_ref, ShellNode)
    require(shell.NextShell == -1 and StableRef(table, shell.OwnerLump) == StableRef(table, body.FirstLump), "axial shell ownership differs")
    faces, loops, uses, edge_uses, vertices = {}, set(), {}, defaultdict(list), set()
    unqualified_vertex_indices = set()

    def point(vertex_ref):
        value = RequireLive(table, vertex_ref, VertexNode)
        if value.EdgeIndex in (0, 1):
            return ReadVertexPoint(table, vertex_ref)
        owner = RequireLive(table, value.OwnerEdge, EdgeNode)
        require(value.EdgeIndex == 2 and StableRef(table, owner.StartVertex) == vertex_ref == StableRef(table, owner.EndVertex) and isinstance(table.Entities[StableRef(table, owner.CurveRef)], EllipseNode), "unqualified nonperiodic vertex owner index")
        unqualified_vertex_indices.add(value.EdgeIndex)
        return RequireLive(table, value.PointRef, PointNode).PositionCm

    extrema = []
    volume, first_x, first_y, first_z, area = 0.0, 0.0, 0.0, 0.0, 0.0
    current = shell.FirstFace
    while current != -1:
        face_ref = StableRef(table, current)
        require(face_ref not in faces, "cyclic face ownership")
        face = RequireLive(table, face_ref, FaceNode)
        require(StableRef(table, face.OwnerShell) == shell_ref and face.DoubleSided is False, "axial face ownership or sidedness differs")
        surface = table.Entities[StableRef(table, face.Surface)]
        require(isinstance(surface, (PlaneNode, ConeNode)), "unsupported axial surface")
        face_loops = []
        loop_ref = face.FirstLoop
        while loop_ref != -1:
            loop_ref = StableRef(table, loop_ref)
            require(loop_ref not in loops, "loop is cyclic or has multiple owners")
            loops.add(loop_ref)
            loop = RequireLive(table, loop_ref, LoopNode)
            require(StableRef(table, loop.OwnerFace) == face_ref, "loop face backlink differs")
            start = StableRef(table, loop.FirstCoedge)
            ring, seen = [], set()
            ref = start
            while ref not in seen:
                require(ref not in uses, "coedge has multiple loop owners")
                seen.add(ref)
                use = RequireLive(table, ref, CoedgeNode)
                require(StableRef(table, use.OwnerLoop) == loop_ref, "coedge loop backlink differs")
                following = RequireLive(table, use.NextCoedge, CoedgeNode)
                require(StableRef(table, following.PriorCoedge) == ref, "coedge ring is not reciprocal")
                edge_ref = StableRef(table, use.EdgeRef)
                edge = RequireLive(table, edge_ref, EdgeNode)
                curve = table.Entities[StableRef(table, edge.CurveRef)]
                require(isinstance(curve, (StraightNode, EllipseNode)), "unsupported axial edge carrier")
                begin, end = StableRef(table, edge.StartVertex), StableRef(table, edge.EndVertex)
                if use.Reversed:
                    begin, end = end, begin
                vertices.update((begin, end))
                points = [point(vertex) for vertex in (begin, end)]
                extrema.extend(points)
                item = {"coedge": ref, "edge": edge_ref, "start": begin, "end": end, "partner": StableRef(table, use.Partner), "points_cm": points, "curve": type(curve).__name__}
                if isinstance(curve, StraightNode):
                    CheckLineEdge(table, edge_ref)
                else:
                    require(near(curve.EllipseRatio, 1) and near(abs(curve.Normal[2]), 1) and near(curve.Normal[:2], (0, 0)) and near(curve.MajorAxisCm[2], 0), "circle is outside the Z-axial domain")
                    radius = sqrt(sum(value*value for value in curve.MajorAxisCm))
                    require(radius > 0 and near(abs(edge.EndParam-edge.StartParam), 2*pi) and begin == end, "axial edge must cover a full closed circle")
                    require(curve.LowerBound is None and curve.UpperBound is None, "bounded circle carrier is unqualified")
                    major = [value/radius for value in curve.MajorAxisCm]
                    minor = [-curve.Normal[2]*major[1], curve.Normal[2]*major[0], 0]
                    parameter = -edge.StartParam if edge.Reversed else edge.StartParam
                    evaluated = [curve.OriginCm[i] + radius*(cos(parameter)*major[i]+sin(parameter)*minor[i]) for i in range(3)]
                    require(near(evaluated, points[0]), "circle does not reach its declared vertex")
                    direction = (-1 if use.Reversed else 1)*(-1 if edge.Reversed else 1)*(1 if edge.EndParam > edge.StartParam else -1)
                    signed_area = direction*curve.Normal[2]*pi*radius*radius
                    item.update(center_cm=list(curve.OriginCm), radius_cm=radius, signed_xy_area_cm2=signed_area)
                    extrema.extend([[curve.OriginCm[0]-radius, curve.OriginCm[1]-radius, curve.OriginCm[2]], [curve.OriginCm[0]+radius, curve.OriginCm[1]+radius, curve.OriginCm[2]]])
                ring.append(item)
                uses[ref] = item
                edge_uses[edge_ref].append(item)
                ref = StableRef(table, use.NextCoedge)
            require(ref == start and all(item["end"] == ring[(i+1) % len(ring)]["start"] for i, item in enumerate(ring)), "loop does not close through shared vertices")
            circles = [item for item in ring if item["curve"] == "EllipseNode"]
            require(not circles or len(ring) == len(circles) == 1, "mixed or trimmed circular loop is unqualified")
            require(circles or len(ring) >= 3, "straight loop is not a polygon")
            face_loops.append({"loop": loop_ref, "uses": ring})
            loop_ref = loop.NextLoop
        require(face_loops, "axial face has no trimming loops")
        if isinstance(surface, PlaneNode):
            normal = [(-1 if face.Reversed else 1)*value for value in surface.Normal]
            require(near(sum(value*value for value in normal), 1), "plane normal is not unit length")
            require(all(near(sum((point[i]-surface.OriginCm[i])*normal[i] for i in range(3)), 0) for loop in face_loops for item in loop["uses"] for point in item["points_cm"]), "plane loop leaves its surface")
            if near(abs(normal[2]), 1):
                values = []
                for loop in face_loops:
                    ring = loop["uses"]
                    if ring[0]["curve"] == "EllipseNode":
                        item = ring[0]
                        require(near(item["center_cm"][2], surface.OriginCm[2]), "circle is outside cap plane")
                        a = item["signed_xy_area_cm2"]
                        mx, my = a*item["center_cm"][0], a*item["center_cm"][1]
                    else:
                        pairs = [(item["points_cm"][0], item["points_cm"][1]) for item in ring]
                        cross = [p[0]*q[1]-q[0]*p[1] for p, q in pairs]
                        a = sum(cross)/2
                        mx = sum((p[0]+q[0])*c for (p, q), c in zip(pairs, cross))/6
                        my = sum((p[1]+q[1])*c for (p, q), c in zip(pairs, cross))/6
                    values.append((a, mx, my))
                outer = max(values, key=lambda row: abs(row[0]))
                require(outer[0]*normal[2] > 0 and all(row is outer or row[0]*normal[2] < 0 for row in values), "cap loop orientation or hole winding differs")
                signed = sum(row[0] for row in values)
                require(signed*normal[2] > 0, "cap holes consume its outer region")
                z = surface.OriginCm[2]
                volume += z*signed
                first_x += z*sum(row[1] for row in values)
                first_y += z*sum(row[2] for row in values)
                first_z += z*z*signed/2
                area += abs(signed)
            else:
                require(near(normal[2], 0) and len(face_loops) == 1 and all(item["curve"] == "StraightNode" for item in face_loops[0]["uses"]), "nonaxial or curved planar side is unqualified")
                points = [item["points_cm"][0] for item in face_loops[0]["uses"]]
                cross = [sum(points[i][j]*points[(i+1)%len(points)][k]-points[i][k]*points[(i+1)%len(points)][j] for i in range(len(points))) for j, k in ((1, 2), (2, 0), (0, 1))]
                require(sum(cross[i]*normal[i] for i in range(3)) > 0, "planar side winding differs from outward normal")
                area += sqrt(sum(value*value for value in cross))/2
        else:
            require(near(surface.SineAngle, 0) and near(surface.CosineAngle, 1) and near(surface.EllipseRatio, 1) and near(abs(surface.AxisVector[2]), 1) and near(surface.AxisVector[:2], (0, 0)) and surface.Reversed is False, "noncylindrical or nonaxial cone is unqualified")
            require(len(face_loops) == 2 and all(len(loop["uses"]) == 1 and loop["uses"][0]["curve"] == "EllipseNode" for loop in face_loops), "cylinder requires both complete circular trim loops")
            radius = sqrt(sum(value*value for value in surface.MajorAxisCm))
            circles = sorted([loop["uses"][0] for loop in face_loops], key=lambda item: item["center_cm"][2])
            require(all(near(item["radius_cm"], radius) and near(item["center_cm"][:2], surface.OriginCm[:2]) for item in circles), "cylinder and trim circle geometry disagree")
            height = circles[1]["center_cm"][2]-circles[0]["center_cm"][2]
            require(height > 0 and near(circles[0]["signed_xy_area_cm2"], -circles[1]["signed_xy_area_cm2"]), "cylinder trim height or winding differs")
            require((circles[1]["signed_xy_area_cm2"] > 0) is face.Reversed, "cylinder side sense disagrees with trim winding")
            area += 2*pi*radius*height
        faces[face_ref] = {"surface": StableRef(table, face.Surface), "surface_type": type(surface).__name__, "reversed": face.Reversed, "loops": face_loops}
        current = face.NextFace
    for edge_ref, entries in edge_uses.items():
        require(len(entries) == 2, "solid edge does not have two coedge uses")
        a, b = entries
        require(a["start"] == b["end"] and a["end"] == b["start"] and a["partner"] == b["coedge"] and b["partner"] == a["coedge"], "solid partner coedges disagree")
        require(StableRef(table, RequireLive(table, edge_ref, EdgeNode).OwnerCoedge) in (a["coedge"], b["coedge"]), "edge owner is outside its uses")
    for cls, seen in [(FaceNode, set(faces)), (LoopNode, loops), (CoedgeNode, set(uses)), (EdgeNode, set(edge_uses)), (VertexNode, vertices)]:
        require(seen == {ref for ref in table.LiveSlots if isinstance(table.Entities[ref], cls)}, "current body topology census has unowned records: " + cls.__name__)
    euler = len(vertices)-len(edge_uses)+sum(2-len(value["loops"]) for value in faces.values())
    require(euler <= 2 and euler % 2 == 0 and isfinite(volume) and volume > 0, "closed axial topology or volume is invalid")
    return {"state_id": table.StateId, "body_count": 1, "volume_mm3": volume*1000, "surface_area_mm2": area*100, "center_mm": [value/volume*10 for value in (first_x, first_y, first_z)], "bounds_mm": [[min(point[i] for point in extrema)*10 for i in range(3)], [max(point[i] for point in extrema)*10 for i in range(3)]], "vertices": len(vertices), "edges": len(edge_uses), "faces": len(faces), "loops": len(loops), "euler_characteristic": euler, "genus": (2-euler)//2, "surface_counts": dict(Counter(value["surface_type"] for value in faces.values())), "topology": faces, "mass_cache_used": False, "unqualified_vertex_owner_indices": sorted(unqualified_vertex_indices)}


def main():
    parser = argparse.ArgumentParser(description="Decode current Z-axial circular topology and integrate its actual trimmed cap geometry")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--reader-root", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("InputScope.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    reader_root = args.reader_root.resolve() if args.reader_root else root
    require(not output.exists() and not output.is_relative_to(root), "choose unused external output")
    truth = json.loads(args.manifest.read_text())
    require(truth["schema"] == 1 and len(truth["inputs"]) == 7, "expected bounded seven-file axial corpus")
    manifest_hash = sha256(args.manifest.read_bytes()).hexdigest()
    tool_hash = sha256(Path(__file__).read_bytes()).hexdigest()
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    initial = {path.relative_to(reader_root).as_posix(): sha256(path.read_bytes()).hexdigest() for path in (reader_root / "src").rglob("*") if path.is_file() and path.suffix in (".py", ".json", ".xz")}
    sys.path.insert(0, str(reader_root / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
    results = []
    for case in truth["inputs"]:
        path = root / case["path"]
        require(not path.is_symlink() and path.resolve().is_relative_to(root / "re/CadCampaign20261204/FusionNative/Inputs"), "unexpected axial input")
        raw = path.read_bytes()
        require(len(raw) < 64*1024*1024 and sha256(raw).hexdigest() == case["sha256"], "axial input bytes differ")
        model = ReadDocument(raw)
        require(len(model.Bodies) == 1 and isinstance(model.Bodies[0].History, JournalModel), "axial corpus requires its typed native journal")
        result = decode(model.Bodies[0].History)
        observation = case["native_observation"]
        native_body = observation["native_final_bodies"][0]
        comparisons = {"body_count": observation["native_final_body_count"], "volume_mm3": observation["native_final_volume_mm3"], "surface_area_mm2": case["native_surface_area_mm2"], "center_mm": observation["native_final_center_mm"], "bounds_mm": observation["native_final_bounds_mm"], **{name: native_body[name] for name in ("vertices", "edges", "faces")}}
        require(all(near(result[name], value) for name, value in comparisons.items()), "decoded axial geometry differs from independent native measurements: " + path.name)
        require(result == decode(ReadDocument(raw).Bodies[0].History), "axial repeat decode differs")
        results.append({"path": case["path"], "sha256": case["sha256"], "decoded": result, "native_comparisons": comparisons, "confidence": "partial; exact bounded geometry without full feature/writer qualification"})
    used = {Path(module.__file__).resolve().relative_to(reader_root).as_posix() for module in list(sys.modules.values()) if getattr(module, "__file__", None) and Path(module.__file__).resolve().is_relative_to(reader_root / "src")}
    used.update(name for name in initial if name.endswith((".json", ".xz")) and name.startswith("src/convert/Formats/Fusion/"))
    pins = {name: initial[name] for name in sorted(used)}
    require(all((reader_root/name).is_file() and sha256((reader_root/name).read_bytes()).hexdigest() == value for name, value in pins.items()), "axial reader source or vocabulary changed")
    require(tool_hash == sha256(Path(__file__).read_bytes()).hexdigest() and manifest_hash == sha256(args.manifest.read_bytes()).hexdigest(), "axial tool or evidence manifest changed")
    require(revision == subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(), "source revision changed during axial decoding")
    report = {"schema": 1, "status": "axial_geometry_verified; feature_semantics_remain_unqualified", "source_revision": revision, "source_state": "working tree bytes are bound by reader_pins; revision is the base", "tool_sha256": tool_hash, "manifest_sha256": manifest_hash, "reader_pins": pins, "cases": results, "files": len(results), "native_comparisons": 8*len(results), "mass_cache_used": False, "native_calls": 0, "completed_features": 0}
    output.mkdir()
    (output / "AxialReport.json").write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("cases", "reader_pins")}))


if __name__ == "__main__":
    main()
