from dataclasses import replace as ReplaceValue
from io import BytesIO

from pytest import raises as ExpectError

from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.registry.RegistryErrors import NotFoundError
from convert.adapters.solidworks.Core.Preparation.Pockets.PreparePocket import (
    PreparePocket,
)
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from convert.Commands.Qualified.Pockets.PocketInput import KPocketMetres
from tests.Convert.Solidworks.PocketEdits.RefusePocket import RefusePocket
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import MakePocketDoc


# restoring an archive compressed by the current host still requires a matching digest and never grants native publication
def TestPocketHost() -> None:
    Source = MakePocketDoc("SdkPocketFree")
    Locator = r"C:\Kit\Pockets\SdkPocketFree.SLDPRT"
    Options = WriteOptions(values={"final_destination": Locator})
    Created = PreparePocket(Source, BytesIO(), 1794700000, Options)
    Original = OpenDocument(Created.BytesValue, source_format="solidworks.sldprt")
    Edited = EditPartSizes(Original, {Original.parameters[-1].id: 6.25})
    assert (
        PreviewPart(Edited).Bodies[0].topology.volume
        != Original.bodies[0].topology.volume
    )
    (Solid,) = Edited.bodies
    Extra = ReplaceValue(Solid, id="second-stock")
    Metadata = dict(Edited.metadata)
    del Metadata[KPocketMetres]
    RefusePocket(ReplaceValue(Edited, bodies=(Solid, Extra), metadata=Metadata))
    Target = BytesIO(b"untouched")
    with ExpectError(NotFoundError):
        _ = WriteDocument(
            Edited,
            Target,
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            values=Options.values,
        )
    Receipt: dict[str, object] = {}
    Envelope: dict[str, object] = {"written_at": 1794700000, "receipt": Receipt}
    with ExpectError(ValueError):
        _ = WriteDocument(
            Edited,
            Target,
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            values={**Options.values, KPartMeasureOpt: Envelope},
        )
    assert Target.getvalue() == b"untouched" and Target.tell() == 0
