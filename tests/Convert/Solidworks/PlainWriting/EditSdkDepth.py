from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from convert import convert as ConvertFile, write_document as WriteDocument
from convert.api.ApiOpen import OpenDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ExportDepthMut import (
    ExportDepthMut,
)
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot


# changing both representations of depth keeps the exported feature and its driver consistent
def EditSdkDepth(
    Payload: bytes, Envelope: dict[str, object], NextFile: str, UseDocument: bool
) -> bytes:
    Portable = BytesIO()
    ExportDepthMut(Payload, Envelope, Portable, UseDocument)
    Model = OpenDocument(Portable.getvalue(), SourceFormat="interchange.json")
    Desired = OpenDocument(KEditRoot / "Requests" / NextFile)
    Length = Desired.parameters[0].value
    (Driver,) = Model.parameters
    (Feature,) = Model.feature_timeline
    assert type(Feature.definition) is ExtrudeFeature and Driver.value != Length
    Edited = ReplaceValue(
        Model,
        parameters=(ReplaceValue(Driver, value=Length),),
        feature_timeline=(
            ReplaceValue(
                Feature, definition=ReplaceValue(Feature.definition, length=Length)
            ),
        ),
    )
    TargetProof = LoadJson((KEditRoot / NextFile).read_bytes())
    Locator = rf"C:\KitEncoderRoundTrip\{Desired.metadata['name']}.SLDPRT"
    Output = BytesIO()
    Values = {KPartMeasureOpt: TargetProof, "final_destination": Locator}
    Result = (
        WriteDocument(
            Edited,
            Output,
            destination_format="solidworks.sldprt",
            values=Values,
            allow_carrier=False,
        )
        if UseDocument
        else ConvertFile(
            Edited.to_json().encode("utf-8"),
            Output,
            source_format="interchange.json",
            destination_format="solidworks.sldprt",
            write_values=Values,
        )
    )
    assert Result.application_usable and Result.vendor_loadable and not Result.dropped
    Payload = Output.getvalue()
    Digest = CalcSha(Payload).hexdigest()
    assert Digest == TargetProof["receipt"]["builds"][0]["candidate_sha256"]
    assert (
        OpenDocument(Payload, SourceFormat="solidworks.sldprt").parameters[0].value
        == Length
    )
    return Payload
