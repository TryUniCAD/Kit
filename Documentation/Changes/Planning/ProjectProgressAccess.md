# Live project progress and private token recovery

## Behavior

Agent guidance now requires live project progress updates at each material state change.
Agents must verify native Status, Assignees, Agent, Runner, delivery links and evidence after updating them.
Local planning edits do not substitute for live project updates.

If project access fails, agents request a classic GitHub personal access token with the `project` scope.
They use the host's private credential card or secret-input tool.
They request additional repository permissions only when required.
Tokens must never appear in ordinary chat, logs or repository files.

Agents retry access and synchronize pending progress after receiving the credential.
If access remains unavailable, they record the blocker and continue independent authorized work.
They must identify every pending remote update explicitly.

## Status boundaries

A bounded offline replay can be Done while feature semantics and native qualification remain In Progress.
Decode receipts, valid JSON and passing CI do not complete a feature family.
The owning register and live project must preserve those separate exits.

## Verification

The existing credential failed a live project query because it lacked project scope.
The project REST request also returned 404.
A privately supplied classic credential then read all 4,926 project items.
The verified account was `jdharcourt`.

The live project now has the bounded replay and semantic-inventory children Done.
Their delivery and broader feature qualification remain In Progress.
The linked part-document and Fusion extrusion scopes remain In Progress.
Readback verified native statuses and task assignees, Agent and Runner.
Existing feature assignees were preserved.
An OpenAI provider option was added to Runner while retaining all existing option IDs.
The [synchronization record](../../../re/OfflinePartCorpusReplay/ProjectSync.json) retains the observed native values without a credential.

## Guidance

See [the planning procedure](../../Planning/AgentWorkflow.md), [root instructions](../../../AGENTS.md) and [canonical repository skill](../../../.agents/skills/standard-pr-practice/SKILL.md).
The token recovery changes were exercised through the existing private credential tool and live project APIs.
No authentication or authorization gate was weakened.
