<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

# Offline experiments

Run from the repository root with Python 3.11 or later:

```sh
python -m tools.Decoding.Experiments.RunExperiments --input Input.json --output Output.json
```

Each input is one JSON object with `operation` equal to `select`, `formulas`, or
`prioritize`. Output is JSON. Invalid evidence exits with status 2. Algorithms
also accept dictionaries directly through `SelectSamples`, `SearchFormulas`, and
`RankFeatures` in their matching modules. No vendor application or network is used.
Results are research evidence, not proof of vendor loadability or translation.

## Selection

```json
{
  "operation": "select",
  "hypotheses": [
    { "id": "identity", "predictions": { "small": 1, "large": 2 } },
    { "id": "double", "predictions": { "small": 2, "large": 4 } }
  ],
  "candidates": [
    { "id": "small", "cost": "1" },
    { "id": "large", "cost": "2" }
  ],
  "observations": {},
  "holdout_ids": [],
  "limit": 1,
  "budget": "2"
}
```

Predictions are exact JSON outcomes keyed by candidate identity; all hypotheses
must predict all candidate and observed identities. Observations eliminate
inconsistent hypotheses. Held identities are excluded and cannot be observed.
Selection maximizes the number of disagreeing surviving hypothesis pairs among
affordable candidates, breaking ties by identity. Count and total cost bound the
batch. Rerun after new observations to adapt. A batch uses the same survivors
until observations arrive. Output contains `selected`, `survivors`, and
`remaining_budget`; zero disagreement yields no selection.

## Formula search

```json
{
  "operation": "formulas",
  "inputs": {
    "length": { "width": 16, "signed": false, "endian": "little", "unit": "mm" }
  },
  "target": { "width": 16, "signed": false, "endian": "little", "unit": "mm" },
  "training": [
    { "id": "first", "inputs": { "length": 1 }, "output": 3 },
    { "id": "second", "inputs": { "length": 2 }, "output": 5 },
    { "id": "third", "inputs": { "length": 3 }, "output": 7 }
  ],
  "holdout": [{ "id": "held", "inputs": { "length": 4 }, "output": 9 }],
  "scales": [{ "from": "mm", "to": "mm", "factor": "2" }],
  "offsets": ["0", "1"],
  "budget": 1000
}
```

Widths are 8, 16, 32, or 64 bits. Values are integers, exact rational strings,
or objects such as `{"hex":"0100"}` decoded using the field type. Integer
fields reject fractional values and overflow. Scale factors and offsets are
integers or rational strings; floats are rejected. Declare the scale and offset
library before collecting holdout evidence. Coefficients are never fitted from
holdouts. Defaults are no scales, offset zero, and 1000 tested candidates.

The finite grammar enumerates identity, declared unit scales and affine forms,
then sums and products of distinct inputs. Sums require matching units; products
use sorted unit labels joined by `*` (for example `m*m`). Three varied training
values are required for unary forms; binary forms require three noncollinear
input points. Holdout identities and parameter vectors must be disjoint from
training. Tests reject on the first mismatch using exact arithmetic. Only
training survivors reach holdout confirmation. Output contains `accepted`
formula dictionaries, `tested`, `rejected`, and `budget_exhausted`. Multiple
accepted formulas remain ambiguous. Do not tune the library against a failed
holdout and reuse that holdout for confirmation.

## Dependency priorities

```json
{
  "operation": "prioritize",
  "features": [
    { "id": "sketch", "dependencies": [], "cost": "2", "open_flags": 0 },
    { "id": "revolve", "dependencies": ["sketch"], "cost": "1" }
  ],
  "completed": [],
  "documents": [{ "id": "part", "requires": ["revolve"], "weight": "6" }]
}
```

The graph must be acyclic with known dependencies and positive exact costs.
Completed features must include their prerequisites. Document weights are
nonnegative exact numbers, allowing callers to encode format weights. Each ready
family receives each affected document weight once, including documents needing
downstream descendants. Benefit divided by the ready family's estimated cost
is its score. This is potential downstream benefit, not a claim that one step
completes every affected document. Ties use fewer open flags, then identity.
Output `ranked` lists identities, exact scores, weighted document counts, and
contributing document identities. Already complete documents add no benefit.
