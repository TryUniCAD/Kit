# retain snapshots until generated coverage and final context are known
def AddSourceMut(
    Context: dict[str, object],
    Source: dict[str, object],
    Sources: list[dict[str, object]],
) -> None:
    Sources.append(Source)
