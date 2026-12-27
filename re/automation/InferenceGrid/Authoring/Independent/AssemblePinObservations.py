# SPDX-License-Identifier: MIT

from argparse import ArgumentParser
import ctypes
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[5]
# Mirror the IndependentRules direct-execution import boundary.
AUTOMATION = SOURCE / "re" / "automation"
# Resolve the same readiness module that consumes the published object.
AUTHORING = AUTOMATION / "InferenceGrid" / "Authoring"
sys.dont_write_bytecode = True
sys.path[:0] = [str(AUTHORING / "Independent"), str(AUTHORING), str(AUTOMATION)]

from FrozenReadiness import PathKey, PinMap, Require
from NativeAcceptance.Records import FileHash


# Check the Windows spelling before any filesystem operation can normalize it.
def LocalPath(name):
    key = PathKey(name)
    Require(isinstance(key, PureWindowsPath) and re.fullmatch(r"[A-Za-z]:", key.drive),
            "supply an absolute local Windows drive path")
    components = name.replace("\\", "/")[3:].split("/")
    Require(all(part and part not in (".", "..") and not os.path.isreserved(part)
                for part in components), "invalid Windows path component")
    return Path(key)


# Check ancestors in order before a redirected parent could be traversed.
def CheckParent(path):
    drive_type = ctypes.windll.kernel32.GetDriveTypeW(path.anchor)
    Require(drive_type == 3, "use a local fixed drive")
    for parent in reversed(path.parents):
        identity = parent.lstat()
        Require(stat.S_ISDIR(identity.st_mode)
                and not identity.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f"expected a real directory without redirects: {parent}")


# Reject filesystem aliases before hashing, including linked input files.
def InputIdentity(path):
    CheckParent(path)
    identity = path.lstat()
    Require(stat.S_ISREG(identity.st_mode) and identity.st_nlink == 1
            and not identity.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            f"expected a standalone regular file: {path}")
    Require(path.resolve(strict=True) == path, f"expected a canonical path: {path}")
    return identity.st_dev, identity.st_ino


# Stage complete JSON before exclusively publishing the final directory entry.
def Publish(path, observations):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         prefix=".pin-observations-", dir=path.parent,
                                         delete=False) as target:
            temporary = Path(target.name)
            json.dump(observations, target, indent=2, sort_keys=True, allow_nan=False)
            target.write("\n")
            target.flush()
            os.fsync(target.fileno())
        os.link(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


# Publish only after every explicit input has passed readiness and byte checks.
def Assemble(pairs, output_name):
    observations = dict(pairs)
    Require(len(observations) == len(pairs), "duplicate observation path")
    PinMap(observations)
    inputs = [(LocalPath(name), expected) for name, expected in pairs]

    output = LocalPath(output_name)
    CheckParent(output)
    output = output.parent.resolve(strict=True) / output.name
    Require(not output.is_relative_to(SOURCE.resolve(strict=True)),
            "write outside the read-only source checkout")
    Require(output.suffix.lower() == ".json", "use a JSON destination")
    Require(not output.exists(follow_symlinks=False), "output already exists")

    identities = set()
    for path, _ in inputs:
        identity = InputIdentity(path)
        Require(identity not in identities, f"duplicate observation file: {path}")
        identities.add(identity)

    for path, expected in inputs:
        Require(FileHash(path) == expected, f"SHA-256 differs: {path}")

    Publish(output, observations)


# Provide a local command with nonzero exits for all input and publication refusals.
def Main():
    parser = ArgumentParser(allow_abbrev=False, description="Verify explicit files and assemble readiness pin observations.")
    parser.add_argument("--pin", action="append", nargs=2, required=True, metavar=("PATH", "SHA256"))
    parser.add_argument("--output", required=True, metavar="PATH")
    args = parser.parse_args()
    if sys.platform != "win32" or sys.version_info < (3, 14):
        parser.error("use Windows Python 3.14 or newer")
    try:
        Assemble(args.pin, args.output)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(f"Published {len(args.pin)} verified pin observation(s).")


if __name__ == "__main__":
    Main()
