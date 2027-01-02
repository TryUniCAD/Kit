# Prepare a direction profile offline

The profile builder reads an existing approved `direction_fixture` allowance.
It derives the frozen plan and checks its digest against that allowance.
It runs the existing offline owner inspection before it releases either file.
It does not create an allowance or authorize capture.

The owner supplies the absolute configuration path, its SHA-256 digest,
and the current status snapshot digest. Choose an unused destination under
an existing private directory. Restrict access to that directory before use.
Keep it separate from the checkout, owner configuration, and capture output.
The approved configuration identifies the clean capture checkout that supplies
the existing plan and inspection functions.

```powershell
python -IB re/automation/InferenceGrid/Authoring/Independent/DirectionProfileBuilder.py --config CONFIG --config-sha256 CONFIG_SHA256 --snapshot STATUS_SHA256 --destination PRIVATE_NEW_DIRECTORY
```

On eligibility, the directory contains `DirectionProfile.json` and
`DirectionPlan.json`. The command prints only aggregate status. A refusal
returns a nonzero exit code without publishing a destination. Existing
destinations are never reused. The owner must protect the private parent
directory and investigate refusals through the existing inspection workflow.
Eligibility can change after inspection and does not permit a native run.

On refusal, `capture_authorized` stays false. The `reason` identifies the stage
(`input`, `config`, `destination`, `plan`, `inspection`, or `publication`).
An existing destination returns `output_exists`. An inspection hold can
cover a stop, a stale snapshot, or an owner restriction. Check the private
owner records for the cause. The command omits paths and exception details.

A synthetic subprocess smoke used stub owner dependencies. It checked the
eligible and held paths, malformed and mismatched pins, suppression of
private exception text and refusal to reuse a destination. It did not use
an approved owner configuration, run a vendor application, or validate a CAD case.
