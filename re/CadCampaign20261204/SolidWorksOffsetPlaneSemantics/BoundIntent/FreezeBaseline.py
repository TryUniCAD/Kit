import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tarfile

parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--source',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
if args.output.exists() or args.output.with_suffix('.tar.gz').exists():raise ValueError('unused baseline output required')
pins=json.loads((args.source/'ReaderPins.json').read_bytes());head=pins['git_head_at_snapshot'];files={}
for name,expected in pins['files'].items():
 raw=(args.source/name).read_bytes()
 if sha256(raw).hexdigest()!=expected:raise ValueError('Frozen source differs')
 if name in pins['stage_overlays']:
  obj=subprocess.run(['git','show',head+':'+name],cwd=args.root,capture_output=True)
  if obj.returncode:continue
  raw=obj.stdout
 target=args.output/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);files[name]=sha256(raw).hexdigest()
manifest={'schema_version':1,'git_head_at_snapshot':head,'files':files,'stage_overlays':[]}
(args.output/'ReaderPins.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
archive=args.output.with_suffix('.tar.gz')
with tarfile.open(archive,'w:gz') as package:
 for path in sorted(args.output.rglob('*')):
  if path.is_file():package.add(path,arcname=path.relative_to(args.output).as_posix())
print(json.dumps({'source_files':len(files),'base_revision':head,'pins_sha256':sha256((args.output/'ReaderPins.json').read_bytes()).hexdigest(),'archive_sha256':sha256(archive.read_bytes()).hexdigest(),'archive_bytes':archive.stat().st_size},sort_keys=True))
