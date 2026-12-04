import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src")]


def automatic_arguments(arguments):
    defaults = {
        "--workers": "6", "--builder-workers": "1", "--batch-size": "24",
        "--files-per-builder": "12", "--files-per-editor": "16", "--files-per-reopen": "24",
        "--writer-workers": "24", "--comparison-workers": "32", "--launch-offset": "1",
        "--attempts": "3", "--native-schedule": "phased",
        "--preparation-schedule": "streamed", "--source-cache": "on",
    }
    supplied = {value.split("=", 1)[0] for value in arguments}
    result = list(arguments)
    for option, value in defaults.items():
        if option not in supplied:
            result.extend((option, value))
    if "--record-recovery" not in supplied and "--retry-from" not in supplied:
        result.append("--record-recovery")
    return result


def invoke(root, arguments):
    from EncoderRoundTrip.Command import main as command
    return command(["--root", str(root), "solidworks-batch", *automatic_arguments(arguments)])


def revision(root):
    return subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()


def main(argv=None):
    parser = argparse.ArgumentParser(description="SOLIDWORKS reader/writer batches with automatic native scheduling", allow_abbrev=False)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--programme", action="store_true", help="advance catalogue pending cases in automatic hour-sized chunks")
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--chunk-seconds", type=int, default=3600)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pause", action="store_true")
    mode.add_argument("--stop", action="store_true")
    mode.add_argument("--resume", action="store_true")
    options, arguments = parser.parse_known_args(argv)
    try:
        root = options.root.resolve(strict=True)
        if root != ROOT:
            raise ValueError("root must identify this programme checkout")
        if options.programme or options.resume or options.pause or options.stop:
            if options.directory is None or not 1 <= options.chunk_seconds <= 86400:
                raise ValueError("a programme requires --directory and a 1-86400 second chunk target")
            from EncoderRoundTrip.CatalogueProgramme import main as catalogue_programme
            result = catalogue_programme(root, options.directory, options.chunk_seconds, arguments,
                                         options.resume, options.pause, options.stop)
            print(json.dumps(result, sort_keys=True))
            return 1 if result["status"] == "failed" else 2 if result["status"] == "blocked" else 0
        return invoke(root, arguments)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
