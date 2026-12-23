# Canonical task claim inputs

The CAD delivery planning handoff exceeded the review reader's 160,000-byte source limit.
The real review-context process omitted `Links.json` at 255,338 bytes.
This prevented complete input coverage and generated-view reconstruction in the budget compatibility check.

The campaign entry now retains its planning claim and points to the complete canonical `re/CadCampaign20261204/Task.json` register.
Six existing tasks retain their claim fields and link their supplemental metadata through `Details`.
Their exact original supplemental values are preserved under stable task IDs in `re/CadCaptureDelivery20261204/PlanningBudget/TaskDetails.json`.
Ownership, dependencies, scope links, schedules, exit conditions and unfinished requirements are preserved.
No reviewer configuration, source limit, encoded budget or assertion changes.

Read `Source` for the owning register and `Details` for supplemental historical observations.
Keep new history in those records instead of repeating it in planning claim fields.
Regenerate views with `uv run --locked python re/automation/Planning/Build.py`, then run its `--check` mode.

The preservation receipt and appended reconstruction proof are under `re/CadCaptureDelivery20261204/PlanningBudget/`.
The unchanged trusted generator reconstructed all 22 view and bundled-asset files for main, the previous head and the proposed inputs.
Each reconstruction matched the expected bytes exactly.
The earlier reconstruction receipts remain unchanged.
All 75 reviewer process compatibility cases passed on `e3002004a26a7f18302f285f0cf81eade7b4c140`.
The production context retained complete input and both generated receipts at 877,187 encoded bytes.
Prettier checks passed for the changed documents and the two earlier audit pages.
Current-head remote CI and configured approval remain separate readiness requirements.
This correction establishes no additional CAD qualification or merge-group acceptance.
