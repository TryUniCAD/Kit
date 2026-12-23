from json import dumps as EncodeJson, loads as DecodeJson


# additive extent fields must prove their legacy defaults before historical evidence bytes are compared
def NormalizeBoss(ReportBytes: bytes) -> bytes:
    Report = DecodeJson(ReportBytes)
    BossCount = 0
    if "families" in Report:
        BossValues = [
            Capture["boss"]
            for Family in Report["families"]
            for Capture in Family["captures"]
            if "boss" in Capture
        ]
        ExpectedCount = 8
    else:
        BossValues = [Capture["list_prefix"]["boss"] for Capture in Report["captures"]]
        ExpectedCount = 11
    for BossValue in BossValues:
        OtherDepth = BossValue.pop("second_depth_display")
        StartValue = BossValue.pop("start_display")
        IsReversed = BossValue.pop("start_reversed")
        StartMode = BossValue.pop("start_mode")
        if (
            OtherDepth is not None
            or StartValue is not None
            or IsReversed is not False
            or StartMode != 0
        ):
            raise AssertionError("ordinary boss extent defaults changed")
        BossCount += 1
    if BossCount != ExpectedCount:
        raise AssertionError("ordinary boss seal control count changed")
    return (
        EncodeJson(Report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
