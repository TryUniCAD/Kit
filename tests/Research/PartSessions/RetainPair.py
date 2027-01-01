from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath
from tarfile import open as OpenArchive

from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# only the original edit and two independent reopens establish a real matching and mismatched input
def RetainPair(TmpPath: FilePath) -> None:
    Source = (
        KMeasureRoot / "re/solidworks/measurements/2026/SerialTen20261203/Run01.tar.xz"
    )
    assert (
        HashBytes(Source.read_bytes()).hexdigest()
        == "507d4e7cdca72463384d1625e62b1a326d41fffba1129b58f2bec44419b27b64"
    )
    with OpenArchive(Source, "r:xz") as Bundle:
        for Session in ("Case02", "Case03", "Case05"):
            Target = TmpPath / Session
            Target.mkdir()
            Names = ["request.json", "response.json", "source.SLDPRT"]
            if Session == "Case02":
                Names.append("edit-0.SLDPRT")
            for Filename in Names:
                Member = Bundle.extractfile(f"Run01/NativeInputs/{Session}/{Filename}")
                assert Member is not None
                with Member:
                    _ = (Target / Filename).write_bytes(Member.read())
