# Source-bound diameter operands

Use the pinned offline SOLIDWORKS reader on a part. A typed diameter field
can carry a radial_operand proof with the scalar and operand offsets, source
stream, circle identity, original native token and measured diameter.
The archive must contain the same unique driving scalar and operand cell.
The sketch owner, parameter, constraint and unique indexed circle must agree.
The token remains in the document. Its code has no inferred global meaning.
The reader keeps unresolved findings outside this context. Assembly child
observations without their own archive retain the prior evidence path.

The paired part supervisor at #670 ran reader 75da24025f on 58 parts.
The [measured evidence](../../../../../../re/automation/Acceptance/RadialSource/Evidence.json)
records 92 bindings across 37 parts and 56 distinct tokens. All document
digests matched the previous run. Every other unresolved observation was
preserved, leaving 21,350. Twelve negative challenges changed scalar,
operand, sentinel, owner, geometry, index, reference, suppression and
provenance data. Each restored the unresolved finding. This does not
qualify construction state, editability or native conversion.
