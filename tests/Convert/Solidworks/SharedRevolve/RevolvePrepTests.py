from hashlib import sha256 as CalcSha
from io import BytesIO
from json import loads as LoadJson

from pytest import mark as MarkTests

from convert.adapters.solidworks.Archive.Construction.Revolves.Part.RevolvePart import (
    RevolvePart,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.Revolve.PrepareRevolve import (
    PrepareRevolve,
)
from tests.Convert.Solidworks.SharedRevolve.ReadRevCase import (
    KRevolvePins,
    KRevolveProof,
    ReadRevCase,
)


# every logical stream must agree with the recorded part even when compression changes its outer representation
def VerifyRevBytes(Plane: str, Prepared: RevolvePart, Quick: bool) -> None:
    Digest = KRevolvePins[Plane]
    NativePath = KRevolveProof / "SdkPrincipalRevolveMacNative01.json"
    Native = LoadJson(NativePath.read_bytes())
    assert Native["controls_healthy"] is True
    assert (
        Native["cases"][f"PrincipalRevolveHeldout{Plane}"]["generated_sha256"] == Digest
    )
    ProofPath = KRevolveProof / "SdkPrincipalRevolveMeasuredPublication01.json"
    Records = LoadJson(ProofPath.read_bytes())["records"]
    (Proof,) = (Entry for Entry in Records if Entry["generated_sha256"] == Digest)
    Payload = Prepared.BytesValue
    Streams = SldprtArchive.from_bytes(Payload).streams
    assert Streams == Prepared.StreamsValue
    assert len(Streams) == 10
    assert {
        Stream: CalcSha(DataValue).hexdigest() for Stream, DataValue in Streams.items()
    } == Proof["stream_sha256"]
    if not Quick:
        assert len(Payload) == Proof["bytes"]
        assert CalcSha(Payload).hexdigest() == Digest
    else:
        assert CalcSha(Payload).hexdigest() != Digest


# preparation must retain the selected axis sense and leave the caller destination untouched before publication
@MarkTests.parametrize(("Plane", "Reverse"), (("Right", False), ("Top", True)))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestRevPrepare(Plane: str, Reverse: bool, Quick: bool) -> None:
    Document, WrittenAt, Options = ReadRevCase(Plane, Quick)
    Target = BytesIO()
    Prepared = PrepareRevolve(Document, Target, WrittenAt, Options)
    assert Target.getvalue() == b""
    assert Prepared.PlanValue.IsReverse is Reverse
    VerifyRevBytes(Plane, Prepared, Quick)
