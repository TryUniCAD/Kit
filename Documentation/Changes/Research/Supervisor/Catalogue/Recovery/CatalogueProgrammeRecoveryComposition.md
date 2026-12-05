# Programme recovery candidate composition

This research candidate combines the frozen programme source with bounded cache, retry, build-diagnostic and telemetry repairs.
The base is `bdc44435bbad1bbf73b096e3feddaf335d8ad0a6`.
The source deliveries are PR 482 at `1eab2f810`, PR 488 at `06e2e13a9`, PR 489 at `de274d991`, and PR 490 at `6b60b4aac`.

The composition preserves the base SDK and CLI trees, checkpoint-aware native phases, and the extracted native-evidence binding helper.
The cache adds only its feature-family field to that helper.
The two C# repairs affect separate build-failure and open-log boundaries.
No vendor software is included.

Use a fresh candidate-pinned native plan and an unused programme directory after the composed-source checks pass.
The existing CLI accepts `kit run --root CANDIDATE solidworks ...`.
Do not resume an older native plan with changed source or rewrite its source pins.
Keep original captures, failed attempts, checkpoints and receipts unchanged.
Reader-only replay must retain canonical seal checks and unresolved qualification flags.

The live programme source was not modified.
The completed programme reported 62 native-qualified cases and 62 unresolved decodes, with 575 missing recipes.
Those reported outcomes do not establish portable conversion support.
Composed-source controller, process and SDK verification remains pending at this source-freeze checkpoint.
Fresh native operation and complete conversion acceptance remain unqualified.
