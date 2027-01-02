# Capture queued gap experiments from the registry

`RegistryQualification.py` can now capture the requests that `ExperimentQueue.py`
writes for research gaps. It is off unless the owner configuration turns it on.

## Configuration

Add this to the registry configuration:

```json
"experiments": {"queue": "C:/path/to/ExperimentQueue", "budget": 4}
```

`budget` counts cases, not files. It is a limit inside the registry allowance and
never raises it.

## Behavior

- Recipe plans come first. Requests are captured when no recipe plan is left.
- A request passes the same guard, capacity check, charge ledger, batch limit and
  receipt checks as a recipe plan. The file itself authorizes nothing.
- A request is refused if its content differs from its name, if it was compiled with
  other capture tools, if a case differs from its hash, or if it names a reserved or
  held recipe.
- A request that needs more cases than are left waits as a whole.
- A request waits as a whole while the current run holds one of its recipes after a
  failure.
- Requests are read again before each batch, so a withdrawn request starts no new one.
  They are read once more after the wait for free memory, just before the charge.
- A withdrawn request gets the state `withdrawn` and the number of cases it was charged
  for. The queue needs this number before it can give the rest of the budget away.
- The learner does not evaluate these captures and no repair ticket is made for them.
  A rejected case is not tried again.
- `Experiments/<request>.json` reports the state, and for each case its receipt hash
  and outcome. It holds no measurement, so reading it does not reveal a reserved case.

## Verification

`CheckExperimentQueue.py`, in the pull request for the queue, ran this code on
Windows with a stand-in for the native batch. It covered no setting, too small a
budget, an edited request, a request for other tools, and a second run that charged
nothing. No SOLIDWORKS process was started.

## Limitations

- The default registry exits on drain. An owner may opt into
  [follow mode](OwnerAdmission/FollowRegistryExperiments.md) for subsequent requests.
  External schedulers can still check the [read-only wake signal](OwnerAdmission/RegistryExperimentWake.md).
- `ScalarExposure.py` records every captured archive as exposed, including reserved
  cases of a request. Scalar rules therefore cannot use them for validation.
