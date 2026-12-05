from pathlib import Path
import shutil, difflib, json, lzma
root=Path(__file__).resolve().parents[2]
overlay=Path('/private/tmp/KitMirrorOverlay20261205')
if not overlay.exists(): shutil.copytree(root/'src',overlay/'src',ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(root/'Cli', overlay/'Cli', dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
patches={
'src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py': [('from convert.adapters.Fusion.Native.Holes.ProjectHole import ProjectHole','from convert.adapters.Fusion.Native.Mirrors.ProjectMirror import ProjectMirror\nfrom convert.adapters.Fusion.Native.Holes.ProjectHole import ProjectHole'),('    if Graph.ByClass("DcMoveFeature"):', '    if Graph.ByClass("DcMirrorPattern"):\n        return ProjectMirror(Model, Source, Graph)\n    if Graph.ByClass("DcMoveFeature"):')],
'src/interchange/__init__.py': [('from interchange.Features.FeatureBoundScale import BoundScale', 'from interchange.Features.Mirrors.BoundMirror import BoundMirror\nfrom interchange.Features.FeatureBoundScale import BoundScale'),('    BoundScale,\n','    BoundScale,\n    BoundMirror,\n')],
'src/interchange/document/Validation/DocumentFeatureValidate.py': [('from interchange.document.Validation.Offsets.OffsetGraphErrs import OffsetGraphErrs','from interchange.Features.Mirrors.MirrorGraphErrs import MirrorGraphErrs\nfrom interchange.document.Validation.Offsets.OffsetGraphErrs import OffsetGraphErrs'),('        ErrorValues.extend(GetStepErrors(FeatureValue, FeatureOrders, IdentitySets))','        ErrorValues.extend(MirrorGraphErrs(FeatureValue, DocumentValue, Features, Parameters, Selections))\n        ErrorValues.extend(GetStepErrors(FeatureValue, FeatureOrders, IdentitySets))')],
'src/convert/Commands/GeneratorKinds.py': [('from interchange.Features.Offsets.FaceOffset import FaceOffset','from interchange.Features.Mirrors.BoundMirror import BoundMirror\nfrom interchange.Features.Offsets.FaceOffset import FaceOffset'),('    FaceOffset: FeatureKind.KOffset,','    FaceOffset: FeatureKind.KOffset,\n    BoundMirror: FeatureKind.KMirror,')],
'src/convert/adapters/registry/NativeFeatures.py': [('from interchange.Features.Offsets.FaceOffset import FaceOffset','from interchange.Features.Mirrors.BoundMirror import BoundMirror\nfrom interchange.Features.Offsets.FaceOffset import FaceOffset'),('    for StepValue in Document.feature_timeline:', '    for StepValue in Document.feature_timeline:\n        if isinstance(StepValue.definition, BoundMirror):\n            Findings.append(f"{Document.source.path}: mirror {StepValue.id} has no qualified writer")')],
'src/interchange/document/Models/FilterMetadata.py': [('from interchange.Features.Offsets.FaceOffset import FaceOffset','from interchange.Features.Mirrors.BoundMirror import BoundMirror\nfrom interchange.Features.Offsets.FaceOffset import FaceOffset'),('isinstance(Feature.definition, FaceOffset)','isinstance(Feature.definition, (FaceOffset, BoundMirror))')]
}
patches['src/interchange/document/Validation/BoundDefErrors.py'] = [
    ('from interchange.Features.FeatureBoundScale import BoundScale', 'from interchange.Features.Mirrors.BoundMirror import BoundMirror\nfrom interchange.Features.Mirrors.GetMirrorValues import GetMirrorValues\nfrom interchange.Features.FeatureBoundScale import BoundScale'),
    ('        elif isinstance(Definition, BoundScale):', '        elif isinstance(Definition, BoundMirror):\n            GetMirrorValues(StepValue, Definition, Parameters, Selections)\n        elif isinstance(Definition, BoundScale):')
]
patch=''

for name, changes in patches.items():
 before=(root/name).read_text();after=before
 for old,new in changes:
  assert old in after,(name,old)
  after=after.replace(old,new)
 dest=overlay/name;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(after)
 patch+=''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
for base in ('src/convert/adapters/Fusion/Native/Mirrors','src/interchange/Features/Mirrors'):
 shutil.copytree(root/base,overlay/base,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
(root/'re/CadMirrorStrict20261205/CentralBindings.patch.xz').write_bytes(lzma.compress(patch.encode()))
print(overlay)
