# Inspect aggregate inner exception messages

Expected: checking an aggregate exception's outer `Message` proves that both error messages were preserved.
Observed: the Windows Framework process fixture retained both inner exception types, but its outer-message assertion failed.
The corrected fixture inspects `InnerExceptions` and verifies the primary message directly.

Use the full exception representation or the inner exception collection when checking combined failures.
Do not treat the outer message alone as evidence that an inner error was lost.
The [telemetry process proof](../../../../../Changes/Research/Supervisor/Catalogue/Scheduling/CatalogueOpenAttemptTelemetry.md) verifies both preserved members.
