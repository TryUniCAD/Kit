from collections.abc import Mapping
from hashlib import sha256 as CalcSha

from convert.adapters.solidworks.Core.Writing.Measured.KnownReceipts import (
    KKnownReceipts,
)
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from interchange.Core.Common import FreezeMapping


# an authenticated report releases only one of its own measured archives
def MatchKnownMeas(ReportSha: str, Payload: bytes) -> Mapping[str, object]:
    Digest = CalcSha(Payload).hexdigest()
    if Digest not in KKnownReceipts[ReportSha]:
        raise ValueError("regenerated part has no unique exact native measurement")
    return FreezeMapping(
        {
            KPartMeasureOpt: FreezeMapping(
                {"generated_sha256": Digest, "receipt_sha256": ReportSha}
            )
        }
    )
