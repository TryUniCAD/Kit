from __future__ import annotations

import hashlib as HashTools
import json as JsonTools
from pathlib import Path as FilePath
from pathlib import PurePosixPath as PosixPath

from tools.Policy.RunGitCommand import RunGitCommand

# this exact source location prevents unrelated paths from gaining vendor identity privileges
KVendorPrefix = "modules/PolicySentry/"

# the pinned manifest requires reviewed policy changes for every source inventory update
KManifestHash = "ccfb7ab1a3dba728b0a62c1627aa48dabd32b880505ef81b448d8af2020deff0"


# immutable git objects keep path exemptions bound to the exact reviewed source inventory
def ReadVendor(RootPath: FilePath, HeadRef: str | None) -> frozenset[str]:
    Entries = ListVendor(RootPath, HeadRef)
    if not Entries:
        return frozenset()
    return VerifyVendor(RootPath, Entries)


# regular indexed blobs prevent symlinks and unmerged entries from receiving vendor treatment
def ListVendor(RootPath: FilePath, HeadRef: str | None) -> dict[str, str]:
    Command = (
        ["ls-tree", "-r", "-z", "--end-of-options", HeadRef, "--", KVendorPrefix]
        if HeadRef is not None
        else ["ls-files", "--stage", "-z", "--", KVendorPrefix]
    )
    Listing = RunGitCommand(RootPath, Command)
    Entries: dict[str, str] = {}
    for Entry in filter(None, Listing.split(b"\0")):
        Header, RawName = Entry.split(b"\t", 1)
        Parts = Header.decode("ascii").split()
        ModeText, ObjectId, StageText = (
            (Parts[0], Parts[2], "0") if HeadRef is not None else tuple(Parts)
        )
        NameText = RawName.decode("utf-8")
        if (
            ModeText != "100644"
            or StageText != "0"
            or not NameText.startswith(KVendorPrefix)
        ):
            raise ValueError("invalid vendored source git entry")
        Entries[NameText] = ObjectId
    return Entries


# manifest and content hashes keep the exception limited to the reviewed inventory
def VerifyVendor(RootPath: FilePath, Entries: dict[str, str]) -> frozenset[str]:
    ManifestName = KVendorPrefix + "Manifest.json"
    if ManifestName not in Entries:
        raise ValueError("vendored source manifest missing")
    RawManifest = RunGitCommand(RootPath, ["cat-file", "blob", Entries[ManifestName]])
    if HashTools.sha256(RawManifest).hexdigest() != KManifestHash:
        raise ValueError("vendored source manifest digest mismatch")
    Manifest = JsonTools.loads(RawManifest)
    Files = Manifest["files"]
    Expected = {KVendorPrefix + NameText for NameText in Files}
    if set(Entries) - {ManifestName} != Expected or any(
        PosixPath(NameText).is_absolute() or ".." in PosixPath(NameText).parts
        for NameText in Files
    ):
        raise ValueError("vendored source inventory mismatch")
    for NameText, ObjectId in Entries.items():
        if NameText == ManifestName:
            continue
        Digest = Files[NameText[len(KVendorPrefix) :]]
        BlobData = RunGitCommand(RootPath, ["cat-file", "blob", ObjectId])
        if HashTools.sha256(BlobData).hexdigest() != Digest:
            raise ValueError("vendored source content mismatch: " + NameText)
    return frozenset(Entries) - {ManifestName}
