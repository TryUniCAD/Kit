# Wake when training custody changes

The experiment queue includes the current report's content-addressed request and
training receipt identities in its supervisor wake signal. The signal changes
when an associated request or training receipt changes, disappears or returns.
The existing reservation-list, report and returned-roster signals remain active.

The queue derives receipt names from validated request IDs and recipe names. It
reads only the configured queue and registry locations. It does not open
receipts for reserved recipes or reserved capture roles. For a pinned training
receipt, it matches the requested saves and checks file identity, size and
timestamps for each archive and its adjacent `measurements.json` under the
registry batch directory. Polling does not read the contents of those files.
Missing files and paths that resolve elsewhere are treated as unavailable. A receipt hash is
cached against file identity and timestamps, so unchanged polls do not reread
it. Each metadata file read is limited to 4 MiB plus one byte; larger files use
size and modification time as their signal. The cache relies on filesystem
metadata to detect changes and is not an integrity or authentication boundary.
The full custody check still verifies evidence before reuse.

A synthetic Python process exercised changed, deleted and restored requests and
training receipts, request movement to stale, unchanged-cache reuse, and refusal
of a traversal-shaped recipe. An audit hook observed no reserved receipt reads.
No native application, CAD files, live or held-out inputs, or model were used.
Native acceptance and unseen-case validation remain open.
