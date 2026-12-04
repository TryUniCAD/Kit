# Draining a catalogue chunk at its time target

The supervisor's execution deadline requests active worker shutdown and can requeue unfinished attempts. A continuous programme that uses that deadline as its chunk boundary can interrupt a native operation.

The catalogue programme instead checks its own elapsed chunk target and publishes the catalogue pause marker. That marker stops new claims while active operations drain. The underlying supervisor retains its bounded 86,400-second execution limit. A budget pause automatically starts the next chunk on the saved ledger. Explicit pause and sticky stop requests retain precedence.

A real offline catalogue check used a 22-second target, drained its first chunk with catalogue status paused and exit code zero, then automatically launched chunk two. A subsequent stop followed by pause remained stopped. The check used the clean pinned catalogue child with the repaired delivery controller. This establishes controller lifecycle behavior. Native feature acceptance remains attached to each catalogue case.
