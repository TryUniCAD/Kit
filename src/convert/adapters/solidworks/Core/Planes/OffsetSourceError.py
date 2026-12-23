# actual selected identities must survive semantic refusal without promoting unrelated legacy offsets
class OffsetRefusal(ValueError):

    # targeted refusal requires the proven roots even when their remaining semantic proof fails
    def __init__(self, Identities: tuple[int, ...], Reason: str) -> None:
        super().__init__(Reason)
        self.Identities = Identities
