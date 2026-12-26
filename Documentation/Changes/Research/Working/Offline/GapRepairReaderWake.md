# Wake idle gap repairs on reader results

With gap repairs enabled, the supervisor checks the gap ledger after a
successful pass reports that it found no eligible gap. It checks at most
once every 30 seconds, on its normal supervisor ticks.

A newly published completion for the current ranking and selection can
bring the next pass forward. A reader investigation must name one
`ReaderStops.json` evidence record. A completed tool repair result can
also bring the pass forward. Completions already visible before launch and
completions for other decisions or snapshots leave the retry timer in place.

The repair worker still verifies the evidence, ticket eligibility, holds and
budget. The supervisor keeps one repair child active at a time. If it cannot
read the signal, it can retry on a subsequent tick. The existing 30-minute
retry serves as the fallback and still applies to failures and holds.
If the pre-launch read fails, the supervisor retains its last successful pre-launch
snapshot. With no previous snapshot, the first successful probe can trigger one
extra pass for existing results. No settings changes are required.

## Verification

An offline Windows process smoke with Python 3.14.6 exercised the supervisor
with a temporary SQLite ledger and fixture repair child. It passed for fixed
ranking files and intake batches. The smoke covered eligibility of the wake
signal, debounce, one running child, a completion published during a pass,
a locked ledger, the failure retry, held passes and the settings hash guard.
The pinned original stayed idle at the early-wake assertion. This smoke
covers scheduling and child lifecycle. It uses no native or model calls and
does not establish live deployment or dispatcher acceptance.


A Windows replay held an exclusive ledger lock during the first launch, then
published a reader result while the child ran. The original implementation
missed the wake. Both fixed and intake runs started one pass at the 30-second
probe and stayed idle after a later locked launch with no new results.
