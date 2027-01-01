from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import MeasurePlainDoc


# an independent measured write must survive the editable document boundary without retaining the native archive
@MarkTests.parametrize("RoleName", ("Skew", "Step"))
def TestModelWrite(TmpPath: FilePath, RoleName: str) -> None:
    Authored, Envelope, Digest = MeasurePlainDoc(RoleName)
    Locator = rf"C:\KitSdkCandidates\{Authored.metadata['name']}.SLDPRT"
    Values = {KPartMeasureOpt: Envelope, "final_destination": Locator}
    Source = BytesIO()
    Initial = WriteDocument(
        Authored, Source, destination_format="solidworks.sldprt", values=Values
    )
    assert (
        Initial.application_usable and Initial.vendor_loadable and not Initial.dropped
    )
    assert CalcSha(Source.getvalue()).hexdigest() == Digest
    Native = OpenDocument(Source.getvalue(), source_format="solidworks.sldprt")
    Target = TmpPath / "Editable.json"
    Export = WriteDocument(
        Native,
        Target,
        configuration=Native.configurations[0].name,
        allow_carrier=False,
        values={KPartMeasureOpt: Envelope},
    )
    assert not Export.dropped
    Payload = Target.read_bytes()
    assert b"solidworks_source_bytes" not in Payload and b"$bytes" not in Payload
    Model = OpenDocument(Target)
    Target.unlink()
    assert Model.source.sha256 == Digest and Model.parameters[0].name == "D1"
    assert Model.metadata["solidworks.part_locator"] == Locator
    Output = BytesIO()
    Result = WriteDocument(
        Model,
        Output,
        destination_format="solidworks.sldprt",
        configuration=Model.configurations[0].id,
        allow_carrier=False,
        values=Values,
    )
    assert Result.application_usable and Result.vendor_loadable and not Result.dropped
    assert CalcSha(Output.getvalue()).hexdigest() == Digest
    Fresh = OpenDocument(Output.getvalue(), source_format="solidworks.sldprt")
    assert Fresh.brep is not None and Fresh.sketches[0].closed_profile_entity_ids
    assert Fresh.parameters[0].value == Model.parameters[0].value
