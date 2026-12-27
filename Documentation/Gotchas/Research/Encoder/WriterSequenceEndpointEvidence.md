# A decision digest cannot establish a valid observation prefix

An earlier preflight accepted two digest-matched JSON records when the
intermediate decisions were absent. Even a record with an unrelated phase
could reach the missing-history result. Check the decision schema, phase,
observation prefix and initial and final states before reporting a missing
link. Keep the sequence pending until every intermediate decision is checked.

The [preflight exercise](../../../Changes/Research/Writers/OwnerMeasurement/WriterAttestationPreflight.md)
covers the endpoint and complete-history paths.
