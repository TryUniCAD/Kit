# Keep stale experiment charges until the withdrawal is identified

The gap experiment queue releases a stale request's unused capture budget only when
its registry report names that request, says `withdrawn`, and gives an integer
`charged` count between zero and the request's planned captures, inclusive.
Missing, unreadable, malformed, mismatched, or out-of-range reports retain the full
planned charge. The existing experiment configuration needs no changes.

The registry's withdrawal report uses the request id and counts ledger rows for
that request. The count remains spent; only its unused balance is available again.
This check does not establish native capture or CAD acceptance.

A private Windows process smoke used synthetic requests and the registry intake at
`a3719481d828c7fb2d64bb6342ff34670e857049`. It exercised twelve malformed or
mismatched reports, a partial charge, and a zero charge. The existing withdrawal
scenario also passed with zero and four charged cases. The native batch was a
stand-in; no CAD application was started.
