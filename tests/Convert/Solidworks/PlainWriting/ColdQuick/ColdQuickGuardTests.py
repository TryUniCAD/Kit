from io import BytesIO
from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import write_document as WriteDocument
from tests.Convert.Solidworks.PlainWriting.ColdQuick.ColdQuickCase import ColdQuickCase


# conflicting compressors and truthy substitutes must fail before an existing native destination is replaced
def TestQuickGuards(TmpPath: FilePath) -> None:
    Authored, Values, _ = ColdQuickCase("Skew")
    Target = TmpPath / f"{Authored.metadata['name']}.SLDPRT"
    del Values["final_destination"]
    _ = Target.write_bytes(b"untouched")
    with ExpectError(ValueError, match="compression"):
        _ = WriteDocument(
            Authored,
            Target,
            overwrite=True,
            values={**Values, "solidworks_classic_deflate": True},
        )
    assert Target.read_bytes() == b"untouched"
    for Invalid in (1, 0, "true", None):
        with ExpectError(TypeError, match="boolean"):
            _ = WriteDocument(
                Authored,
                Target,
                overwrite=True,
                values={**Values, "solidworks_quick_deflate": Invalid},
            )
        assert Target.read_bytes() == b"untouched"


# selecting classic encoding must never fall back to quick when only the quick digest is measured
def TestQuickProof() -> None:
    Authored, Values, _ = ColdQuickCase("Step")
    Output = BytesIO()
    with ExpectError(ValueError):
        _ = WriteDocument(
            Authored,
            Output,
            destination_format="solidworks.sldprt",
            values={
                **Values,
                "solidworks_classic_deflate": True,
                "solidworks_quick_deflate": False,
            },
        )
    assert not Output.getvalue()
