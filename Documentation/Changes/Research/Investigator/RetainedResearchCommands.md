# Retained research commands

The research command registry now includes the replay and investigator tools
used by the catalogue compatibility checks. Use a trusted checkout and keep
private profiles and output directories outside the repository.

```sh
kit research --root CHECKOUT catalogue-replay --catalogue-result REPORT --catalogue-sha256 SHA256 --output NEW_DIRECTORY
kit research --root CHECKOUT investigator --config PROFILE status
```

Replay needs the retained store beside the report. Supply its recorded report
digest and a new output directory. The investigator status command reads the
configured session. Running an investigation requires separate authorization.

Both registered Python entry points imported successfully in the working tree.
Full CLI compatibility remains for the merge queue. Replay does not establish
native acceptance or portable completeness.

## Queue dependencies

The first research delivery now includes the lease servicing, independent
rule selection, owner scope and Windows fallback modules used by its process
checks. Catalogue startup checks runtime metadata before creating output.
An unconfirmed startup failure leaves the worker count unchanged and records
the schedule and lifetime hashes without credit for a clean batch.

Local process checks passed for cancellation during a slow claim, missing
metadata, owner scope refusal, Windows fallback, recovery promotion and the
five independent rule cases. The full queue suite still needs to pass,
including investigator diagnostics and the Windows nested assembly reader.
