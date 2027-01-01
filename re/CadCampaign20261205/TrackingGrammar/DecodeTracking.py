import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


def decode(root, source):
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
    from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
    from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems

    raw = source.read_bytes()
    model = ReadDocument(raw)
    graph = BuildGraph(model)
    indexed, _ = ReadIndexed(raw)
    assert tuple(EmitDocSegment(s) for s in model.Segments) == indexed.Streams
    owners = []
    for node in graph.ByClass('APIEntityAttributeOwner'):
        if node.Fields['owningObjectType'] != 'adsk::fusion::BRepBody':
            continue
        tracked = graph.Resolve(node.Fields['owningObjectPath'])
        element = graph.Resolve(tracked.Fields['m_rTrackedElement'])
        recipe = graph.Resolve(element.Fields['m_rRecipe'])
        body = graph.ResolveId(recipe.Fields['m_entityId'])
        assert (tracked.ClassName, element.ClassName, recipe.ClassName, body.ClassName) == ('TrackedEntity', 'TrackedNsEntity', 'EntityRecipe', 'Body')
        attributes = []
        for ref in SeriesItems(node.Fields['attributes']):
            attribute = graph.Resolve(ref)
            assert graph.Resolve(attribute.Fields['owner']) == node
            attributes.append({'id': attribute.Identity, **{k: attribute.Fields[k] for k in ('group','name','value','isCopied')}})
        owners.append({'id': node.Identity, 'object_type': node.Fields['owningObjectType'], 'tracked_entity': tracked.Identity, 'tracked_element': element.Identity, 'recipe': recipe.Identity, 'body': body.Identity, 'body_persistent_id': body.Fields['persistentId'], 'attributes': attributes})
    assert owners
    return {'file': str(source.relative_to(root)), 'input_sha256': sha256(raw).hexdigest(), 'segments_reemit_exactly': True, 'graph_nodes': len(graph.Nodes), 'body_attribute_owners': owners}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root / 'src'))
    sources = root / 're/CadCampaign20261204/FusionAttributes/Corpus'
    names = ('08-body', '10-mixed-owners', '12-independent-unicode', '13-independent-repeated-key')
    rows = [decode(root, sources / (name + '.f3d')) for name in names]
    assert rows == [decode(root, sources / (name + '.f3d')) for name in names]
    files = {str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in (root/'src').rglob('*') if p.is_file() and p.suffix != '.pyc' and '__pycache__' not in p.parts}
    report = {'rows': rows, 'repeat_equal': True, 'source_files': files, 'native_calls': 0, 'model_calls': 0, 'completed_features': 0, 'strict_semantic_translation_qualified': False}
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'files':len(rows),'body_attribute_owners':sum(len(row['body_attribute_owners']) for row in rows),'source_files':len(files),'native_calls':0,'completed_features':0}))


if __name__ == '__main__':
    main()
