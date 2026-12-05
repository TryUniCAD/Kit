import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tarfile

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
if args.output.exists() or args.output.with_suffix('.tar.gz').exists():raise ValueError('unused source output required')
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=args.root,text=True).strip()
prior=json.loads((args.root/'re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/Production/Candidate5/ReaderPins.json').read_bytes())
new=list((args.root/'src/convert/adapters/solidworks/Core/Planes').glob('*.py'))+[args.root/p for p in ['src/interchange/Features/FeatureOffsetPlane.py','src/interchange/Features/OffsetPlaneValues.py','src/interchange/document/Validation/OffsetPlaneValidate.py','src/interchange/document/Validation/OffsetPlaneGraph.py']]
shared=[args.root/p for p in ['src/interchange/__init__.py','src/interchange/document/Validation/DocumentDefValidate.py','src/interchange/document/Validation/DocumentFeatureValidate.py','src/convert/adapters/solidworks/Core/Adapter.py','src/convert/adapters/freecad/Adapter.py']]
overlays={p.relative_to(args.root).as_posix() for p in new+shared}
accepted_src=set(subprocess.check_output(['git','ls-tree','-r','--name-only',head,'src'],cwd=args.root,text=True).splitlines())
files=set(prior['files'])|accepted_src|overlays
result={};live={}
for name in sorted(files):
 if name in overlays:
  raw=(args.root/name).read_bytes();live[name]=sha256(raw).hexdigest()
  if name=='src/interchange/__init__.py':
   text=subprocess.check_output(['git','show',head+':'+name],cwd=args.root,text=True)
   text=text.replace('from interchange.Features.FeatureThinExt import ThinExtrude','from interchange.Features.FeatureThinExt import ThinExtrude\nfrom interchange.Features.FeatureOffsetPlane import OffsetPlane').replace('    ThinExtrude,\n','    ThinExtrude,\n    OffsetPlane,\n',1)
   raw=text.encode()
 else:
  raw=subprocess.check_output(['git','show',head+':'+name],cwd=args.root)
 target=args.output/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);result[name]=sha256(raw).hexdigest()
pins={'schema_version':1,'git_head_at_snapshot':head,'files':result,'stage_overlays':sorted(overlays),'live_overlay_sha256':live,'registry_isolation':'accepted HEAD plus OffsetPlane registration only; live combined BoundHole registry left untouched'}
(args.output/'ReaderPins.json').write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
archive=args.output.with_suffix('.tar.gz')
with tarfile.open(archive,'w:gz') as package:
 for path in sorted(args.output.rglob('*')):
  if path.is_file():package.add(path,arcname=path.relative_to(args.output).as_posix())
print(json.dumps({'source_files':len(result),'base_revision':head,'overlays':len(overlays),'pins_sha256':sha256((args.output/'ReaderPins.json').read_bytes()).hexdigest(),'archive_sha256':sha256(archive.read_bytes()).hexdigest(),'archive_bytes':archive.stat().st_size},sort_keys=True))
