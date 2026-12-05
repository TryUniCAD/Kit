import base64 as BaseTools
import hashlib as HashTools
import json as JsonTools
import subprocess as ProcessTools
from pathlib import Path
from typing import cast

from tests.Policy.ReviewRuntime.SourceRecords import (
    SourceContext,
    SourceManifest,
    SourceReply,
    SourcePage,
)


# transport fixtures must consume actual immutable reader responses rather than manufacture coverage ledger ranges
def ReadSourcePages(Context: SourceContext, CaseName: str, IsResume: bool) -> None:
    Manifest = cast(
        SourceManifest,
        JsonTools.loads(Path("ReviewInput/Bundle/Manifest.json").read_text()),
    )
    Entries = {Entry["id"]: Entry for Entry in Manifest["entries"]}
    Required = Manifest["required"]
    if CaseName in ("partial", "missing") or (
        CaseName
        in ("progress", "malformed", "invalid", "interrupted", "writefail", "retained")
        and not IsResume
    ):
        Required = Required[: max(1, len(Required) // 2)]
    ReaderPath = (
        Path(__file__).resolve().parents[3] / ".github/scripts/Review/Bundle/Reader.cjs"
    )
    with ProcessTools.Popen(
        [
            "node",
            str(ReaderPath),
            str(Path("ReviewInput/Bundle").resolve()),
            str(Path("ReviewCoverage/Reads.jsonl").resolve()),
            Context["bundle"]["sha256"],
        ],
        stdin=ProcessTools.PIPE,
        stdout=ProcessTools.PIPE,
        stderr=ProcessTools.PIPE,
        text=True,
    ) as Reader:
        assert Reader.stdin is not None and Reader.stdout is not None
        Sequence = 0
        for SourceId in Required:
            Cursor: int | None = 0
            Digest = HashTools.sha256()
            while Cursor is not None:
                Sequence += 1
                Request = {
                    "jsonrpc": "2.0",
                    "id": Sequence,
                    "method": "tools/call",
                    "params": {
                        "name": "read",
                        "arguments": {"id": SourceId, "start": Cursor, "length": 65536},
                    },
                }
                _ = Reader.stdin.write(JsonTools.dumps(Request) + "\n")
                Reader.stdin.flush()
                Response = cast(SourceReply, JsonTools.loads(Reader.stdout.readline()))
                assert "error" not in Response, Response
                PageData = cast(
                    SourcePage,
                    JsonTools.loads(Response["result"]["content"][0]["text"]),
                )
                Payload = (
                    PageData["text"].encode()
                    if PageData["encoding"] == "utf8"
                    else BaseTools.b64decode(PageData["content"])
                )
                assert len(Payload) == PageData["end"] - PageData["start"]
                Digest.update(Payload)
                Cursor = PageData["next"]
                print(
                    JsonTools.dumps(
                        {
                            "type": "item.completed",
                            "item": {"type": "mcp_tool_call", "status": "completed"},
                        }
                    ),
                    flush=True,
                )
            assert (
                Digest.hexdigest()
                == Manifest["blobs"][Entries[SourceId]["oid"]]["sha256"]
            )
        Reader.stdin.close()
        assert Reader.wait(timeout=30) == 0
