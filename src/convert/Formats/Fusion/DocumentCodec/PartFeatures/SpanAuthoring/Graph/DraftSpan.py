from uuid import uuid4 as MakeUuid

from convert.Formats.Fusion.DocumentCodec.CheckDocSpec import CheckDocSpec
from convert.Formats.Fusion.DocumentCodec.Defaults.BaseDefaults import BaseDefaults
from convert.Formats.Fusion.DocumentCodec.Defaults.ExtrudeDefaults import (
    ExtrudeDefaults,
)
from convert.Formats.Fusion.DocumentCodec.Defaults.SketchDefaults import SketchDefaults
from convert.Formats.Fusion.DocumentCodec.Foundation.AddCollectMut import AddCollectMut
from convert.Formats.Fusion.DocumentCodec.Foundation.AddComputeMut import AddComputeMut
from convert.Formats.Fusion.DocumentCodec.Foundation.AddGeometryMut import (
    AddGeometryMut,
)
from convert.Formats.Fusion.DocumentCodec.Foundation.AddRootsMut import AddRootsMut
from convert.Formats.Fusion.DocumentCodec.Foundation.AddUnitsMut import AddUnitsMut
from convert.Formats.Fusion.DocumentCodec.Foundation.LinkCompMut import LinkCompMut
from convert.Formats.Fusion.DocumentCodec.Foundation.LinkRootsMut import LinkRootsMut
from convert.Formats.Fusion.DocumentCodec.Model.AuthorState import AuthorState
from convert.Formats.Fusion.DocumentCodec.Model.CreateAuthor import CreateAuthor
from convert.Formats.Fusion.DocumentCodec.PartFeatures.Design.AddPartMut import (
    AddPartMut,
)
from convert.Formats.Fusion.DocumentCodec.PartFeatures.SpanAuthoring.SpanPlan import (
    SpanPlan,
)
from convert.Formats.Fusion.DocumentCodec.PartFeatures.SpanAuthoring.SpanRequest import (
    SpanRequest,
)
from convert.Formats.Fusion.DocumentCodec.PartFeatures.Vocabulary.FeatureDefaults import (
    FeatureDefaults,
)


# direct collection ownership keeps the native parameter inventory equal to feature intent
def DraftSpan(PlanValue: SpanPlan, Request: SpanRequest) -> AuthorState:
    SpecValue = PlanValue.SpecValue
    CheckDocSpec(SpecValue)
    Author = CreateAuthor(SpecValue, str(MakeUuid()))
    Author.Defaults.update(BaseDefaults())
    AddRootsMut(Author)
    AddCollectMut(Author, DirectOwned=True)
    for Builder in (
        AddComputeMut,
        AddGeometryMut,
        AddUnitsMut,
        LinkCompMut,
        LinkRootsMut,
    ):
        Builder(Author)
    for Defaults in (SketchDefaults, ExtrudeDefaults, FeatureDefaults):
        Author.Defaults.update(Defaults())
    AddPartMut(Author)
    for RoleName, Value, Expression in (
        ("f1_along", PlanValue.UpperCm, Request.AlongExpression),
        ("f1_against", -PlanValue.LowerCm, Request.AgainstExpression),
        ("f1_taper", 0.0, Request.TaperExpression),
        ("f1_side_taper", 0.0, Request.SecondTaperExpression),
    ):
        Author.Change(RoleName, value=Value)
        Author.Change(RoleName + "_parameter", value=Value, expression=Expression)
    return Author
