import argparse
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from CaptureTools.Catalogue.SolidWorks.Reference.ReferenceCases import CheckManifest, ReferenceCases
from CaptureTools.Catalogue.SolidWorks.Reference.ReferenceExpect import ReferenceExpect
from CaptureTools.Catalogue.SolidWorks.Reference.ReferenceVerify import VerifyReference


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def source_pins(root):
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    paths = [root / 're/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs',
        root / 're/automation/CaptureTools/Catalogue/SolidWorks/ConfiguredCapture.cs',
        root / 're/automation/CaptureTools/Catalogue/SolidWorks/SolidOwner.cs',
        root / 're/automation/PairSpecs.json', root / 're/solidworks/examples/.SLDPRT/example.SLDPRT']
    for directory in ('re/automation/CaptureTools/Catalogue/SolidWorks/Programs', 're/automation/CaptureTools/Catalogue/SolidWorks/Reference'):
        paths.extend(path for path in (root / directory).rglob('*') if path.suffix in ('.py','.cs','.ps1') and path.is_file())
    pins = []
    for path in sorted(set(paths)):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError('source pins require regular files')
        raw = path.read_bytes()
        committed = subprocess.check_output(['git','show',revision + ':' + relative], cwd=root)
        if raw != committed:
            raise ValueError('source differs from committed revision: ' + relative)
        pins.append({'path':relative,'sha256':sha256(raw).hexdigest(),'size_bytes':len(raw)})
    return revision, pins


def main():
    parser = argparse.ArgumentParser(description='Prepare source-pinned reference captures or independently verify root-owned native evidence; never launches CAD')
    commands = parser.add_subparsers(dest='command', required=True)
    prepare = commands.add_parser('prepare')
    prepare.add_argument('--output', type=Path, required=True)
    prepare.add_argument('--recipe', action='append')
    prepare.add_argument('--case-index', type=int, choices=(0,1,2))
    prepare.add_argument('--split', choices=('discovery','holdout'), default='discovery')
    verify = commands.add_parser('verify')
    verify.add_argument('--output', type=Path, required=True)
    verify.add_argument('--frozen', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    root = Path(__file__).resolve().parents[6]
    if args.command == 'prepare':
        if output.exists() or output == root or output.is_relative_to(root):
            raise ValueError('reference preparation requires new output directory outside checkout')
        cases = ReferenceCases(args.recipe, args.split)
        if args.case_index is not None:
            if args.split == 'holdout' and args.case_index != 0:
                raise ValueError('holdout has only case index zero')
            cases = [case for case in cases if case['id'].endswith('-' + str(args.case_index))]
        manifest = CheckManifest({'schema_version':1,'cases':cases})
        revision, pins = source_pins(root)
        raw = encoded(manifest)
        frozen = {'schema_version':1,'source_revision':revision,'source_pins':pins,'manifest_sha256':sha256(raw).hexdigest(),
            'expectations':{case['id']:{'baseline':ReferenceExpect(case),'edited':ReferenceExpect(case,True)} for case in cases}}
        output.mkdir(parents=True)
        (output / 'ReferenceManifest.json').write_bytes(raw)
        (output / 'FrozenExpectations.json').write_bytes(encoded(frozen))
        (output / 'SourceReceipt.json').write_bytes(encoded({key: value for key, value in frozen.items() if key != 'expectations'}))
        print(json.dumps({'manifest':str(output / 'ReferenceManifest.json'),'frozen':str(output / 'FrozenExpectations.json'),
            'frozen_sha256':sha256(encoded(frozen)).hexdigest(),'source_revision':revision,'cases':len(cases),'native_executed':False}))
        return
    frozen = json.loads(args.frozen.read_text())
    revision, pins = source_pins(root)
    if revision != frozen.get('source_revision') or pins != frozen.get('source_pins'):
        raise ValueError('verifier source differs from frozen capture revision')
    result = VerifyReference(output, frozen)
    target = output / 'Verification.json'
    with target.open('xb') as stream:
        stream.write(encoded(result))
    print(json.dumps({'verification':str(target),'sha256':sha256(target.read_bytes()).hexdigest(),'cases':len(result['cases']),'native_capture_verified':True,'decode_qualified':False}))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
