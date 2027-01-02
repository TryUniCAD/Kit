# Check whether a drained registry has experiment work

Run this from the same clean, pinned owner checkout after a normal drain
with [experiment settings](../RegistryExperimentIntake.md#configuration).

```powershell
python -B re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py RegistryQualification.json --experiment-wake
```

A successful probe prints JSON. A scheduler may consider a normal owner
start only for `wake: true`. Persist the returned `key` before launch and
suppress repeat starts for that key. Keep host, exclusive access, stop,
capacity, exposure, failure and retry checks on the launch path. A nonzero
exit requires investigation. Never infer eligibility from absent output.

A drain now includes the config and charge digests, tool tree and names
of held recipes in `Summary.json`. The probe uses those holds and the
owner's request compiler and batch selector. It rechecks the chosen
requests, admission and summary before returning a positive answer.
It opens the existing charge ledger read-only and refuses outstanding
charges, pending receipts or changed drain inputs. A legacy summary needs
a regular owner drain with this revision before the probe can be used.

The probe gives scheduling advice only. It cannot grant capture, alter
an allowance, handle a withdrawal on its own or prove blind custody.
It leaves the desktop untouched. The external scheduler must still
opt in, and an owner start must repeat the usual checks including
[the desktop handoff](RegistryExperimentAdmission.md).

An authorized owner can instead use [follow mode](FollowRegistryExperiments.md)
after a normal drain. This mode handles withdrawals while idle and runs
eligible experiments through the normal owner checks.

## Verification

A private Windows process smoke at `e4f78805cb` used an isolated ledger
and a synthetic four-case request. It returned the same key twice,
stayed idle for empty, stopped, active, held, malformed, over-budget and
fully charged cases, and refused changed charges and pending settlement.
The fixture files stayed byte-identical across probes. No native launch
or installed scheduler integration was exercised.
