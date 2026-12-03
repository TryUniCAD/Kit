# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from base64 import b64encode as EncodeBytes
from hashlib import sha256 as HashBytes
from json import dumps as DumpJson, load as LoadJson
from os import environ as KEnvironment
from sys import stdin as KInput, stdout as KOutput


# transport fixtures return explicit unavailable evidence without invoking a vendor application
def WriteReply() -> None:
    Request = LoadJson(KInput)
    ModeValue = KEnvironment["KIT_REPLY_MODE"]
    Report = {
        "source_revision": Request["revision"],
        "application": Request["application"],
        "status": "api_unavailable",
        "full_semantics_verified": False,
        "conversion_qualified": False,
        "evidence_directory": "Evidence",
        "controls": {"before": {"path": "Evidence/Control.json"}},
    }
    Artifacts: list[dict[str, str]] = []
    for FileName, Value in (
        ("Report.json", Report),
        ("Evidence/Control.json", {"status": "unavailable"}),
    ):
        Content = DumpJson(Value).encode()
        Artifacts.append(
            {
                "path": "../escape.json" if ModeValue == "badpath" else FileName,
                "content": EncodeBytes(Content).decode("ascii"),
                "sha256": (
                    "0" * 64
                    if ModeValue == "badhash"
                    else HashBytes(Content).hexdigest()
                ),
            }
        )
    _ = KOutput.write(
        DumpJson(
            {
                "version": 1,
                "application": Request["application"],
                "revision": (
                    "0" * 40 if ModeValue == "revision" else Request["revision"]
                ),
                "artifacts": Artifacts,
            }
        )
    )


if __name__ == "__main__":
    WriteReply()
