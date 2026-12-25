from __future__ import annotations

import hashlib as HashTools
import json as JsonTools
from pathlib import Path as FilePath

from tools.Policy.ReadVendor import KManifestHash, KVendorPrefix, ReadVendor
from tools.Policy.RunGitCommand import RunGitCommand


# steering skips only upstream bytes that match the verified index and manifest
def WorkingVendor(RootPath: FilePath) -> frozenset[FilePath]:
    PathsInfo = ReadVendor(RootPath, None)
    if not PathsInfo:
        raise ValueError("vendored source inventory missing")
    ExtraList = RunGitCommand(
        RootPath,
        ["ls-files", "--others", "--exclude-standard", "-z", "--", KVendorPrefix],
    )
    if ExtraList:
        raise ValueError("vendored source contains untracked files")
    ManifestPath = RootPath / KVendorPrefix / "Manifest.json"
    CheckWorkPath(RootPath, ManifestPath)
    RawManifest = ManifestPath.read_bytes()
    if HashTools.sha256(RawManifest).hexdigest() != KManifestHash:
        raise ValueError("vendored working manifest mismatch")
    Manifest = JsonTools.loads(RawManifest)
    for NameText in PathsInfo:
        SourcePath = RootPath / NameText
        CheckWorkPath(RootPath, SourcePath)
        Digest = HashTools.sha256(SourcePath.read_bytes()).hexdigest()
        if Digest != Manifest["files"][NameText[len(KVendorPrefix) :]]:
            raise ValueError("vendored working source mismatch: " + NameText)
    OwnSource = RootPath / KVendorPrefix / "policy_sentry/shared/strict_json.py"
    return frozenset(RootPath / NameText for NameText in PathsInfo) - {OwnSource}


# rejecting symlinks prevents a reviewed path from resolving to unreviewed content
def CheckWorkPath(RootPath: FilePath, SourcePath: FilePath) -> None:
    Current = SourcePath
    while Current != RootPath:
        if Current.is_symlink():
            raise ValueError("vendored source contains a symlink: " + str(Current))
        Current = Current.parent
    if not SourcePath.is_file():
        raise ValueError("vendored source missing: " + str(SourcePath))
