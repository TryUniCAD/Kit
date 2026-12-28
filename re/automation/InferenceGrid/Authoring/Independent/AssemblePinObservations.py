# SPDX-License-Identifier: MIT

from argparse import ArgumentParser
from contextlib import ExitStack, contextmanager, suppress
from ctypes import wintypes
from hashlib import sha256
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

from FrozenReadiness import IsDigest, PathKey, PinMap, Require
from NativeAcceptance.Records import ReadBytes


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
    Require(identity.st_size <= 256 * 1024 * 1024, f"input exceeds 256 MiB: {path}")
    return Stamp(identity)


def Stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_nlink


@contextmanager
def RetainInput(path, identity):
    # Keep one kernel handle per input without exhausting the CRT stream table.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    close = kernel.CloseHandle
    close.argtypes = [wintypes.HANDLE]
    close.restype = wintypes.BOOL
    # GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING and FILE_FLAG_OPEN_REPARSE_POINT.
    handle = create(str(path), 0x80000000, 1, None, 3, 0x00200000, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        Require(InputIdentity(path) == identity, f"input replaced before retention: {path}")
        yield
    finally:
        if not close(handle):
            CleanupWarning("CloseHandle", ctypes.WinError(ctypes.get_last_error()))


def VerifyFile(path, identity, expected):
    with path.open("rb", buffering=0) as stream:
        Require(Stamp(os.fstat(stream.fileno())) == identity, f"input replaced before hashing: {path}")
        remaining = identity[2]
        digest = sha256()
        while remaining:
            block = stream.read(min(remaining, 1024 * 1024))
            Require(block, f"input truncated during hashing: {path}")
            digest.update(block)
            remaining -= len(block)
        actual = digest.hexdigest()
        Require(Stamp(os.fstat(stream.fileno())) == identity, f"input changed during hashing: {path}")
    Require(actual == expected, f"SHA-256 differs: {path}")


# Verify the caller's independent pin over the same stable bytes that supply the pairs.
def ReadPinManifest(name, expected, handles):
    Require(IsDigest(expected), "invalid manifest SHA-256")
    path = LocalPath(name)
    identity = InputIdentity(path)
    handles.enter_context(RetainInput(path, identity))
    raw = ReadBytes(path, limit=16 * 1024 * 1024)
    Require(sha256(raw).hexdigest() == expected, "manifest SHA-256 differs")
    try:
        pairs = json.loads(raw.decode("utf-8"))
    except RecursionError as error:
        raise ValueError("pin manifest is too deeply nested") from error
    Require(isinstance(pairs, list) and pairs, "expected a nonempty pin manifest array")
    for pair in pairs:
        Require(isinstance(pair, list) and len(pair) == 2 and
                all(isinstance(value, str) for value in pair),
                "expected [PATH, SHA256] pairs in pin manifest")
    Require(InputIdentity(path) == identity, "manifest identity changed")
    return pairs, (path, identity)


# Stage complete JSON before exclusively publishing the final directory entry.
def Publish(path, observations, retained):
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
        for source, identity in retained:
            Require(InputIdentity(source) == identity, f"input replaced before publication: {source}")
        os.link(temporary, path)
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError as error:
                CleanupWarning("temporary file removal", error)


def CleanupWarning(operation, error):
    # A cleanup error must not change the result of the exclusive publication.
    with suppress(OSError, ValueError):
        print(f"warning: {operation} failed: {error}", file=sys.stderr)


# Publish only after every explicit input has passed readiness and byte checks.
def Assemble(pairs, output_name, manifest=None):
    with ExitStack() as handles:
        Collect(pairs, output_name, manifest, handles)


def Collect(pairs, output_name, manifest, handles):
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

    retained = []
    identities = set()
    for path, _ in inputs:
        identity = InputIdentity(path)
        Require(identity[:2] not in identities, f"duplicate observation file: {path}")
        handles.enter_context(RetainInput(path, identity))
        identities.add(identity[:2])
        retained.append((path, identity))

    for (path, identity), (_, expected) in zip(retained, inputs, strict=True):
        VerifyFile(path, identity, expected)

    if manifest is not None:
        retained.append(manifest)
    Publish(output, observations, retained)


# Provide a local command with nonzero exits for all input and publication refusals.
def Main():
    parser = ArgumentParser(allow_abbrev=False, description="Verify explicit files and assemble readiness pin observations.")
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--pin", action="append", nargs=2, metavar=("PATH", "SHA256"))
    inputs.add_argument("--pin-manifest", action="append", nargs=2, metavar=("PATH", "SHA256"),
                        help="read one independently pinned UTF-8 JSON array of [PATH, SHA256] pairs")
    parser.add_argument("--output", required=True, metavar="PATH")
    args = parser.parse_args()
    if sys.platform != "win32" or sys.version_info < (3, 14):
        parser.error("use Windows Python 3.14 or newer")
    try:
        with ExitStack() as handles:
            manifest = None
            pairs = args.pin
            if args.pin_manifest is not None:
                Require(len(args.pin_manifest) == 1, "supply exactly one --pin-manifest")
                pairs, manifest = ReadPinManifest(*args.pin_manifest[0], handles)
            Assemble(pairs, args.output, manifest)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(f"Published {len(pairs)} verified pin observation(s).")


if __name__ == "__main__":
    Main()
