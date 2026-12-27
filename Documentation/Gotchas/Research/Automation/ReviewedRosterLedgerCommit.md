# Reviewed roster locks must outlive the ledger transaction

The gap controller used to validate the reviewed roster while loading its
inputs. A rule withdrawal could commit during the gap between that check and
result settlement, leaving the ledger with a completed result for the old roster.

Acquire custody again at settlement and keep it through the ledger commit.
`Ledger.finish()` writes inside the transaction that `Ledger.__exit__()` commits,
so a lock scoped only to the call to `finish()` releases too early. If custody
cannot be established, settle the result as `waiting_evidence`.

[Review finding](https://github.com/TryUniCAD/Kit/pull/828#discussion_r5068002895)
