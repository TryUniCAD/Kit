# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from os import walk as WalkFolders
from pathlib import Path as FilePath

from KitCli.ComparisonSidecar import IsSidecar


# research export receipts must stay beside their documents without becoming comparison inputs
def PickPattern(First: FilePath, Second: FilePath) -> str:
    Visited = 0
    JsonFiles: list[FilePath] = []
    HasDocument = False
    for Folder in (First, Second):
        for Parent, Folders, Files in WalkFolders(Folder, followlinks=False):
            Visited += len(Folders) + len(Files) + 1
            if Visited > 100000:
                raise ValueError("Comparison folders exceed the discovery budget")
            Folders.sort()
            HasDocument = HasDocument or "document.json" in Files
            JsonFiles.extend(
                FilePath(Parent) / EntryName
                for EntryName in sorted(Files)
                if EntryName.casefold().endswith(".json")
                and EntryName != "document.json"
            )
    if not HasDocument:
        return "*.json"
    TotalBytes = 0
    for JsonFile in JsonFiles:
        TotalBytes += JsonFile.stat().st_size
        if TotalBytes > 32 * 1024 * 1024 or not IsSidecar(JsonFile):
            raise ValueError(
                "Comparison folders mix document.json with other JSON inputs; "
                "supply --pattern explicitly"
            )
    return "document.json"
