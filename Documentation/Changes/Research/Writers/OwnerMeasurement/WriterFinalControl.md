# Check a fresh control after the writer reopen

The ordinary sequence records ControlAfter before issuing the candidate
reopen request. To bracket that reopen too, the owner can repeat the pinned
ControlAfter request after the reopen exits. Use an independently authorized
fresh process, the unchanged control and a separate output directory. Retain
the first control and both observation digests.

Append `--final-control RECORD SHA256` to the
[offline comparison](OfflineWriterOwnerHandoff.md). Supply the absolute JSON
path and independently retained digest of the extra ControlAfter observation.
The comparison retains its pin as FinalControl and checks both its initial and
rebuilt states against the independent original. The process must use the same
build, start strictly after every earlier process exits and finish normally
without saving. The five-observation path is unchanged when omitted.

The handoff keeps write verification pending. This option only checks existing
evidence. It does not start a process, grant a new capture allowance, or create
a measurement envelope. Review all six pins and the recorded chronology before
using this evidence in a subsequent owner decision.

A private Windows Python 3.14 smoke with synthetic observations produced
reproducible five- and six-process handoffs. Native execution and acceptance
remain unverified.
