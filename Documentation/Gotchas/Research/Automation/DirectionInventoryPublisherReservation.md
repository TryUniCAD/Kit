# Direction inventory must share the publishing reservation

The stand-alone inventory checks that the exposure ledger has no active
writer. Inside the verdict publisher, that check encounters the publisher's
own reservation. Opening or closing a raw handle to the same ledger can also
release process-scoped SQLite locks on POSIX.

Pass the publisher's reserved connection to the inventory and use it to read
the settlement. Keep the existing file and roster checks. Stand-alone inventory
continues to check for writers. The [direction verdict change](../../../Changes/Research/DirectionComparison/DirectionVerdictReservation.md)
records the Windows process evidence.
