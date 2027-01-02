# Sweep ghost rows

The [sweep writer](SolidworksSharedSweep.md) builds a pair of ghost rows
from the allocated path, section and sweep identifiers. The configuration
writer accepts populated rows only from that typed manager with two entries.
Empty managers retain the existing encoding. Reading a populated manager
from a saved part still gives no permission to emit it.

The configuration read and refusal check, the section writer process check
and the sweep writer process check passed locally. This repair adds no
native measurement or new supported part family.
