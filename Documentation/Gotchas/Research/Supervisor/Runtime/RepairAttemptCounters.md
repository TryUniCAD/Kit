# Repair attempts and usage files have different counters

A usage filename ends in the next available history number. The dispatcher names
the log with the attempt number. Recovery or a refused provider can reuse an attempt
number, so matching by filename suffix can associate earlier usage with a later log.

`GapModelRepair.py` records usage digests at settlement. `GapCostReport.py` uses the
attempt inside each record for log lookup and withholds estimates when more than one
record references a log. The Windows process smoke reproduced this ambiguity by
adding a second history file with the same attempt number.
