import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re" / "automation"), str(ROOT / "re"), str(ROOT / "src")]

from EncoderRoundTrip.Pipeline import APPLICATIONS, ROLES, run_round_trip
from EncoderRoundTrip.Receipts import attach_receipt


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Research-only deterministic native candidate generation and receipt attachment",
        allow_abbrev=False,
    )
    parser.add_argument("--root", type=Path, default=ROOT)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", allow_abbrev=False)
    run.add_argument("--application", choices=APPLICATIONS, required=True)
    run.add_argument("--source", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--depth-mm", type=float, required=True)
    run.add_argument("--native-locator-directory")
    batch = commands.add_parser("solidworks-batch", allow_abbrev=False)
    batch.add_argument("--source", type=Path, required=True)
    batch.add_argument("--output", type=Path, required=True)
    batch.add_argument("--template", type=Path, required=True)
    batch.add_argument("--depth-mm", type=float, action="append", required=True)
    batch.add_argument("--batch-size", type=int, help="trials per wave (up to 64)")
    batch.add_argument("--workers", type=int, help="maximum simultaneous working native instances (up to 32)")
    batch.add_argument("--files-per-builder", type=int)
    batch.add_argument("--files-per-editor", type=int)
    batch.add_argument("--files-per-reopen", type=int)
    batch.add_argument("--writer-workers", type=int)
    batch.add_argument("--comparison-workers", type=int)
    batch.add_argument(
        "--native-schedule", choices=("staggered", "phased"), default="phased",
        help="when to start fresh reopen groups after their own editors exit",
    )
    batch.add_argument(
        "--source-cache", choices=("on", "off"), default="on",
        help="reuse the pinned source decode within this resident reader session",
    )
    batch.add_argument(
        "--preparation-schedule", choices=("wave", "streamed"), default="wave",
        help="start native verification after the full wave or as individual trials become ready",
    )
    batch.add_argument(
        "--launch-offset", type=float, default=6.0, help="minimum seconds between native process starts"
    )
    batch.add_argument(
        "--no-standby", action="store_true", help="release the desktop between owned work sessions"
    )
    batch.add_argument("--attempts", type=int, default=2)
    attach = commands.add_parser("attach-receipt", allow_abbrev=False)
    attach.add_argument("--output", type=Path, required=True)
    attach.add_argument("--role", choices=ROLES, required=True)
    attach.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.root.resolve() != ROOT:
            raise ValueError("root must be this round-trip tool's SDK checkout")
        if args.command == "attach-receipt":
            result = attach_receipt(args.output, args.role, args.receipt)
        elif args.command == "solidworks-batch":
            from EncoderRoundTrip.DesktopBatch import run_batch

            result = run_batch(
                ROOT,
                args.source,
                args.output,
                args.depth_mm,
                args.template,
                args.batch_size,
                args.workers,
                args.attempts,
                args.launch_offset,
                not args.no_standby,
                args.files_per_builder,
                args.files_per_editor,
                args.files_per_reopen,
                args.writer_workers,
                args.comparison_workers,
                native_schedule=args.native_schedule,
                source_cache_mode=args.source_cache,
                preparation_schedule=args.preparation_schedule,
            )
        else:
            result = run_round_trip(
                ROOT,
                args.source,
                args.output,
                args.application,
                {"dimension": "depth", "value_mm": args.depth_mm},
                native_locator_directory=args.native_locator_directory,
            )
        print(json.dumps(result, sort_keys=True, allow_nan=False))
        return 3 if result["status"] in {"incomplete", "failed"} else 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(
            json.dumps({"error": str(error)[:2048], "error_type": type(error).__name__}, sort_keys=True),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
