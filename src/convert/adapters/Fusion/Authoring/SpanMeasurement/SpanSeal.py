# only independently qualified exact native receipts can authorize publication
KSpanSeals: frozenset[str] = frozenset()


# manifest digests bind captured data but require independent qualification before publication
def CheckSpanSeal(ReceiptDigest: str) -> None:
    if ReceiptDigest not in KSpanSeals:
        raise ValueError(
            "Fusion span receipt lacks independent publication qualification"
        )
