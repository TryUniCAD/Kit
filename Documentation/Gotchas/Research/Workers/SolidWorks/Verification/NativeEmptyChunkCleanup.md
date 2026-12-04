# An empty catalogue chunk can still launch SOLIDWORKS

A catalogue report can show unresolved coverage after every scheduled capture and decode job has settled. Before the programme checked those states, it treated unresolved coverage as a reason to start one more chunk. The extra chunk opened the native owner, even though no jobs remained eligible.

The desktop catalogue run on 4 December 2026 settled 124 jobs for 62 cases. Its second chunk retained unresolved decode coverage. The third chunk started zero jobs, then returned an error when the native owner did not exit normally. The earlier capture and decode records stayed in the run ledger. See the [catalogue programme controls](../../../../../Changes/Research/Encoder/Desktop/ContinuousSolidworksProgramme.md).

The programme now reports blocked when a catalogue authoring report contains samples, all their jobs have settled, and coverage remains incomplete. It retains the catalogue report and its receipt. A queued or waiting job keeps the programme eligible to continue.
