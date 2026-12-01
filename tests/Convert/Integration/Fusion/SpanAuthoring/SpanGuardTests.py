from dataclasses import replace as ReplaceData

from pytest import mark as MarkTests, raises as RaisesError

from convert.adapters.Fusion import PrepareNeutral
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordParameter import Expression
from tests.Convert.Integration.Fusion.SpanAuthoring.MakeSpanModel import MakeSpanModel


# complete neutral validation must reject fields outside the independently supported request
@MarkTests.parametrize(
    "CaseName", ("metadata", "material", "owner", "expression", "numeric")
)
def TestSpanGuard(CaseName: str) -> None:
    Changed = ChangeSpanModel(MakeSpanModel(), CaseName)
    with RaisesError(ValueError):
        _ = PrepareNeutral(Changed)


# inputs change only the requested semantic field before crossing the normal preparation entry
def ChangeSpanModel(Document: CadDocument, CaseName: str) -> CadDocument:
    if CaseName == "metadata":
        return ReplaceData(Document, metadata={"fusion.native_state": {}})
    if CaseName == "material":
        (Solid,) = Document.bodies
        return ReplaceData(
            Document, materials=(), bodies=(ReplaceData(Solid, material_id=None),)
        )
    Driver = Document.parameters[0]
    if CaseName == "owner":
        Driver = ReplaceData(Driver, owner_id=Document.feature_timeline[0].id)
    elif CaseName == "expression":
        Driver = ReplaceData(Driver, expression=Expression("1.4123 cm"))
    else:
        Driver = ReplaceData(Driver, value=ReplaceData(Driver.value, value=14.123))
    return ReplaceData(Document, parameters=(Driver, *Document.parameters[1:]))
