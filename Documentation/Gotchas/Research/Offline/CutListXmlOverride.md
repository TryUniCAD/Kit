# A shared folder operation does not establish the cut-list XML override

The two inherited node operations can advance a diagnostic past the
cut-list payload start. Treating the next boolean predicate as the XML
operation would conflate two different dispatch slots. In the recorded
reader grammar the predicate is at 0x3f8 and XML dispatch is at 0x3e8.

Stop after the shared XML operation until the derived behavior is known.
Keep the [training trace](../../../Changes/Research/Working/Rules/CutListXmlBoundary.md)
separate from ordinary class decisions.
