from io import BytesIO

from pytest import mark as MarkTests

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KeywordsStream,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Preparation.Pockets.PreparePocket import (
    PreparePocket,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import (
    KPocketCases,
    MakePocketDoc,
)
from tests.Convert.Solidworks.PocketWriting.VerifyPocket import VerifyPocket


# repeated independent preparation must retain its live cut graph without touching an existing destination
def BuildPocket(Document: CadDocument, Quick: bool) -> tuple[bytes, SldprtArchive]:
    Target = BytesIO(b"existing")
    Locator = "C:\\Kit\\Pockets\\" + str(Document.metadata["name"]) + ".SLDPRT"
    Encoder = "solidworks_quick_deflate" if Quick else "solidworks_classic_deflate"
    Options = WriteOptions(values={"final_destination": Locator, Encoder: True})
    Prepared = PreparePocket(Document, Target, 1794700000, Options)
    Repeated = PreparePocket(Document, Target, 1794700000, Options)
    assert Prepared.BytesValue == Repeated.BytesValue
    assert Target.getvalue() == b"existing"
    Cutter = Prepared.CutValue
    assert Cutter is not None and Cutter.DepthValue is not None
    assert Cutter.FeatureValue.FieldsValue["owner"] is Prepared.SystemValue.RootValue
    assert Cutter.FeatureValue.FieldsValue["f818"] is Cutter.EndValue
    assert Cutter.EndValue.FieldsValue["f18"] is Cutter.DepthValue.DisplayValue
    assert Cutter.DepthValue.ParameterValue.FieldsValue["owner"] is Cutter.FeatureValue
    (Parent,) = ReadParents(Cutter.FeatureValue)
    assert Parent is Cutter.ProfileValue.ProfileValue
    assert Parent is not Prepared.ProfileValue.ProfileValue
    Archive = SldprtArchive.from_bytes(Prepared.BytesValue)
    assert len(Archive.streams) == 10 and Archive.streams == Prepared.StreamsValue
    return Prepared.BytesValue, Archive


# each disclosed edit changes only the pocket depth in the resolved history and its matching keyword
@MarkTests.parametrize("Label", tuple(KPocketCases))
def TestPocketPart(Label: str) -> None:
    Model = KPocketCases[Label]
    Archives: list[SldprtArchive] = []
    for Depth in (Model.BlindDepth, Model.EditedDepth):
        Source = MakePocketDoc(Label, Depth).to_json()
        Document = CadDocument.from_json(Source)
        Classic, Archive = BuildPocket(Document, False)
        Quick, Alternate = BuildPocket(Document, True)
        assert Document.to_json() == Source
        assert Classic != Quick and Archive.streams == Alternate.streams
        VerifyPocket(Archive, Model, Depth)
        Archives.append(Archive)
    Initial, Edited = Archives
    assert Initial.streams.keys() == Edited.streams.keys()
    assert {
        Stream
        for Stream in Initial.streams
        if Initial.require(Stream) != Edited.require(Stream)
    } == {KResolvedFeaturesStream, KeywordsStream}
