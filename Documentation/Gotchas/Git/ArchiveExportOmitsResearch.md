# Archive export can omit pinned research inputs

`git archive` applies export attributes even when a command names a research path explicitly.
The planning reconstruction initially lacked its catalogue and generator dependencies because those research paths were excluded.

Read required research inputs from their exact trusted Git blobs when reconstructing the planning outputs.
Keep the original revision, unchanged generator and remaining dependency checks together.
A reconstructed archive directory alone does not establish complete input coverage.
[Planning workflow](../../Planning/AgentWorkflow.md)
