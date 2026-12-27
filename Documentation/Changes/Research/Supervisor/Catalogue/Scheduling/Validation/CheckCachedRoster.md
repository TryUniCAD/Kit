# Recheck training inventory before supervisor publication

Configure the supervisor with a selector revision that supports [inventory-linked freezes](InventoryLinkedFreeze.md). The cached verifier checks the frozen training record and passes its directory membership and absence requirements to the supervisor. The supervisor rechecks those locations, pinned file contents and missing ledger companions before publishing verified status or field receipts. Keep exclusive control of the evidence through publication. These filesystem checks cannot exclude changes between observations.

An older pinned selector can still check an unlinked record. A linked record needs a custody-aware selector. Missing metadata from a cached child prevents current eligibility. Direct historical resume retains its recorded status and grants no present authority.

The child creates each destination parent once during pinned source extraction. A synthetic benchmark reduced explicit directory checks from 6,276 to 607 and matched the extracted bytes on a complete rerun. Timing varied across runs.

Ten Windows process scenarios exercised the combined selector and publisher. Late additions of a receipt, report, checkpoint, expected-absent file or ledger journal each withheld current eligibility. Twenty further synthetic checks covered field publication, process shutdown, cooldown and withdrawal. No CAD acceptance or independent validation was measured.
