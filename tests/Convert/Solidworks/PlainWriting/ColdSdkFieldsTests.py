from hashlib import sha256 as CalcSha
from io import BytesIO

from pytest import raises as ExpectError

from convert import convert as ConvertFile
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import MeasurePlainDoc


# an authored model must not conceal a discarded measured part identity behind later metadata
def TestAuthored() -> None:
    Model, Envelope, Digest = MeasurePlainDoc("Skew")
    Values = {
        KPartMeasureOpt: Envelope,
        "final_destination": rf"C:\KitSdkCandidates\{Model.metadata['name']}.SLDPRT",
    }
    Original = Model.to_json().encode("utf-8")
    Output = BytesIO()
    for FieldName in (b"metadata", b"Metadata"):
        Changed = (
            b'{"'
            + FieldName
            + b'":{"kit.research_read_status":"unqualified","solidworks.part_locator":"hidden"},'
            + Original[1:]
        )
        with ExpectError(
            ValueError, match="Repeated SOLIDWORKS JSON field|lost or changed fields"
        ):
            _ = ConvertFile(
                Changed,
                Output,
                source_format="interchange.json",
                destination_format="solidworks.sldprt",
                write_values=Values,
            )
        assert Output.getvalue() == b""
    Result = ConvertFile(
        Original,
        Output,
        source_format="interchange.json",
        destination_format="solidworks.sldprt",
        write_values=Values,
    )
    assert Result.application_usable and Result.vendor_loadable and not Result.dropped
    assert CalcSha(Output.getvalue()).hexdigest() == Digest
