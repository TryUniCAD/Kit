# Check explicitly named files for frozen readiness

Use Windows Python 3.14 or newer in
`re/automation/InferenceGrid/Authoring/Independent`. Supply a separate
`--pin PATH SHA256` pair for each authorized file and its independently
retained lowercase digest. Use absolute paths on a fixed local drive,
standalone regular files up to 256 MiB each, and a new JSON destination
outside the checkout. The destination directory must support hard links.

```powershell
python -IB AssemblePinObservations.py --pin $supervisor $supervisorHash --pin $gate $gateHash --output $observations
python -E -s -B IndependentRules.py $storeCopy --output $report readiness $baseline $snapshot --snapshot-sha256 $snapshotHash --immutable-copy --pin-observations $observations
```

The first command hashes only files explicitly named on its command line.
For large inventories, opt into a [separately pinned manifest](LargeObservationManifest.md). The command never searches for files. Select permitted inputs
separately. Keep paths and bytes stable during collection. The command
checks each file in sequence and cannot establish simultaneous freshness.
It rejects duplicate identities, redirects, mismatched hashes and existing
destinations with exit 2. Exit 0 publishes the checked path-to-hash map.

The [readiness check](FrozenRuleReadiness.md) compares these observations
with frozen declarations. Missing observations provide no evidence about
the remaining files. Owner authorization, current reservations and native
acceptance still require separate verification.

## Verification

A Windows Python 3.14 synthetic process smoke checked two files in both
orders and produced identical bytes. The readiness command compared both
hashes without opening metadata-named files. Twenty-one refusal scenarios
preserved the destination, and two competing publishers produced one
complete file.

Each digest now comes from a handle checked against the original file identity before and after the read. The assembler checks all named identities once more before publication. Keep the inputs under exclusive custody through handoff. A change after the final check remains possible.

The process smoke again passed 21 refusals and concurrent publication. Replacing an input with a byte-identical copy before hashing or before publication also prevented output.
