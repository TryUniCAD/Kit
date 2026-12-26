# Record model use for each repair run

`RepairDispatch.py` now writes one usage record for each model run.
`RepairUsage.py` adds the records up for each executor level.

## Behavior

The record is `Repairs/Usage/<ticket>-<run>.json`. It holds:

- the ticket, the gap job when the ticket came from a gap, the attempt and earlier runs of the ticket
- each provider call with its provider, model, effort, executor level, tokens and cost
- the elapsed time and the outcome

| Outcome | Meaning |
| --- | --- |
| `verified` | The existing deterministic checks accepted the repair |
| `rejected` | The model finished, but the checks did not accept the repair |
| `agent_failed` | The model command returned an error |
| `provider_unavailable` | The provider refused the call, and the attempt is kept |
| `timeout` | The model passed its time limit |
| `unfinished` | The dispatcher stopped before the run ended |

- A record is written before the model starts and replaced when the run ends. A
  killed run therefore stays `unfinished` and is counted once.
- Values that the provider does not report are `unknown`. They are never estimated.
- A record that cannot be written is reported in the dispatcher output. The repair
  continues.
- Records hold no prompt, answer, path or account name.

Levels follow the automation plan. Terra is level 1, Sol is level 2 and Opus is
level 3. A model that is not listed has an unknown level.

## Use

```sh
python -B re/automation/RepairUsage.py --repairs REGISTRY/Repairs --gap-report GapProgress.json --prices Prices.json
```

`--repairs` accepts several folders. `--gap-report` supplies the verified results of
the deterministic level. Runs without a record are recovered from
`Dispatch.log` and the attempt logs.

Cost needs a price file. Prices are for one million tokens. `cached` is the price of
cached input tokens, which are part of the input tokens.

```json
{"currency": "USD", "models": {"MODEL": {"input": 0, "cached": 0, "output": 0}}}
```

Replace the zeros with the contract prices. Give the same file to
`RepairDispatch.py --prices` to store the cost in each record.

The summary prices every call again from its `--prices` file and ignores the stored
costs, so one total never mixes two price files or currencies.

## Verification

`CheckGapModelRepair.py`, delivered with the gap supervisor link, runs this
dispatcher with a fake provider on Windows. It covers success, rejection, refusal,
timeout, a kill, missing usage data and a record that cannot be written.

The summary was run on 25 December 2026 over a copy of the live repair folder with
1,737 attempt logs. It recovered 1,846 runs.

| Level | Runs | Verified | Calls | Total tokens |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,311 | 60 | 1,196, and 118 runs unknown | 54,992,638, and 122 unknown |
| 2 | 535 | 398 | 522, and 13 runs unknown | 54,023,569, and 17 unknown |

## Limitations

- The provider script runs `codex exec` without `--json`, which prints one token
  total. Input, cached and output tokens, and therefore cost, stay `unknown` until the
  script also prints the `turn.completed` event.
- An attempt that the provider deferred reuses its log file. For past runs, only the
  last use of each log can be recovered.
- Level 0 reports the verified results of the gap supervisor only. Capture and
  learning work is not counted.
