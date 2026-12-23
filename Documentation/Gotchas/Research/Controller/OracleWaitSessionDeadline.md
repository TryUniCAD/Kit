# Oracle wait must finish before the supervisor deadline

A mutex wait can reach its configured limit while the controller worker still has less time available. Publishing cancellation at the exact session stop deadline races the supervisor, which can record a process stop before the worker result is durable.

The catalogue oracle waiter uses the earlier session deadline with a three-second publication margin. It checks pause and pinned inputs during waiting and again after acquiring the mutex. A cancelled wait publishes an unqualified `waiting_application` result. Resume requires the existing native-resource recovery control; it does not treat the interrupted attempt as native evidence.

The [change entry](../../../Changes/Research/Supervisor/Catalogue/Admission/CatalogueOracleWait.md) records process coverage and its execution status.
