# Check configuration during measured part regeneration

Selecting a missing configuration when exporting a typed part should fail
before the destination changes. The JSON writer serializes the whole model.
It cannot apply a SOLIDWORKS configuration selection. Dropping the selection
from the inner native write would silently export the active configuration.

Forward the caller's selection to the [native regeneration step](../../../../src/convert/Commands/Qualified/ExportPartJson.py).
The [part writer](../../../../src/convert/adapters/solidworks/Core/Preparation/RunPartPrep.py)
accepts the sole configuration by name or ID, or an omitted selection.
The [SDK guard cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdDocuments/ModelGuardTests.py)
require a missing selection to preserve the existing JSON file or empty
native stream. Candidate execution is pending.
