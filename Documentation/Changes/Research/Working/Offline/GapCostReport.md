# Reconcile gap repair charges

From the checkout root, run the following command against the trusted supervisor store.

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/GapCostReport.py --store STORE --prices RATES.json
```

The report goes to standard output. It does not write to the store or change dispatch limits.
Omit the price file for token counts alone. Supply standard text rates in USD per million
tokens under `models`, keyed by selected model. Each entry needs numeric `input`, `cached`
and `output` rates. The report hashes the supplied schedule.

The Windows compatibility provider selects Terra high or Sol medium. It does not observe
the execution model. Each reference estimate uses uncached input, cached input and output
separately. For cumulative input above 272,000 tokens the report shows two scenarios.
The second doubles input and cached rates and multiplies output by 1.5. Cumulative usage
does not identify the context size of individual requests. These scenarios exclude
tools and cache writes. Actual billing remains unknown.

New settlements record SHA-256 digests of the usage records used to count calls.
Earlier reservations use a time window only when the job has one reservation.
The report checks the job, ticket, usage, attempt log and budget together. It withholds
estimates for ambiguous matches and returns exit code 2 for review. Exit code 1 means
the snapshot was unavailable or invalid. Exit code 0 includes an empty repair directory.
Only the Windows structured compatibility log is supported. Preserve the original store
paths. A consistent snapshot cannot authenticate the producer or prove repair success.

## Checks

On Windows the existing dispatcher process smoke passed success and rejected scenarios,
including a repeat wake and escalation. A fake executable drove the configured provider
with both usage writers. The report handled Terra, Sol, fallback, two refusals, missing
usage and interruption. Changed tickets, duplicate log references and unmatched attempts
withheld estimates. These were offline checks with no paid calls.
