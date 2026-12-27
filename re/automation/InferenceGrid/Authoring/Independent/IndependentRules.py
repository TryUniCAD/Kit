# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from argparse import ArgumentParser
from contextlib import closing
import json
from pathlib import Path
import sys

# direct execution preserves the existing research import boundary
KAuthoring = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(KAuthoring), str(KAuthoring.parents[1])]

# a separate gate can be deployed without changing capture or supervisor ownership
def Main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument("store", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    freeze = commands.add_parser("freeze", allow_abbrev=False)
    freeze.add_argument("config", type=Path)
    verify = commands.add_parser("verify", allow_abbrev=False)
    verify.add_argument("baseline")
    verify.add_argument("snapshot", type=Path)
    readiness = commands.add_parser("readiness", allow_abbrev=False)
    readiness.add_argument("baseline")
    readiness.add_argument("snapshot", type=Path)
    readiness.add_argument("--snapshot-sha256", required=True)
    readiness.add_argument("--immutable-copy", action="store_true", required=True,
                           help="attest that the store is a standalone copy with no writers")
    readiness.add_argument("--pin-observations", type=Path,
                           help="compare separately supplied path-to-SHA-256 metadata")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.store.is_dir() or args.output.exists() or args.output.is_symlink():
        parser.error("use an existing evidence store and an unused report path")
    if args.command == "readiness":
        from FrozenReadiness import IsDigest, Readiness

        if not IsDigest(args.baseline) or not IsDigest(args.snapshot_sha256):
            parser.error("provide lowercase SHA-256 pins for the baseline and snapshot")
        if args.output.resolve().is_relative_to(args.store.resolve()):
            parser.error("write the readiness report outside the input store")
        result = Readiness(args)
    else:
        from ExposureStore import ExposureStore
        from FreezeRules import FreezeRules
        from VerifyRules import VerifyRules

        with closing(ExposureStore(args.store.resolve() / "Exposure.sqlite3")) as store:
            result = (FreezeRules(args.config, store) if args.command == "freeze" else
                      VerifyRules(store, args.baseline, args.snapshot, args.store.resolve()))
    with args.output.open("x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")
    print(json.dumps(dict(status=result["status"], baseline=result["baseline"])))
    return 3 if result["status"] == "held" else 0


if __name__ == "__main__":
    sys.exit(Main())
