# the single byte display length bounds candidate separators even when the component tree contains much longer names
KDisplayLimit = 255


# only an alias spanning multiple apparent components can compete with a historical path
def MixedSpans(
    Aliases: dict[tuple[int, str], set[int]],
) -> dict[tuple[int, str], set[int]]:
    Spans: dict[tuple[int, str], set[int]] = {}
    for Parent, Local in Aliases:
        First, Marker, Remainder = Local.partition("@")
        if Marker and "/" in Remainder:
            Extra = Local.count("@")
            if Extra < KDisplayLimit:
                Spans.setdefault((Parent, First.strip()), set()).add(Extra)
    return Spans


# a longer spelling under the same parent must agree with the definition reached at its last segment
def HasMixedOwner(
    Label: str,
    Owners: list[int],
    Aliases: dict[tuple[int, str], set[int]],
    Spans: dict[tuple[int, str], set[int]],
) -> bool:
    Stops = [Index for Index, Symbol in enumerate(Label) if Symbol == "@"]
    Start = 0
    for Level, Boundary in enumerate(Stops[:-1]):
        Parent = Owners[Level]
        First = Label[Start:Boundary].strip()
        for Extra in Spans.get((Parent, First), set()):
            Final = Level + Extra
            if Final >= len(Stops):
                continue
            Longer = Label[Start : Stops[Final]].strip()
            Matches = Aliases.get((Parent, Longer))
            if Matches and Matches != {Owners[Final + 1]}:
                return True
        Start = Label.index("/", Boundary + 1) + 1
    return False
