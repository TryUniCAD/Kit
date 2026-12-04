import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile


def scrub(value, home):
    if isinstance(value, str):
        return value.replace(home, '<user-home>').replace(home.replace('\\', '/'), '<user-home>')
    if isinstance(value, list):
        return [scrub(item, home) for item in value]
    if isinstance(value, dict):
        return {scrub(key, home): scrub(item, home) for key, item in value.items()}
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    args = parser.parse_args()
    manifest = {'files': {}, 'path_scrubbing': 'home paths replaced; runtime references retain original digests; source and retained digests are recorded per member', 'vendor_software_included': False}
    with tarfile.open(args.target, 'w:xz') as bundle:
        for path in sorted(args.source.rglob('*')):
            if not path.is_file():
                continue
            assert path.suffix.lower() in {'.sldprt', '.json', '.jsonl', '.log'}, path
            raw = path.read_bytes()
            assert not raw.startswith(b'MZ'), path
            retained = raw
            if path.suffix.lower() == '.json':
                value = json.loads(raw)
                cleaned = scrub(value, str(Path.home()))
                if cleaned != value:
                    retained = (json.dumps(cleaned, indent=2) + '\n').encode()
            elif path.suffix.lower() in {'.log', '.jsonl'}:
                retained = raw.replace(str(Path.home()).encode(), b'<user-home>').replace(str(Path.home()).replace('\\', '\\\\').encode(), b'<user-home>')
            name = path.relative_to(args.source).as_posix()
            member = tarfile.TarInfo(name)
            member.size = len(retained)
            member.mtime = 0
            bundle.addfile(member, io.BytesIO(retained))
            manifest['files'][name] = {'original_sha256': hashlib.sha256(raw).hexdigest(), 'retained_sha256': hashlib.sha256(retained).hexdigest(), 'bytes': len(retained)}
    manifest['archive_sha256'] = hashlib.sha256(args.target.read_bytes()).hexdigest()
    args.target.with_name(args.target.name.removesuffix('.tar.xz') + 'Manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'archive': args.target.name, 'members': len(manifest['files'])}))


if __name__ == '__main__':
    main()
