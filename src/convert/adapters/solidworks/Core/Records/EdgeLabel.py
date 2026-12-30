# backup geometry uses the same native wire layout under the supported edge labels
KEdgeLabels = (
    b"\xff\xfe\xff\x04" + "Edge".encode("utf-16le"),
    b"\xff\xfe\xff\x06" + "Arista".encode("utf-16le"),
)


# label boundaries keep the endpoint table independent of the display name length
def EdgeLabel(MarkerData: bytes) -> tuple[int, int] | None:
    Bounds = None
    for Label in KEdgeLabels:
        Offset = MarkerData.find(Label)
        if Offset < 0:
            continue
        if Bounds is not None or MarkerData.find(Label, Offset + 1) != -1:
            return None
        Bounds = Offset, Offset + len(Label)
    return Bounds
