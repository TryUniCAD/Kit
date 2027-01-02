from io import BytesIO
from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import convert as ConvertFile, open_document as OpenDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import MeasurePlainDoc


# configuration selection must not let later metadata hide an unqualified source or a discarded locator
def TestPartFields(TmpPath: FilePath) -> None:
    Authored, _, _ = MeasurePlainDoc("Skew")
    Source, Envelope, Digest, _ = MakeColdSource(TmpPath, "Step")
    Output = BytesIO()
    Measured = ConvertFile(
        Source,
        Output,
        destination_format="interchange.json",
        write_values={KPartMeasureOpt: Envelope},
    ).document
    assert Measured.source.sha256 == Digest
    for Model, Original in (
        (Authored, Authored.to_json().encode("utf-8")),
        (Measured, Output.getvalue()),
    ):
        for Config in (None, Model.configurations[0].name):
            Valid = OpenDocument(
                Original,
                source_format="interchange.json",
                configuration=Config,
                include_brep=False,
                include_tessellation=False,
            )
            assert Valid.to_json() == Model.to_json()
            for Field, Reason in (
                (b"metadata", "Repeated SOLIDWORKS JSON field"),
                (b"Metadata", "lost or changed fields"),
            ):
                Changed = (
                    b'{"'
                    + Field
                    + b'":{"solidworks.part_locator":"hidden","kit.research_read_status":"unqualified"},'
                    + Original[1:]
                )
                with ExpectError(ValueError, match=Reason):
                    _ = OpenDocument(
                        Changed,
                        source_format="interchange.json",
                        configuration=Config,
                        include_brep=False,
                        include_tessellation=False,
                    )


# an escaped key in the discarded object must not hide an unqualified document behind an authored projection
def TestEscapedKey() -> None:
    Authored, _, _ = MeasurePlainDoc("Skew")
    Original = Authored.to_json().encode("utf-8")
    for KeyName in (b"kit.research_read_status", rb"solidworks.part_\u006cocator"):
        Payload = b'{"metadata":{"' + KeyName + b'":"unqualified"},' + Original[1:]
        with ExpectError(ValueError, match="Repeated SOLIDWORKS JSON field"):
            _ = OpenDocument(Payload, source_format="interchange.json")
