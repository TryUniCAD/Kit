from io import BytesIO

from convert.adapters.solidworks.Core.Preparation.Revolve.PrepareRevolve import (
    PrepareRevolve,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.SharedRevolve.ReadRevCase import ReadRevCase


# each reader contrast starts from a newly prepared archive and its independently authored neutral model
def MakeRevPayload(Plane: str, Quick: bool) -> tuple[CadDocument, bytes]:
    Source, WrittenAt, Options = ReadRevCase(Plane, Quick)
    Prepared = PrepareRevolve(Source, BytesIO(), WrittenAt, Options)
    return Source, Prepared.BytesValue
