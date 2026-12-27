# Recheck training inventory before supervisor publication

Configure the supervisor with a selector revision that supports [inventory-linked freezes](InventoryLinkedFreeze.md). The cached verifier checks the frozen training record and passes its directory membership and absence requirements to the supervisor. The supervisor rechecks those locations, pinned file contents and missing ledger companions before publishing verified status or field receipts. Keep exclusive control of the evidence through publication. These filesystem checks cannot exclude changes between observations.

An older pinned selector can still check an unlinked record. A linked record needs a custody-aware selector. Missing metadata from a cached child prevents current eligibility. Direct historical resume retains its recorded status and grants no present authority.

The child creates each destination parent once during pinned source extraction. A synthetic benchmark reduced explicit directory checks from 6,276 to 607 and matched the extracted bytes on a complete rerun. Timing varied across runs.

Ten Windows process scenarios exercised the combined selector and publisher. Late additions of a receipt, report, checkpoint, expected-absent file or ledger journal each withheld current eligibility. Twenty further synthetic checks covered field publication, process shutdown, cooldown and withdrawal. No CAD acceptance or independent validation was measured.

The supervisor checks the type of each receipt, checkpoint and report inventory before scanning. A malformed inventory withholds eligibility. A transient failure leaves the published receipt available privately for revalidation under the original exposure reservation checks. Only a successful recheck can return its status.

The joined exercise passed ten scenarios after this change. Three malformed inventories each withheld publication. A transient reservation failure suppressed field status and a subsequent successful check restored the original receipt without a new reader launch.
