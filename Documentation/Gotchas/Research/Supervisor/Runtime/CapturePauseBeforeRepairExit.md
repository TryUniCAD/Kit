# Capture can pause before a repair records its failure

The capture overlap check used to expect a blocked repair as soon as the
second catalogue process requested a pause. That process writes the pause
request before releasing the provider peer. The repair worker can observe
the pause first and save a paused result. Both the saved and fresh catalogue
cases hit this ordering in [queue run 53323439817](https://github.com/TryUniCAD/Kit/actions/runs/53323439817).

On the first return, check that the programme paused and drained its work.
Read the result receipts in `RepairQueue` to distinguish a paused worker from a
failure already recorded as blocked. After resume the failed repair must
be blocked. The trace must still show one provider call and three catalogue
processes across both invocations.
