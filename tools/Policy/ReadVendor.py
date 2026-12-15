from __future__ import annotations

import hashlib as HashTools
import json as JsonTools
from pathlib import Path as FilePath
from pathlib import PurePosixPath as PosixPath

from tools.Policy.RunGitCommand import RunGitCommand

# this exact source location prevents unrelated paths from gaining vendor identity privileges
KVendorPrefix = "modules/PolicySentry/"

# the pinned manifest requires reviewed policy changes for every source inventory update
KManifestHash = "74d2400987f6c7bd0c5de64cc13e434beb44e7fe636879be3ee7769c98a26460"


# immutable git objects keep path exemptions bound to the exact reviewed source inventory
def ReadVendor(RootPath: FilePath, HeadRef: str | None) -> frozenset[str]:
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
    if not Entries:
        return frozenset()
    ManifestName = KVendorPrefix + "Manifest.json"
    if ManifestName not in Entries:
        raise ValueError("vendored source manifest missing")

    # git blob reads ensure unstaged filesystem content cannot authorize an exemption
    def ReadBlob(ObjectId: str) -> bytes:
        return RunGitCommand(RootPath, ["cat-file", "blob", ObjectId])

    RawManifest = ReadBlob(Entries.pop(ManifestName))
    if HashTools.sha256(RawManifest).hexdigest() != KManifestHash:
        raise ValueError("vendored source manifest digest mismatch")
    Manifest = JsonTools.loads(RawManifest)
    Files = Manifest["files"]
    Expected = {KVendorPrefix + Name for Name in Files}
    if set(Entries) != Expected or any(
        PosixPath(Name).is_absolute() or ".." in PosixPath(Name).parts for Name in Files
    ):
        raise ValueError("vendored source inventory mismatch")
    for NameText, ObjectId in Entries.items():
        Digest = Files[NameText[len(KVendorPrefix) :]]
        if HashTools.sha256(ReadBlob(ObjectId)).hexdigest() != Digest:
            raise ValueError("vendored source content mismatch: " + NameText)
    return frozenset(Entries)
