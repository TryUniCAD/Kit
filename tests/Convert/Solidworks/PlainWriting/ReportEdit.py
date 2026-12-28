from hashlib import sha256 as CalcSha
from json import dumps as DumpJson
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime


# the queue captures stdout even for passing cases so refusal evidence can never be mistaken for an edited file
def ReportEdit(
    Profile: str,
    Outcome: str,
    Original: bytes | None = None,
    Edited: bytes | None = None,
) -> None:
    print(
        DumpJson(
            {
                "measured_part_edit": Outcome,
                "profile": Profile,
                "compression": DeflateRuntime,
                "original_sha256": (
                    CalcSha(Original).hexdigest() if Original is not None else None
                ),
                "edited_sha256": (
                    CalcSha(Edited).hexdigest() if Edited is not None else None
                ),
            }
        )
    )
