# Keep inch labels separate from published display preferences

Filtering out a foreign or missing property section identifier should
withhold display metadata. Discarding all length context at that point
also bypasses the [inch scalar checks](../../../../src/convert/adapters/solidworks/Core/Inch/BindInch.py).
The rounded text `0.39` can then be interpreted as millimetres, even
though the [P02 circle](../../../../re/automation/PairedCaptures/P02/solidworks-4a9e35f34a39/measurements.json)
has a driving diameter of 0.01 metres.

Retain the typed length and precision hints for scalar matching. Publish
preferences only when the section identifier, property names, unique
native slots and integer values agree. The [archive mutation cases](../../../../tests/Convert/Solidworks/Core/CircleOnly/DisplayUnitsTests.py)
require the measured inch diameter to remain 10 mm with either a foreign
or absent section identifier. Remote candidate execution is pending.
