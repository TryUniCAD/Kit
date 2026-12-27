# Interrupted writer observations can cross attempts

A fresh output directory alone cannot establish that its observations are fresh. A synthetic interrupted run supplied its first record to a different attempt, and the earlier runner accepted it even with a complete decision history.

Use a new phase directory for each callback and require the recorded worker interval to lie within that callback. The [offline sequence runner](../../../Changes/Research/Writers/OwnerMeasurement/OfflineWriterSequence.md) checks both and retains every decision digest. Keep the owner lock and independently retained digests. Wall-clock changes can reject valid work, and a fabricated record still needs independent owner verification.
