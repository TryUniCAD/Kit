import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, reader, output = (
        args.root.resolve(),
        args.reader_root.resolve(),
        args.output.resolve(),
    )
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external check output")
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    guarded = custody["files"]
    if not all(digest(reader / name) == value for name, value in guarded.items()):
        raise ValueError("frozen candidate differs before checks")
    selected = sorted({**custody["production_overlays"], **custody["test_overlays"]})
    policies = {
        path.relative_to(root).as_posix(): digest(path)
        for path in (root / "tools/Steering").glob("*.py")
    }
    policies["pyproject.toml"] = digest(reader / "pyproject.toml")
    environment = dict(os.environ)
    environment["PYTHONPATH"] = os.pathsep.join(
        (str(reader / "src"), str(reader / "Cli"), str(reader))
    )
    compatibility = [
        "tests/Convert/Integration/Fusion/Scale",
        "tests/Convert/Api/ScaleNativeTests.py",
        "tests/Convert/Api/ApiFusionScaleTests.py",
        "tests/Convert/Formats/FusionCodec/Entities/ScaleSchemaTests.py",
        "tests/Convert/Formats/FusionScaleCacheTests.py",
        "tests/Convert/Api/MoveStrictProjectionTests.py",
        "tests/Convert/Api/MoveStrictSourceTests.py",
    ]
    commands = [
        (
            "hole_sdk_and_registry",
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "tests/Convert/Api/HoleIntentTests.py",
                "tests/Interchange/Document/DocumentTests.py",
            ],
        ),
        (
            "prior_scale_move_compatibility",
            [sys.executable, "-m", "pytest", "-q", *compatibility],
        ),
        ("black", [sys.executable, "-m", "black", "--check", *selected]),
        (
            "pyright",
            [
                sys.executable,
                "-m",
                "pyright",
                "--pythonpath",
                sys.executable,
                *selected,
            ],
        ),
        (
            "mypy_strict_targeted",
            [
                sys.executable,
                "-m",
                "mypy",
                "--follow-imports=silent",
                "--no-incremental",
                *selected,
            ],
        ),
        (
            "steering",
            [
                sys.executable,
                str(root / "tools/Steering/SteeringCompliance.py"),
                *selected,
            ],
        ),
    ]
    output.mkdir()
    rows = []
    for name, command in commands:
        start = time.monotonic()
        result = subprocess.run(
            command,
            cwd=reader,
            env=environment,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        transcript = result.stdout + result.stderr
        (output / (name + ".log")).write_text(transcript)
        rows.append(
            {
                "name": name,
                "command": command,
                "cwd": str(reader),
                "exit_code": result.returncode,
                "seconds": round(time.monotonic() - start, 3),
                "transcript_sha256": digest(output / (name + ".log")),
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        )
        print(
            json.dumps(
                {
                    "check": name,
                    "exit_code": result.returncode,
                    "seconds": rows[-1]["seconds"],
                }
            ),
            flush=True,
        )
    live_environment = dict(os.environ)
    live_environment["PYTHONPATH"] = os.pathsep.join(
        (str(root / "src"), str(root / "Cli"), str(root))
    )
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "tests/Convert/Integration/Fusion/Hole/HoleIntentCliTests.py",
    ]
    start = time.monotonic()
    result = subprocess.run(
        command,
        cwd=root,
        env=live_environment,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    (output / "live_offline_research_cli.log").write_text(result.stdout + result.stderr)
    rows.append(
        {
            "name": "live_offline_research_cli",
            "command": command,
            "cwd": str(root),
            "exit_code": result.returncode,
            "seconds": round(time.monotonic() - start, 3),
            "transcript_sha256": digest(output / "live_offline_research_cli.log"),
            "stdout": result.stdout,
            "stderr": result.stderr,
            "source_guard": "existing research reader hashes all actual live SDK files before and after each CLI invocation",
            "git_revision": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip(),
            "live_shared_peer_changes_present": True,
            "frozen_cli_has_no_fake_git_checkout": True,
        }
    )
    print(
        json.dumps(
            {
                "check": rows[-1]["name"],
                "exit_code": result.returncode,
                "seconds": rows[-1]["seconds"],
            }
        ),
        flush=True,
    )
    if (
        not all(digest(reader / name) == value for name, value in guarded.items())
        or (reader / "SourceCustody.json").read_bytes() != custody_raw
    ):
        raise ValueError("frozen source changed during checks")
    if not all(
        digest(root / name) == value
        for name, value in custody["live_candidate_paths"].items()
    ):
        raise ValueError("live approved overlays differ")
    if any(
        digest(root / name) != value
        for name, value in policies.items()
        if name.startswith("tools/")
    ):
        raise ValueError("policy source changed")
    report = {
        "schema": 1,
        "source_custody_sha256": hashlib.sha256(custody_raw).hexdigest(),
        "accepted_base_revision": custody["accepted_base_revision"],
        "production_overlays": custody["production_overlays"],
        "test_overlays": custody["test_overlays"],
        "shared_stage_isolation": custody["shared_stage_isolation"],
        "policy_sources": policies,
        "tool_sha256": digest(Path(__file__)),
        "checks": rows,
        "all_passed": all(row["exit_code"] == 0 for row in rows),
        "native_calls": 0,
        "completed_features": 0,
        "applicable_remote_pr_and_merge_queue_checks": "root owns; local checks do not substitute for queue acceptance",
    }
    (output / "ProcessChecks.json").write_text(
        json.dumps(report, sort_keys=True, indent=2) + "\n"
    )
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
