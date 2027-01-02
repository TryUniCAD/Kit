# Read the inherited environment name

Open a supported SOLIDWORKS prism with the existing SDK reader.
Inspect the provenance of the Lights and Cameras timeline entry.
The reader now reports the configuration folder span when the resolved root refers to that same folder.
The feature ID, class and serialized name must agree with the keyword row.
The reader keeps the row in place and retains warnings for other unresolved names.

## Generated readback

The Python 3.14.6 SDK comparison used main at `6368fb8249` as the baseline.
Both generated parts went from 18 to 19 anchored rows out of 19.
The 4 mm part used bytes 18755 through 18966 of `Contents/Config-0`.
The 8 mm edit used bytes 18749 through 18960.
Both retained the same feature order, other feature and timeline records, depth and two resolved reads.

Moving the reference preserved the span. Removing it or changing the keyword name left the row unresolved.
Adding another unresolved feature retained its warning.
See the [reference ownership rule](../../../../Gotchas/Conversion/Solidworks/InheritedEnvironmentReference.md).
These checks do not establish saved part coverage, general scene semantics or native acceptance.
