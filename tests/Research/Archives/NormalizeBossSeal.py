from json import dumps as EncodeJson, loads as DecodeJson


# additive extent fields must prove their legacy defaults before historical evidence bytes are compared
def NormalizeBossSeal(ReportBytes: bytes) -> bytes:
    Report = DecodeJson(ReportBytes)
    BossCount = 0
    for Family in Report["families"]:
        for Capture in Family["captures"]:
            if "boss" not in Capture:
                continue
            Boss = Capture["boss"]
            assert Boss.pop("second_depth_display") is None
            assert Boss.pop("start_display") is None
            assert Boss.pop("start_reversed") is False
            assert Boss.pop("start_mode") == 0
            BossCount += 1
    assert BossCount == 8
    return (
        EncodeJson(Report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
