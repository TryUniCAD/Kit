# A shared folder operation does not establish the cut-list XML override

The two inherited node operations can advance a diagnostic past the
cut-list payload start. Treating the next boolean predicate as the XML
operation would conflate two different dispatch slots. In the recorded
reader grammar the predicate is at 0x3f8 and XML dispatch is at 0x3e8.

Preserve the shared XML stop. The derived Quantity operation runs on save.
On load, check the inherited XML cursor before tracing the two folder fields
and stop before the unverified derived payload.
Keep the [training trace](../../../Changes/Research/Working/Rules/CutListXmlBoundary.md)
separate from ordinary class decisions.
