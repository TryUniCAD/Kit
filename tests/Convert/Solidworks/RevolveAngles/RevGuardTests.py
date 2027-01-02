from dataclasses import replace as ReplaceValue
from math import inf as Infinity, tau as FullTurn

from pytest import raises as ExpectError

from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from tests.Convert.Solidworks.RevolveAngles.ReadAngleCase import ReadAngleCase


# partial revolutions accept only one finite positive angle and cannot reinterpret a full turn as a partial span
def TestAngleRange() -> None:
    Original = ReadAngleCase("Top", True, False)
    DriverId = Original.parameters[0].id
    Projected = EditPartSizes(Original, {DriverId: 2.5})
    for Document in (Original, Projected):
        Before = Document.to_json()
        for Invalid in (True, 0.0, 1e-8, FullTurn, Infinity):
            with ExpectError(ValueError):
                _ = EditPartSizes(Document, {DriverId: Invalid})
        with ExpectError(ValueError):
            _ = EditPartSizes(Document, {DriverId: 1.5, "extra": 0.5})
        assert Document.to_json() == Before


# discarding source decorations before verifying the complete cold read could conceal a stale driver or altered solid
def TestAngleSource() -> None:
    Original = ReadAngleCase("Right", False, True)
    (Driver,) = Original.parameters
    (Solid,) = Original.bodies
    Forged = ReplaceValue(Original.source, sha256="0" * 64)
    Altered = ReplaceValue(Driver, value=ReplaceValue(Driver.value, value=1.5))
    Stale = ReplaceValue(Solid, topology=ReplaceValue(Solid.topology, volume=1.0))
    for Document in (
        ReplaceValue(Original, source=Forged),
        ReplaceValue(Original, parameters=(Altered,)),
        ReplaceValue(Original, bodies=(Stale,)),
    ):
        with ExpectError(ValueError):
            _ = EditPartSizes(Document, {Driver.id: 2.5})


# a valid edited angle cannot authenticate a different original angle or an unaccounted projection field
def TestAngleProof() -> None:
    Original = ReadAngleCase("Top", True, False)
    DriverId = Original.parameters[0].id
    Edited = EditPartSizes(Original, {DriverId: 2.5})
    Forged = ReplaceValue(Edited.source, sha256="0" * 64)
    Changed = {**Edited.metadata, KPartSizes: {DriverId: 2.5}}
    Extra = {**Edited.metadata, "unverified": True}
    for Document in (
        ReplaceValue(Edited, source=Forged),
        ReplaceValue(Edited, metadata=Changed),
        ReplaceValue(Edited, metadata=Extra),
    ):
        Before = Document.to_json()
        with ExpectError(ValueError):
            _ = PreviewPart(Document)
        with ExpectError(ValueError):
            _ = EditPartSizes(Document, {DriverId: 1.5})
        assert Document.to_json() == Before
