# The observation digest does not cover the worker log

An unchanged Record.json can accompany a replaced Worker.log and a matching new Custody.json. Checking only the current files establishes internal agreement. A synthetic replay reproduced this substitution without changing the observation digest.

[Retain each decision digest](../../../Changes/Research/Writers/OwnerMeasurement/WriterDecisionHistory.md) independently before advancing and require the latest digest on the next call. Keep the owner history private and serialized.
