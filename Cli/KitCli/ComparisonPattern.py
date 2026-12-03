# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from os import walk as WalkFolders
from pathlib import Path as FilePath


# research export receipts must stay beside their documents without becoming comparison inputs
def PickPattern(First: FilePath, Second: FilePath) -> str:
    Visited = 0
    for Folder in (First, Second):
        for _, Folders, Files in WalkFolders(Folder, followlinks=False):
            Visited += len(Folders) + len(Files) + 1
            if Visited > 100000:
                raise ValueError("Comparison folders exceed the discovery budget")
            if "document.json" in Files:
                return "document.json"
    return "*.json"
